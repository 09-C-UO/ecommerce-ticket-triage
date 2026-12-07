# Observabilité et évaluation

Trois questions doivent avoir une réponse chiffrée à tout moment : le système tient-il la charge, combien coûte un ticket, et les décisions sont-elles justes.

## Signaux techniques

- Logs JSON via structlog, avec `correlation_id`, `ticket_id` et `tenant_id` sur chaque ligne.
- Traces OpenTelemetry propagées dans les en-têtes RabbitMQ : un ticket se suit de `ingest-api` à l'envoi par `ticketing-worker` dans une seule trace (Tempo ou Jaeger).
- Métriques Prometheus : profondeur des files et des DLQ, taux de retry, état des circuit breakers, latence par étape, délai de bout en bout par ticket.
- Tableaux Grafana et alertes : DLQ non vide, circuit ouvert plus de 5 minutes, file qui grossit sans que KEDA suive.

## Signaux LLM et coûts

- Langfuse auto-hébergé dans le cluster : chaque appel de `decision-gateway` y devient une trace avec prompt, version, modèle, tokens et coût.
- Tableaux de coûts à partir de `llm_calls` : coût moyen par ticket, répartition par niveau de cascade, taux de cache hit, consommation du budget par tenant.
- Indicateur clé de la cascade : part des questions résolues au niveau 0 ou 1.

## Évaluation

- Dataset doré : quelques centaines de tickets synthétiques étiquetés à la main (catégorie, urgence, prédicats, décision de tri attendue), dont un jeu de tickets malveillants.
- Mesures par question : précision, rappel, calibration (une probabilité de 0.9 doit être juste environ 9 fois sur 10), coût par ticket.
- Mesure de bout en bout : taux de mauvaise réponse automatique, taux d'escalade, taux de validation humaine.
- La CI rejoue le dataset à chaque changement de prompt, de modèle, de seuil ou de règle ; une régression au-delà d'une tolérance bloque la fusion.
- Les corrections des agents (`feedback.recorded`) enrichissent le dataset et servent à réentraîner le niveau 0.
- Les seuils de la cascade et de la politique sont recalculés par un CronJob hebdomadaire et proposés comme nouvelle version de politique, jamais appliqués automatiquement.

*Dernière revue : 2026-12-06*
