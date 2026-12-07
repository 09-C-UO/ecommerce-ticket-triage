# Flux événementiel et contrats d'événements

Tous les services communiquent par un exchange RabbitMQ de type topic nommé `tickets`. Chaque consommateur a sa propre file, ses files de retry et sa DLQ : une panne d'un consommateur ne bloque jamais les autres.

Le choix du broker est tracé dans l'[ADR 0003](../adr/0003-rabbitmq-broker.md), celui du client dans l'[ADR 0004](../adr/0004-aio-pika-client.md).

## Topologie par consommateur

Exemple avec `qualification-worker` :

- `qualification.q` : liée à `ticket.received`, prefetch limité (10) pour la backpressure.
- `qualification.retry.5s`, `qualification.retry.30s`, `qualification.retry.5m` : files sans consommateur avec TTL. À expiration, le message revient dans `qualification.q` via un dead-letter exchange.
- `qualification.dlq` : destination finale après le dernier palier ou sur erreur définitive. `backoffice-api` permet de la consulter et de rejouer les messages.

## Enveloppe commune

L'enveloppe est validée par Pydantic et versionnée par `type` + `version`.

```json
{
  "event_id": "0193b7c2-…",
  "type": "ticket.qualified",
  "version": 1,
  "occurred_at": "2026-12-06T09:12:44Z",
  "tenant_id": "acme",
  "ticket_id": "tk_8f21",
  "correlation_id": "0193b7c1-…",
  "causation_id": "0193b7c1-…",
  "attempt": 1,
  "payload": { }
}
```

- `event_id` sert de clé d'idempotence côté consommateur.
- `correlation_id` suit le ticket de bout en bout ; `causation_id` pointe l'événement qui a provoqué celui-ci.
- `attempt` est incrémenté à chaque passage par une file de retry.

## Catalogue des événements

| Type | Émis par | Payload principal |
| --- | --- | --- |
| `ticket.received` | `ingest-api` | canal, sujet, identifiant du corps, métadonnées client |
| `ticket.qualified` | `qualification-worker` | catégorie + probabilités, urgence (score), prédicats (VIP, injection, sentiment négatif), action (`auto_reply`, `draft_for_review`, `escalate`), règle déclenchée, version de politique, niveau de cascade, coût |
| `ticket.awaiting_review` | `responder` | brouillon, sources consultées |
| `ticket.reviewed` | `backoffice-api` | brouillon validé ou modifié, agent |
| `ticket.responded` | `responder` | réponse envoyée, canal |
| `feedback.recorded` | `backoffice-api` | qualification corrigée par l'agent |
| `incident.detected` | `incident-detector` | identifiant de cluster, tickets regroupés, fenêtre temporelle |
| `llm.call.recorded` | `decision-gateway` | étape, fournisseur, modèle, tokens, coût, latence, cache hit |

## Cycle de vie d'un ticket

États du ticket et transitions autorisées.

```mermaid
stateDiagram-v2
    [*] --> RECEIVED
    RECEIVED --> QUALIFIED
    QUALIFIED --> RESPONDED: auto_reply
    QUALIFIED --> AWAITING_REVIEW: draft_for_review
    QUALIFIED --> ESCALATED: escalate
    AWAITING_REVIEW --> RESPONDED: brouillon validé
    AWAITING_REVIEW --> ESCALATED
    ESCALATED --> RESPONDED: réponse d'un agent
    RESPONDED --> [*]
```

Un ticket part de `RECEIVED` et finit toujours en `RESPONDED` ; l'action choisie à la qualification décide du chemin.

- `received` : le ticket est enregistré et l'événement part via l'outbox.
- `qualified` : les réponses aux questions et l'action choisie sont enregistrées ensemble, dans une seule transaction.
- `auto_reply` : passage direct à `responded`.
- `draft_for_review` : passage par `awaiting_review`, puis `reviewed`, puis `responded`.
- `escalate` : le ticket va dans la file prioritaire d'un agent humain, sans brouillon automatique.
- `responded` : état final, la réponse est envoyée.

*Dernière revue : 2026-12-06*
