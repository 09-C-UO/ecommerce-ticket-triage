# Modèle de données

Une seule instance Postgres 16 avec l'extension pgvector, un schéma par bounded context et un utilisateur Postgres par contexte. Les tables d'un contexte ne sont lues que par ses propres déployables ; les données d'un autre contexte arrivent uniquement par événement.

## Tables par schéma

| Schéma | Table | Agrégat ou rôle | Colonnes clés |
| --- | --- | --- | --- |
| `ticketing` | `tickets` | `Ticket` | `id`, `tenant_id`, `channel`, `subject`, `subject_redacted`, `body`, `body_redacted`, `status`, `qualification` (JSONB : réponses, décision de tri, règle, version de la politique), `status_deadline_at`, `draft_rejection_count`, `incident_id`, `final_reply`, `sent_at`, `send_idempotency_key`, `version`, `idempotency_key` (unique par tenant), `received_at` |
| `ticketing` | `reviews` | Entité de `Ticket` | `ticket_id`, `draft_number`, `agent_id`, `outcome` (`approved`, `rejected`), `reason`, `edited_draft`, `reviewed_at` |
| `ticketing` | `redactions` | Entité de `Ticket` | `ticket_id`, `placeholder`, `original_value` |
| `ticketing` | `feedback` | Corrections des agents | `ticket_id`, `question_name`, `predicted`, `corrected`, `agent_id` |
| `ticketing` | `tenants` | Module générique | `id`, `name`, `api_key_hash`, `tier` |
| `qualification` | `qualifications` | `Qualification` | `ticket_id`, `answers` (JSONB), `max_level_used`, `cost_usd`, `triage_decision`, `rule_name`, `policy_version`, `version`, `decided_at` |
| `qualification` | `policies` | `Policy` | `tenant_id`, `version`, `rules` (YAML), `is_active` |
| `reply` | `replies` | `Reply` | `ticket_id`, `draft_number`, `draft_redacted`, `rejection_reason`, `status`, `version` |
| `incident` | `incidents` | `Incident` | `id`, `tenant_id`, `centroid` (vector), `ticket_ids`, `window_start`, `status` |
| `incident` | `ticket_embeddings` | Données de travail | `ticket_id`, `tenant_id`, `embedding` (vector), `created_at` |
| `model_gateway` | `budgets` | `Budget` | `tenant_id`, `step`, `month`, `limit_usd`, `spent_usd` |
| `model_gateway` | `llm_calls` | Journal en ajout seul | `id`, `tenant_id`, `ticket_id`, `step`, `level`, `provider`, `model`, `input_tokens`, `output_tokens`, `cached_tokens`, `cost_usd`, `latency_ms`, `cache_hit` |
| `model_gateway` | `model_prices` | Référentiel | `provider`, `model`, `input_per_mtok`, `output_per_mtok`, `cached_per_mtok`, `valid_from` |
| `model_gateway` | `routing_rules` | Référentiel | `step`, `cascade`, `fallback`, `max_level`, `version` |
| `model_gateway` | `prompt_versions` | Référentiel | `name`, `version`, `content`, `status` (`active`, `shadow`, `retired`) |
| chaque schéma | `outbox` | Technique | `id`, `event_type`, `payload` (JSONB), `created_at`, `published_at` |
| chaque schéma | `processed_events` | Technique | `consumer`, `event_id`, `processed_at` (clé primaire sur les deux premières) |

La colonne `version` des agrégats sert au verrou optimiste et à ignorer les événements arrivés dans le désordre.

Les valeurs originales masquées à la réception vivent seulement dans `ticketing` : `tickets.subject`, `tickets.body` et `redactions`. `ticketing-worker` s'en sert pour réinjecter les vraies valeurs dans la réponse avant l'envoi ([ADR 0012](../adr/0012-redact-personal-data-at-reception.md)).

Le dataset doré d'évaluation vit hors de la base de production, en fichiers versionnés dans le dépôt (`eval/golden/*.jsonl`).

*Dernière revue : 2026-12-06*
