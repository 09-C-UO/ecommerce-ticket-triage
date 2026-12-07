# Infrastructure Kubernetes

Le projet démarre sur k3d (k3s dans Docker) en local, puis passe sur k3s installé sur deux ou trois petits VPS pour un vrai cluster multi-nœuds. k3s est une distribution Kubernetes certifiée et allégée : les manifests et charts Helm restent identiques d'un environnement à l'autre. Ce choix est tracé dans l'[ADR 0009](../adr/0009-k3d-then-k3s.md).

## Objets par composant

| Composant | Objets Kubernetes | Scaling |
| --- | --- | --- |
| `ingest-api`, `backoffice-api` | Deployment, Service, Ingress (Traefik, fourni par k3s), PodDisruptionBudget | HPA sur le CPU |
| `decision-gateway` | Deployment, Service interne | HPA sur le CPU |
| `qualification-worker`, `responder`, `incident-detector` | Deployment sans Service | KEDA sur la longueur de leur file RabbitMQ, jusqu'à zéro réplica |
| `ticketing-worker` | Deployment sans Service | KEDA sur la longueur de sa file, au moins un réplica pour le watchdog |
| `outbox-relay` | Deployment, 1 réplica ou plusieurs grâce à `SKIP LOCKED` | fixe |
| Postgres | Opérateur CloudNativePG (Cluster, sauvegardes) | fixe |
| RabbitMQ | Opérateur RabbitMQ Cluster | fixe |
| Redis | Chart Helm, StatefulSet | fixe |
| Migrations Alembic | Job lancé en hook Helm `pre-upgrade` | — |
| Recalibration des seuils, réentraînement niveau 0 | CronJob | — |
| Ollama | Hors cluster au départ, sur l'hôte, exposé par un Service sans selector + EndpointSlice | — |
| Observabilité | kube-prometheus-stack, Loki, Tempo, Langfuse (charts Helm) | fixe |

## Conventions pour chaque pod applicatif

- Probes : readiness vérifie Postgres et RabbitMQ, liveness vérifie seulement que le processus répond.
- `resources.requests` et `limits` définis partout, sinon le budget mémoire local déraille (voir [environnement local](local-environment.md)).
- Arrêt propre sur `SIGTERM` : le worker arrête de consommer, termine le message en cours, puis sort (`terminationGracePeriodSeconds` supérieur au traitement le plus long).
- Images non-root, système de fichiers en lecture seule.

## Packaging et livraison

- Un chart Helm par service applicatif, issu d'un chart de base commun ; un chart parapluie pour l'ensemble.
- Valeurs par environnement : `values-local.yaml` (k3d), `values-vps.yaml` (k3s).
- GitHub Actions : tests, évaluation sur le dataset doré, build et push des images, mise à jour du tag dans le dépôt de déploiement.
- ArgoCD synchronise le cluster depuis Git ; aucun `kubectl apply` manuel après la mise en place de GitOps.

*Dernière revue : 2026-12-06*
