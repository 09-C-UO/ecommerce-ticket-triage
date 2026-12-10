# Résilience

La garantie visée est « au moins une fois » pour la livraison et « exactement une fois » pour l'effet : un message peut arriver deux fois, mais il n'est traité qu'une seule fois.

## Outbox transactionnelle

Un service n'écrit jamais directement dans le broker depuis un handler. Il écrit l'état métier et l'événement dans la table `outbox`, dans la même transaction Postgres.

Le relais lit les lignes non publiées (`SELECT … FOR UPDATE SKIP LOCKED`), publie avec publisher confirms, puis marque la ligne publiée. Un crash entre l'écriture en base et la publication ne perd donc aucun événement. Le relais tourne en processus séparé : voir l'[ADR 0005](../adr/0005-separate-outbox-relay.md).

## Consommateur idempotent

- À la réception, le consommateur insère `(consumer, event_id)` dans `processed_events`, dans la même transaction que son traitement.
- Une violation de clé unique signifie « déjà traité » : ack sans rien faire.
- L'ack RabbitMQ part après le commit, jamais avant.
- Les effets externes (envoi d'email, appel ERP) portent leur propre clé d'idempotence dérivée de `event_id`.

## Classification des erreurs

| Type d'erreur | Exemples | Traitement |
| --- | --- | --- |
| Transitoire | Timeout, 429, 502, 503, connexion refusée, circuit ouvert | Retry par paliers 5 s, 30 s, 5 min, puis DLQ |
| Définitive | Payload invalide, 400, version d'événement inconnue | DLQ immédiate, sans retry |
| Bug | Exception non prévue | DLQ après le premier palier, alerte |

Au sein d'un appel HTTP (fournisseur LLM, ERP), un retry court avec backoff exponentiel et jitter (3 tentatives, via tenacity) précède les paliers du broker.

## DLQ et replay

- Chaque message en DLQ conserve ses en-têtes : erreur, trace, nombre de tentatives, file d'origine.
- `backoffice-api` expose la liste, le détail, le replay unitaire ou par lot, et la purge.
- Le replay republie vers la file d'origine avec `attempt` remis à zéro ; l'idempotence protège contre un double traitement.
- Une alerte se déclenche quand une DLQ dépasse un seuil de messages.

## Circuit breaker

- États : fermé (normal), ouvert (appels refusés immédiatement), semi-ouvert (quelques appels de test).
- Ouverture sur un taux d'erreur sur une fenêtre glissante, pas sur une erreur isolée.
- État stocké dans Redis pour être partagé par tous les réplicas d'un service.
- Circuit ouvert sur un fournisseur : la passerelle passe au repli. Circuit ouvert sur l'ERP : le message part en retry plutôt qu'en échec.

## Timeouts et backpressure

- Chaque appel sortant a un timeout explicite ; aucun appel sans limite.
- Le prefetch RabbitMQ limite le travail en cours par pod ; KEDA ajoute des pods quand la file grossit.

## Tickets bloqués

En chorégraphie, personne ne voit un ticket dont l'événement est parti en DLQ. Le watchdog de `ticketing-worker` donne une échéance à chaque état non final du ticket ; la policy `WhenDeadlineIsMissedEscalateTicket` escalade le ticket quand elle est dépassée ([ADR 0015](../adr/0015-watchdog-for-stuck-tickets.md)).

- Plusieurs réplicas se partagent les tickets en retard avec `SELECT … FOR UPDATE SKIP LOCKED`.
- Un événement qui arrive après l'escalade ne change plus le statut du ticket. Une qualification tardive est gardée pour l'agent et comptée dans `late_qualifications_total` ([ADR 0021](../adr/0021-keep-late-qualification-on-ticket.md), [ADR 0022](../adr/0022-tell-late-qualification-from-duplicate.md)).
- Les durées d'échéance par état sont fixées en J2.

## Chaos testing

- Toxiproxy devant `fake-erp` et devant un faux fournisseur LLM : latence, coupures, erreurs 503.
- Chaos Mesh dans le cluster : suppression de pods en plein traitement, partition réseau vers RabbitMQ.
- Critère de réussite : après 1 000 tickets injectés sous chaos, chaque ticket atteint un état final ou une DLQ, et aucun ne reçoit deux réponses.

*Dernière revue : 2026-12-06*
