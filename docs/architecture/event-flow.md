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
  "type": "qualification.decided",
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

Les six événements publiés, leurs producteurs, leurs consommateurs et leurs champs sont décrits dans le [catalogue des événements](../event-catalog.md). Un fait sans consommateur dans un autre contexte reste un événement de domaine interne ([ADR 0014](../adr/0014-integration-event-naming.md)).

## Cycle de vie du ticket

États du ticket et transitions autorisées, tenus par l'agrégat `Ticket` dans `ticketing` :

```mermaid
stateDiagram-v2
    [*] --> RECEIVED
    RECEIVED --> QUALIFIED: qualification.decided
    RECEIVED --> ESCALATED: qualification.decided (escalate) ou échéance dépassée
    QUALIFIED --> REPLY_APPROVED: brouillon en auto_reply
    QUALIFIED --> AWAITING_REVIEW: brouillon en draft_for_review
    QUALIFIED --> ESCALATED: échéance dépassée
    AWAITING_REVIEW --> REPLY_APPROVED: brouillon validé
    AWAITING_REVIEW --> DRAFT_REJECTED: premier refus
    AWAITING_REVIEW --> ESCALATED: deuxième refus ou échéance dépassée
    DRAFT_REJECTED --> AWAITING_REVIEW: second brouillon
    DRAFT_REJECTED --> ESCALATED: échéance dépassée
    ESCALATED --> REPLY_APPROVED: réponse écrite par un agent
    REPLY_APPROVED --> RESPONDED: réponse envoyée
    RESPONDED --> [*]
```

Lecture : un ticket part de `RECEIVED` et finit toujours en `RESPONDED` ; tous les chemins passent par `REPLY_APPROVED`, puis `ticketing` envoie la réponse. Le diagramme compte 14 transitions. Légende : un rectangle est un état, une flèche une transition libellée par son déclencheur.

- `RECEIVED` : le ticket est masqué, enregistré, et `ticket.received` part via l'outbox.
- `QUALIFIED` : la qualification est enregistrée ; le ticket attend un brouillon. Une décision de tri `escalate` fait passer le ticket directement de `RECEIVED` à `ESCALATED`, sans passer par `QUALIFIED`.
- `AWAITING_REVIEW` : un brouillon attend la décision d'un agent.
- `DRAFT_REJECTED` : le premier brouillon a été refusé ; `reply` en rédige un second. Un deuxième refus escalade le ticket.
- `ESCALATED` : le ticket est dans la file prioritaire, l'agent écrit lui-même la réponse.
- `REPLY_APPROVED` : la réponse est prête. `ReplyApproved` part par l'outbox de `ticketing` sur la clé privée `ticketing.internal.reply_approved` ; `ticketing-worker` le consomme, réinjecte les valeurs masquées et envoie la réponse.
- `RESPONDED` : état final, la réponse est envoyée.

Les états `RECEIVED`, `QUALIFIED`, `AWAITING_REVIEW` et `DRAFT_REJECTED` ont une échéance surveillée par le watchdog ([ADR 0015](../adr/0015-watchdog-for-stuck-tickets.md)). Un envoi en échec en `REPLY_APPROVED` suit les retries par paliers, puis finit dans la DLQ de `ticketing-worker`, avec une alerte pour l'administrateur. Un événement qui arrive sur un ticket déjà passé à un état ultérieur ne change plus son statut. Un `qualification.decided` tardif sur un ticket escaladé est tout de même gardé sur le ticket pour l'agent ([ADR 0021](../adr/0021-keep-late-qualification-on-ticket.md)), et compté comme retard ([ADR 0022](../adr/0022-tell-late-qualification-from-duplicate.md)).

*Dernière revue : 2026-12-06*
