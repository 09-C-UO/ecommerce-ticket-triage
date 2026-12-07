# Jalons et décisions ouvertes

Le projet avance en sept jalons, chacun fermé par un critère vérifiable et publié comme une version du CHANGELOG. J4 est le cœur du projet.

L'outbox arrive dès J1 : aucun handler ne publie directement dans le broker ([résilience](resilience.md)). J1 la livre sans retries ni DLQ, que J2 ajoute.

La résilience vient avant Kubernetes : un bug d'idempotence est plus simple à trouver dans Docker Compose que dans un cluster. Le GPU dans le cluster reste un bonus après J7.

## Jalons

| Jalon | Contenu | Critère de sortie | Version |
| --- | --- | --- | --- |
| J1 · Socle événementiel en Docker Compose | `ingest-api`, `qualification-worker` avec modèle simulé, `ticketing-worker`, outbox minimale et `outbox-relay`, RabbitMQ | Un ticket reçu revient dans `ticketing` à l'état `QUALIFIED` | 0.1.0 |
| J2 · Résilience | Idempotence, retries par paliers, DLQ et replay, purge de l'outbox | 1 000 tickets sous panne : aucune perte, aucun doublon | 0.2.0 |
| J3 · Kubernetes de base sur k3d | Charts Helm, probes, opérateurs Postgres et RabbitMQ, Job | Pipeline complet déployé par Helm | 0.3.0 |
| J4 · Couche de décision | Gateway, cascade niveaux 1 à 3, budgets, dataset doré | Coût par ticket et précision mesurés sur le dataset | 0.4.0 |
| J5 · Scaling et observabilité | KEDA, HPA, Prometheus, Grafana, OpenTelemetry, Langfuse | KEDA ajoute des workers quand la file grossit | 0.5.0 |
| J6 · Produit avancé | Niveau 0, `incident-detector`, agent ERP, PII, injection | Pic simulé détecté, injections bloquées | 0.6.0 |
| J7 · Prod-like et GitOps | NetworkPolicy, Sealed Secrets, ArgoCD, Chaos Mesh, k3s sur VPS | Déploiement par Git seul, chaos test réussi | 0.7.0 |

Les risques à traiter jalon par jalon sont dans [angles morts](risks.md).

## Décisions prises

Chaque décision prise a son ADR : voir l'[index des ADR](../adr/index.md).

## Décisions encore ouvertes

| Sujet | Jalon | Options |
| --- | --- | --- |
| Dataset doré | J2 | Générer les tickets synthétiques avec un LLM puis les étiqueter à la main, ou partir d'un dataset public de support client e-commerce |
| Probabilités du niveau 1 | J4 | Vérifier si la version d'Ollama installée expose les logprobs ; sinon vote sur plusieurs échantillons, ou passage à vLLM |
| Fournisseur génératif du niveau 3 | J4 | Un fournisseur principal et un second pour le repli |
| Budgets par appel et par tenant | J4 | Valeurs à fixer une fois les coûts réels mesurés |
| Échéances du watchdog par état | J2 | Durées à fixer pour `RECEIVED`, `QUALIFIED`, `AWAITING_REVIEW` et `DRAFT_REJECTED` |
| Vie d'un incident | J6 | Rattacher un ticket à un incident déjà détecté ; fermer un incident |
| Validation d'un remboursement | J6 | Publier la validation d'un brouillon si `reply` doit exécuter le remboursement |

*Dernière revue : 2026-12-06*
