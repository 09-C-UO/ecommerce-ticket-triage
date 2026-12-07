# Modèle du domaine

Le système est découpé en cinq bounded contexts, alignés sur les sous-domaines du support e-commerce et non sur les étapes techniques du pipeline. Le vocabulaire de chaque contexte est défini dans le [glossaire](../glossary.md).

Un bounded context n'est pas un microservice. Un contexte peut avoir plusieurs déployables. Il possède son schéma Postgres et son langage.

## Sous-domaines et contextes

| Sous-domaine | Type | Bounded context | Déployables | Niveau de modélisation |
| --- | --- | --- | --- | --- |
| Qualification et décision | Core | `qualification` | `qualification-worker` | DDD tactique complet |
| Détection d'incident | Core | `incident` | `incident-detector` | DDD tactique complet |
| Cycle de vie du ticket, validation par les agents | Supporting | `ticketing` | `ingest-api`, `backoffice-api` | Agrégats simples |
| Rédaction et envoi des réponses | Supporting | `reply` | `responder` | Agrégats simples |
| Routage des modèles, budgets | Supporting, remplaçable par LiteLLM ou Portkey | `model_gateway` | `decision-gateway` | Services applicatifs, peu de domaine |
| Tenants, authentification | Generic | module de `ticketing` | — | Acheté ou minimal |
| Commandes, remboursements | Externe | ERP | `fake-erp` | Hors modèle, derrière une ACL |

Le niveau de modélisation suit la valeur : le DDD tactique complet est réservé aux sous-domaines core. Appliquer la même cérémonie partout serait de la sur-ingénierie.

La fusion de la classification et de la décision dans `qualification-worker` est tracée dans l'[ADR 0008](../adr/0008-qualification-worker.md).

## Context map

Context map : cinq contextes, deux systèmes externes.

```mermaid
flowchart LR
    ticketing["ticketing<br/>Supporting<br/>ingest-api, backoffice-api"]
    qualification["qualification<br/>Core<br/>qualification-worker"]
    reply["reply<br/>Supporting<br/>responder"]
    incident["incident<br/>Core<br/>incident-detector"]
    model_gateway["model_gateway<br/>Supporting<br/>decision-gateway"]
    erp["ERP<br/>Externe<br/>fake-erp"]
    llm_providers["Fournisseurs LLM<br/>Externe<br/>OpenAI, Ollama"]

    ticketing -->|"PL : ticket.received"| qualification
    ticketing -->|"PL : ticket.reviewed"| reply
    qualification -->|"PL : ticket.qualified"| reply
    qualification -->|"PL : ticket.qualified"| incident
    qualification -->|"PL : ticket.qualified"| ticketing
    reply -->|"PL : ticket.awaiting_review, ticket.responded"| ticketing
    incident -->|"PL : incident.detected"| ticketing
    model_gateway -->|"OHS : API de questions"| qualification
    model_gateway -->|"OHS : API de questions"| reply
    erp -->|"ACL dans reply"| reply
    llm_providers -->|"ACL dans model_gateway"| model_gateway

    classDef core stroke-width:3px
    classDef external stroke-dasharray:5 5
    class qualification,incident core
    class erp,llm_providers external
```

Légende : PL = Published Language, OHS = Open Host Service, ACL = Anti-Corruption Layer. Trait épais = contexte core ; pointillés = système externe. Les flèches vont de l'amont vers l'aval : le contexte qui publie un événement ou une API est en amont de celui qui le consomme. `ticketing` reçoit les événements des autres contextes et reste la seule source de vérité du cycle de vie d'un ticket.

Relations :

- `ticketing` → `qualification` → `reply` : relations Customer / Supplier via un Published Language, le catalogue d'événements versionnés du package `contracts` (voir [flux événementiel](event-flow.md)).
- `model_gateway` est un Open Host Service : son API de questions et réponses est publiée et consommée par `qualification` et `reply`.
- `reply` → ERP : Anti-Corruption Layer dans `reply/infrastructure/erp/`. Le modèle de commande de l'ERP ne fuit jamais dans le domaine `reply`.
- `model_gateway` → fournisseurs LLM : chaque adapter de fournisseur est une ACL.
- `ticketing` s'abonne aux événements des autres contextes et reste la seule source de vérité du cycle de vie d'un ticket.

## Agrégats et invariants

| Contexte | Agrégat | Invariants protégés |
| --- | --- | --- |
| `ticketing` | `Ticket` | Transitions d'état valides ; une seule réponse finale ; clé d'idempotence unique par tenant |
| `ticketing` | `Review` | Validée une seule fois, par un agent du même tenant |
| `qualification` | `Qualification` | Immuable une fois décidée ; liée à une version de politique précise |
| `qualification` | `Policy` | Version figée une fois active ; une seule version active par tenant |
| `reply` | `Reply` | Brouillon, puis approuvée, puis envoyée ; un remboursement au-dessus du plafond exige une approbation |
| `incident` | `Incident` | Ouvert ou fermé ; un ticket ne se rattache qu'à un incident ouvert dans sa fenêtre |
| `model_gateway` | `Budget` | Dépense inférieure ou égale au plafond ; seuils de dégradation appliqués |

## Règles tactiques

- Une transaction modifie un seul agrégat ; les autres sont référencés par identifiant.
- Un repository par racine d'agrégat, jamais par table.
- Les factories portent un nom métier : `Ticket.receive()`, `Qualification.start()`.
- Les services de domaine portent ce qui n'appartient à aucun agrégat : `PolicyEvaluator`, `CascadeRouter`.
- Les événements de domaine (`domain/events.py`) restent internes au contexte. Les événements d'intégration (`contracts/`) sont publiés. Un traducteur dans `infrastructure/messaging/` passe de l'un à l'autre au moment d'écrire dans l'outbox. Le domaine évolue ainsi sans casser les autres contextes.

## Le mot Policy

Le mot « Policy » est réservé aux règles décisionnelles d'un tenant. Ses deux autres sens dans la littérature ont un autre nom dans le code : voir le [glossaire](../glossary.md).

*Dernière revue : 2026-12-06*
