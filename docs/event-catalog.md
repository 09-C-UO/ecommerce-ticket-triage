# Catalogue des événements d'intégration

Ce catalogue liste les six événements publiés sur l'exchange RabbitMQ `tickets`, avec leur producteur, leurs consommateurs et leurs champs. Il sert de référence pour écrire `contracts/`. Les noms suivent l'[ADR 0014](adr/0014-integration-event-naming.md) : `<agrégat producteur>.<fait au passé>`, et un fait n'est publié que s'il a un consommateur dans un autre contexte.

## Vue d'ensemble

| Événement | Version | Producteur | Consommateurs | Jalon |
| --- | --- | --- | --- | --- |
| `ticket.received` | 1 | `ticketing` (`ingest-api`) | `qualification` | J1 |
| `qualification.decided` | 1 | `qualification` (`qualification-worker`) | `ticketing` (J1), `reply` (J4), `incident` (J6) | J1 |
| `reply.drafted` | 1 | `reply` (`responder`) | `ticketing` | J4 |
| `review.rejected` | 1 | `ticketing` (`backoffice-api`) | `reply` | J4 |
| `feedback.recorded` | 1 | `ticketing` (`backoffice-api`) | `qualification` (calibration) | J4 |
| `incident.detected` | 1 | `incident` (`incident-detector`) | `ticketing` | J6 |

## Enveloppe

Chaque événement voyage dans l'enveloppe commune décrite dans le [flux événementiel](architecture/event-flow.md) : `event_id`, `type`, `version`, `occurred_at`, `tenant_id`, `ticket_id`, `correlation_id`, `causation_id`, `attempt`. Les tableaux ci-dessous ne décrivent que le `payload`.

Aucun payload ne contient de donnée personnelle en clair : seul le texte masqué circule ([ADR 0012](adr/0012-redact-personal-data-at-reception.md)).

## `ticket.received`

Un client a soumis un ticket, enregistré une seule fois par clé d'idempotence.

| Champ | Type | Sens |
| --- | --- | --- |
| `channel` | texte (`email`, `web_form`) | Canal de réception, qui sera aussi celui de la réponse |
| `subject_redacted` | texte | Sujet masqué |
| `body_redacted` | texte | Corps masqué |

## `qualification.decided`

Le modèle a répondu aux questions et la politique du tenant a pris la décision de tri.

| Champ | Type | Sens |
| --- | --- | --- |
| `subject_redacted` | texte | Recopié de `ticket.received`, pour `reply` et `incident` |
| `body_redacted` | texte | Recopié de `ticket.received` |
| `answers` | liste | Une réponse par question : `name`, `type`, `probability`, `choice` ou `score`, `confidence`, `level`, `provider` |
| `triage_decision` | texte (`auto_reply`, `draft_for_review`, `escalate`) | Décision de tri |
| `rule_name` | texte | Règle de la politique qui a décidé |
| `policy_version` | entier | Version de la politique appliquée |
| `max_level_used` | entier, 0 à 3 | Plus haut niveau de cascade sollicité |
| `cost_usd` | décimal | Coût des appels de modèles pour cette qualification |

## `reply.drafted`

`responder` a rédigé un brouillon de réponse.

| Champ | Type | Sens |
| --- | --- | --- |
| `draft_number` | entier, 1 ou 2 | Rang du brouillon pour ce ticket |
| `draft_redacted` | texte | Brouillon, avec les marqueurs du texte masqué ; `ticketing` réinjecte les valeurs originales avant l'envoi |
| `sources` | liste de textes | Sources consultées (commande ERP, base de connaissances) |

## `review.rejected`

Un agent a refusé un brouillon. Un premier refus demande une nouvelle rédaction ; le deuxième escalade le ticket dans `ticketing`.

| Champ | Type | Sens |
| --- | --- | --- |
| `draft_number` | entier | Brouillon refusé |
| `reason` | texte | Motif du refus, transmis au rédacteur |

## `feedback.recorded`

Un agent a corrigé la réponse du modèle à une question.

| Champ | Type | Sens |
| --- | --- | --- |
| `question_name` | texte | Question corrigée |
| `predicted` | texte | Réponse du modèle |
| `corrected` | texte | Réponse de l'agent |
| `agent_id` | texte | Agent qui a corrigé |

## `incident.detected`

Un groupe de tickets similaires a franchi le seuil de détection. Le `ticket_id` de l'enveloppe est celui du ticket qui a déclenché la détection.

| Champ | Type | Sens |
| --- | --- | --- |
| `incident_id` | texte | Identifiant de l'incident |
| `ticket_ids` | liste | Tickets regroupés |
| `window_start` | date et heure | Début de la fenêtre observée |
| `window_end` | date et heure | Fin de la fenêtre observée |

## Faits internes, non publiés entre contextes

Ces faits sont des événements de domaine : aucun autre contexte ne les consomme. Ils deviendront des contrats si un consommateur apparaît.

Un fait interne passe quand même par l'outbox et le broker quand deux déployables du même contexte doivent se le transmettre. Il utilise alors une clé de routage privée, préfixée par le contexte et `internal`, et n'entre pas dans `contracts/`.

| Fait | Contexte | Pourquoi interne |
| --- | --- | --- |
| `ReplyApproved` : réponse prête à envoyer | `ticketing` | `ticketing` envoie lui-même la réponse ([ADR 0013](adr/0013-ticketing-delivers-replies.md)). Transmis de `backoffice-api` à `ticketing-worker` sur la clé privée `ticketing.internal.reply_approved` |
| Réponse envoyée | `ticketing` | Aucun consommateur |
| Ticket escaladé | `ticketing` | Aucun consommateur |
| Appel de modèle enregistré | `model_gateway` | Table `llm_calls` et métriques Prometheus |

*Dernière revue : 2026-12-06*
