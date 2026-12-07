# Conteneurs (C4 niveau 2)

`triage` se compose de sept conteneurs applicatifs, tous issus du package Python `triage`, et de trois conteneurs de données. Les sept conteneurs applicatifs sont six déployables métier et `outbox-relay` ; `fake-erp`, aussi écrit dans le dépôt, joue un système externe. Les workers ne s'appellent jamais entre eux : ils échangent des événements via RabbitMQ, et seuls les appels vers `decision-gateway` et l'ERP sont synchrones.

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
        relay["outbox-relay<br/>[Conteneur : Python]<br/>Publie les événements des outbox"]
        broker[("RabbitMQ<br/>[Conteneur : broker]<br/>Exchange tickets, files, retries, DLQ")]
        qualification["qualification-worker<br/>[Conteneur : Python, aio-pika]<br/>Masque, questionne, choisit l'action"]
        responder["responder<br/>[Conteneur : Python, aio-pika]<br/>Rédige, envoie ou soumet à validation"]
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
    qualification -->|"enregistre la qualification, SQL"| postgres
    responder -->|"enregistre la réponse, SQL"| postgres
    incident -->|"stocke les embeddings, SQL"| postgres
    gateway -->|"journalise appels et coûts, SQL"| postgres

    relay -->|"lit les outbox, SQL SKIP LOCKED"| postgres
    relay -->|"publie les événements, AMQP"| broker
    broker -->|"livre ticket.received, AMQP"| qualification
    broker -->|"livre ticket.qualified et ticket.reviewed, AMQP"| responder
    broker -->|"livre ticket.qualified, AMQP"| incident
    broker -->|"livre les événements du cycle de vie, AMQP"| backoffice

    qualification -->|"pose les questions, HTTP"| gateway
    responder -->|"demande une rédaction, HTTP"| gateway
    gateway -->|"décompte budgets, lit l'état des circuits, RESP"| redis
    gateway -->|"interroge les niveaux 2 et 3, HTTPS"| llm
    gateway -->|"interroge le niveau 1, HTTP"| ollama
    responder -->|"consulte les commandes, HTTP"| erp
    responder -->|"envoie la réponse, SMTP"| mail
    mail -->|"livre la réponse"| customer

    classDef person fill:#dbe9f6,stroke:#1f4e79,color:#000
    classDef container fill:#2e75b6,stroke:#1f4e79,color:#fff
    classDef store fill:#9dc3e6,stroke:#1f4e79,color:#000
    classDef external fill:#eeeeee,stroke:#555555,color:#000,stroke-dasharray:5 5
    class customer,agent,admin person
    class ingest,backoffice,relay,qualification,responder,incident,gateway container
    class broker,postgres,redis store
    class erp,llm,ollama,mail external
```

Lecture : chaque conteneur applicatif écrit son état et ses événements dans Postgres ; `outbox-relay` les publie dans RabbitMQ, qui les livre aux workers. Seul `decision-gateway` parle aux modèles. Le diagramme compte 23 relations.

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
| `backoffice-api` | ticketing | HTTP, `ticket.qualified`, `ticket.awaiting_review`, `ticket.responded`, `incident.detected` | `ticket.reviewed`, `feedback.recorded` |
| `qualification-worker` | qualification | `ticket.received` | `ticket.qualified` |
| `responder` | reply | `ticket.qualified`, `ticket.reviewed` | `ticket.responded`, `ticket.awaiting_review` |
| `incident-detector` | incident | `ticket.qualified` | `incident.detected` |
| `decision-gateway` | model_gateway | HTTP interne | `llm.call.recorded` |
| `outbox-relay` | aucun (technique) | tables `outbox` | tous les événements, vers RabbitMQ |

Chaque bounded context possède son schéma Postgres et son utilisateur ; aucun contexte ne lit les tables d'un autre.

## Ce que le diagramme ne montre pas

- **Le niveau 0 de la cascade** (scikit-learn) tourne dans le processus de `decision-gateway` : c'est un composant, pas un conteneur.
- **L'observabilité** (Prometheus, Grafana, Loki, Tempo, Langfuse) relève du déploiement : voir [Observabilité](observability.md) et [Kubernetes](kubernetes.md).
- **Les réplicas, KEDA et les opérateurs** relèvent du déploiement.
## À confirmer pendant l'Event Storming

- **Le calcul des embeddings pour `incident-detector`** : le contrat de `decision-gateway` prévoit une étape `incident`, mais le flux exact n'est pas décrit.
- **La lecture du corps du ticket** : avec le claim-check, `ticket.received` porte un identifiant et pas le corps. Aucun contexte ne lit les tables d'un autre : comment `qualification-worker` et `responder` obtiennent-ils le texte (API de `ticketing`, ou corps masqué dans l'événement) ?

## Pour aller plus loin

- [Contexte (C4 niveau 1)](context.md)
- [Flux événementiel](event-flow.md)
- [ADR-0005 : outbox-relay séparé](../adr/0005-separate-outbox-relay.md)
- [ADR-0008 : qualification-worker](../adr/0008-qualification-worker.md)

*Dernière revue : 2026-12-06*
