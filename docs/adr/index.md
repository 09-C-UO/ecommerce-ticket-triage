# Décisions d'architecture (ADR)

Chaque fichier de ce dossier capture une décision structurante, son contexte et les options écartées. Un ADR accepté ne se modifie plus : un changement de décision crée un nouvel ADR ([règles](0001-record-architecture-decisions.md), [modèle](template.md)).

| N° | Décision | Statut | Date |
| --- | --- | --- | --- |
| [0001](0001-record-architecture-decisions.md) | Documenter les décisions d'architecture avec des ADR | Accepté | 2026-12-06 |
| [0002](0002-e-commerce-domain.md) | Prendre le support e-commerce comme domaine métier fictif | Accepté | 2026-12-06 |
| [0003](0003-rabbitmq-broker.md) | Utiliser RabbitMQ comme broker de messages | Accepté | 2026-12-06 |
| [0004](0004-aio-pika-client.md) | Utiliser aio-pika comme client RabbitMQ | Accepté | 2026-12-06 |
| [0005](0005-separate-outbox-relay.md) | Faire tourner le relais d'outbox dans un processus séparé | Accepté | 2026-12-06 |
| [0006](0006-yaml-rules-with-simpleeval.md) | Écrire les politiques en YAML, évaluées avec simpleeval | Remplacé par ADR-0020 | 2026-12-06 |
| [0007](0007-modular-monorepo.md) | Organiser le code en monorepo modulaire | Accepté | 2026-12-06 |
| [0008](0008-qualification-worker.md) | Réunir classification et décision dans `qualification-worker` | Accepté | 2026-12-06 |
| [0009](0009-k3d-then-k3s.md) | Démarrer sur k3d en local, puis k3s sur VPS | Accepté | 2026-12-06 |
| [0010](0010-python-3-13.md) | Utiliser Python 3.13 | Accepté | 2026-12-06 |
| [0011](0011-docs-as-code-markdown-mermaid.md) | Documentation en Markdown et Mermaid, sans site pour l'instant | Accepté | 2026-12-06 |
| [0012](0012-redact-personal-data-at-reception.md) | Masquer les données personnelles à la réception, dans `ticketing` | Accepté | 2026-12-06 |
| [0013](0013-ticketing-delivers-replies.md) | Confier l'envoi des réponses au client à `ticketing` | Accepté | 2026-12-06 |
| [0014](0014-integration-event-naming.md) | Nommer un événement d'après son agrégat producteur, le publier seulement s'il a un consommateur | Accepté | 2026-12-06 |
| [0015](0015-watchdog-for-stuck-tickets.md) | Détecter les tickets bloqués avec un watchdog unique dans `ticketing` | Remplacé par [0021](0021-keep-late-qualification-on-ticket.md) | 2026-12-06 |
| [0016](0016-embeddings-through-gateway.md) | Calculer les embeddings des tickets dans `decision-gateway` | Accepté | 2026-12-06 |
| [0017](0017-ticketing-worker.md) | Ajouter le déployable `ticketing-worker` | Accepté | 2026-12-06 |
| [0018](0018-review-inside-ticket.md) | Faire de la validation d'un brouillon une entité de `Ticket` | Accepté | 2026-12-06 |
| [0019](0019-postgres-role-and-schema-per-context.md) | Isoler chaque contexte dans Postgres par un rôle et un schéma, créés hors d'Alembic | Accepté | 2026-12-07 |
| [0020](0020-expose-answer-confidence-to-rules.md) | Exposer la confiance des réponses aux règles des politiques | Accepté | 2026-12-08 |
| [0021](0021-keep-late-qualification-on-ticket.md) | Garder sur le ticket une qualification arrivée après son escalade | Accepté | 2026-12-10 |
| [0022](0022-tell-late-qualification-from-duplicate.md) | Distinguer une qualification tardive d'un doublon, et rendre le retard visible | Accepté | 2026-12-10 |

Les décisions encore ouvertes sont listées dans la [feuille de route](../architecture/roadmap.md).
