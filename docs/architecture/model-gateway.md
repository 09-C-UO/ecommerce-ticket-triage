# Passerelle LLM

`decision-gateway` est le seul composant qui parle aux fournisseurs de modèles. Il centralise le routage, la protection des fournisseurs, les budgets et la mesure des coûts, ce qui garde les workers simples.

## Routage par étape

Une table de routage, versionnée en base, associe chaque étape à sa cascade et à ses fournisseurs de repli.

| Étape | Cascade | Repli si le fournisseur est indisponible | Budget par appel |
| --- | --- | --- | --- |
| `classify` | niveaux 0 → 1 → 2 | Niveau 1 seul, confiance plafonnée, puis `draft_for_review` forcé | à définir |
| `safety` | niveaux 1 → 2 | Escalade humaine systématique | à définir |
| `draft` | niveau 3, gamme intermédiaire | Second fournisseur génératif | à définir |
| `agent_erp` | niveau 3, gamme haute | Escalade humaine | à définir |
| `incident` | endpoint d'embedding, même modèle que le niveau 0 | Retry par paliers dans `incident-detector` | à définir |

Le repli privilégie la sûreté : quand la qualité baisse, plus de tickets passent par un humain, jamais l'inverse.

## Protection des fournisseurs

- Un circuit breaker par fournisseur, état partagé dans Redis entre réplicas.
- Un rate limiter token bucket par fournisseur (requêtes et tokens par minute) et par tenant.
- Un pool de connexions et un sémaphore de concurrence par fournisseur (bulkhead) : un fournisseur lent ne consomme pas les connexions des autres.

## Budgets et dégradation

- Budget mensuel par tenant et par étape, décompté dans Redis, réconcilié chaque nuit avec Postgres.
- À 80 % du budget : `max_level` baisse d'un cran pour l'étape concernée.
- À 100 % : plus d'appel cloud. La cascade s'arrête au niveau local et les tickets incertains passent en validation humaine.

## Embeddings

Un endpoint dédié, distinct de l'API de questions, calcule l'embedding d'un texte masqué pour `incident-detector` ([ADR 0016](../adr/0016-embeddings-through-gateway.md)). Il utilise le même modèle que le niveau 0 et le cache sémantique : une seule version de modèle à suivre.

## Cache sémantique

Avant tout appel, l'embedding de l'entrée est comparé aux entrées récentes du même tenant et de la même étape. Au-dessus d'un seuil de similarité, la réponse en cache est réutilisée.

Le cache est désactivé pour `safety` : une injection légèrement modifiée ne doit pas hériter d'un verdict « sûr ».

## Comptabilité

Chaque appel produit une ligne `llm_calls` et des métriques Prometheus : tenant, ticket, étape, niveau, fournisseur, modèle, tokens d'entrée et de sortie, tokens en cache, coût calculé, latence, cache hit.

Les tarifs sont stockés dans une table `model_prices` datée, jamais en dur dans le code. Le coût du niveau local est estimé à partir de la consommation électrique et du temps GPU, pour comparer self-hosted et cloud.

## Prompts versionnés et shadow mode

Les instructions des questions et les prompts de rédaction sont versionnés en base. Une nouvelle version peut tourner en shadow : elle est appelée en parallèle, son résultat est enregistré mais jamais utilisé, puis comparé à la version active.

*Dernière revue : 2026-12-06*
