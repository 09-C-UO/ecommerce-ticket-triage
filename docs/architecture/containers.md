# Conteneurs (C4 niveau 2)

`triage` se compose de huit conteneurs applicatifs, tous issus du package Python `triage`, et de trois conteneurs de données. Les huit conteneurs applicatifs sont sept déployables métier et `outbox-relay` ; `fake-erp`, aussi écrit dans le dépôt, joue un système externe. Les workers ne s'appellent jamais entre eux : ils échangent des événements via RabbitMQ, et seuls les appels vers `decision-gateway` et l'ERP sont synchrones.

Un conteneur, au sens C4, est une unité qui se déploie séparément. Ce n'est pas forcément un conteneur Docker.

## Diagramme

Conteneurs du système `triage` :

```mermaid
flowchart TB
    customer(["Client du site<br/>[Personne]"])
    agent(["Agent support<br/>[Personne]"])
    admin(["Administrateur<br/>[Personne]"])

    subgraph triage["triage [Système logiciel]"]
        ingest["ingest-api<br/>[Conteneur : FastAPI]<br/>Reçoit et déduplique les tickets"]
        backoffice["backoffice-api<br/>[Conteneur : FastAPI]<br/>Validation, corrections, DLQ, coûts"]
        ticketing_worker["ticketing-worker<br/>[Conteneur : Python, aio-pika]<br/>Suit le cycle de vie, envoie les réponses, watchdog"]
        relay["outbox-relay<br/>[Conteneur : Python]<br/>Publie les événements des outbox"]
        broker[("RabbitMQ<br/>[Conteneur : broker]<br/>Exchange tickets, files, retries, DLQ")]
        qualification["qualification-worker<br/>[Conteneur : Python, aio-pika]<br/>Questionne le modèle, prend la décision de tri"]
        responder["responder<br/>[Conteneur : Python, aio-pika]<br/>Rédige les brouillons"]
        incident["incident-detector<br/>[Conteneur : Python, aio-pika]<br/>Détecte les pics de tickets similaires"]
        gateway["decision-gateway<br/>[Conteneur : FastAPI interne]<br/>Cascade, budgets, cache, coûts"]
        postgres[("Postgres 16 + pgvector<br/>[Conteneur : base de données]<br/>Un schéma par bounded context")]
        redis[("Redis<br/>[Conteneur : cache]<br/>Circuits, budgets, cache sémantique")]
    end

    erp["ERP e-commerce<br/>[Système externe]<br/>Simulé par fake-erp"]
    llm["Fournisseurs LLM cloud<br/>[Système externe]"]
    ollama["Ollama<br/>[Système externe]"]
    mail["Serveur de messagerie<br/>[Système externe]"]

    customer -->|"soumet un ticket, HTTPS"| ingest
    agent -->|"valide les brouillons, HTTPS + JWT"| backoffice
    admin -->|"rejoue les DLQ, HTTPS + JWT"| backoffice

    ingest -->|"enregistre le ticket et son événement, SQL"| postgres
    backoffice -->|"lit et met à jour les tickets, SQL"| postgres
    ticketing_worker -->|"met à jour les tickets, SQL"| postgres
    qualification -->|"enregistre la qualification, SQL"| postgres
    responder -->|"enregistre la réponse, SQL"| postgres
    incident -->|"stocke les embeddings, SQL"| postgres
    gateway -->|"journalise appels et coûts, SQL"| postgres

    relay -->|"lit les outbox, SQL SKIP LOCKED"| postgres
    relay -->|"publie les événements, AMQP"| broker
    broker -->|"livre ticket.received et feedback.recorded, AMQP"| qualification
    broker -->|"livre qualification.decided et review.rejected, AMQP"| responder
    broker -->|"livre qualification.decided, AMQP"| incident
    broker -->|"livre qualification.decided, reply.drafted, incident.detected et ReplyApproved, AMQP"| ticketing_worker

    qualification -->|"pose les questions, HTTP"| gateway
    responder -->|"demande une rédaction, HTTP"| gateway
    incident -->|"demande les embeddings, HTTP"| gateway
    gateway -->|"décompte budgets, lit l'état des circuits, RESP"| redis
    gateway -->|"interroge les niveaux 2 et 3, HTTPS"| llm
    gateway -->|"interroge le niveau 1, HTTP"| ollama
    responder -->|"consulte les commandes, HTTP"| erp
    ticketing_worker -->|"envoie la réponse, SMTP"| mail
    mail -->|"livre la réponse"| customer

    classDef person fill:#dbe9f6,stroke:#1f4e79,color:#000
    classDef container fill:#2e75b6,stroke:#1f4e79,color:#fff
    classDef store fill:#9dc3e6,stroke:#1f4e79,color:#000
    classDef external fill:#eeeeee,stroke:#555555,color:#000,stroke-dasharray:5 5
    class customer,agent,admin person
    class ingest,backoffice,ticketing_worker,relay,qualification,responder,incident,gateway container
    class broker,postgres,redis store
    class erp,llm,ollama,mail external
```

Lecture : chaque conteneur applicatif écrit son état et ses événements dans Postgres ; `outbox-relay` les publie dans RabbitMQ, qui les livre aux workers. Seul `decision-gateway` parle aux modèles, et seul `ticketing-worker` écrit au client. Le diagramme compte 25 relations.

## Légende

| Forme | Élément |
| --- | --- |
| Rectangle arrondi, fond clair | Personne |
| Rectangle bleu | Conteneur applicatif du projet |
| Cylindre bleu clair | Conteneur de données ou broker |
| Rectangle gris en pointillés | Système externe |
| Flèche | Relation dans un seul sens : verbe, puis protocole |

## Responsabilités

| Conteneur | Bounded context | Consomme | Produit |
| --- | --- | --- | --- |
| `ingest-api` | ticketing | HTTP | `ticket.received` |
| `backoffice-api` | ticketing | HTTP | `review.rejected`, `feedback.recorded` ; `ReplyApproved` sur clé privée |
| `ticketing-worker` | ticketing | `qualification.decided`, `reply.drafted`, `incident.detected` ; `ReplyApproved` sur clé privée | `ReplyApproved` sur clé privée, en `auto_reply` ; envoi SMTP |
| `qualification-worker` | qualification | `ticket.received`, `feedback.recorded` | `qualification.decided` |
| `responder` | reply | `qualification.decided`, `review.rejected` | `reply.drafted` |
| `incident-detector` | incident | `qualification.decided` | `incident.detected` |
| `decision-gateway` | model_gateway | HTTP interne | aucun événement publié |
| `outbox-relay` | aucun (technique) | tables `outbox` | tous les événements, vers RabbitMQ |

`ticketing-worker` est un déployable séparé des API HTTP : ses besoins de scaling et sa sortie SMTP divergent ([ADR 0017](../adr/0017-ticketing-worker.md)). `feedback.recorded` sert à la calibration à partir de J4. `ReplyApproved` reste interne à `ticketing` : il voyage sur la clé privée `ticketing.internal.reply_approved`, hors du catalogue des événements d'intégration.

Chaque bounded context possède son schéma Postgres et son utilisateur ; aucun contexte ne lit les tables d'un autre.

## Ce que le diagramme ne montre pas

- **Le niveau 0 de la cascade** (scikit-learn) tourne dans le processus de `decision-gateway` : c'est un composant, pas un conteneur.
- **L'observabilité** (Prometheus, Grafana, Loki, Tempo, Langfuse) relève du déploiement : voir [Observabilité](observability.md) et [Kubernetes](kubernetes.md).
- **Les réplicas, KEDA et les opérateurs** relèvent du déploiement.

## Pour aller plus loin

- [Contexte (C4 niveau 1)](context.md)
- [Flux événementiel](event-flow.md)
- [Event Storming](event-storming.md)
- [ADR-0005 : outbox-relay séparé](../adr/0005-separate-outbox-relay.md)
- [ADR-0008 : qualification-worker](../adr/0008-qualification-worker.md)
- [ADR-0017 : ticketing-worker](../adr/0017-ticketing-worker.md)

*Dernière revue : 2026-12-06*
