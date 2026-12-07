# Vision et périmètre

`triage` trie automatiquement les tickets de support d'un site e-commerce fictif : commandes, livraisons, remboursements. Un modèle classe chaque ticket. Un moteur de règles déterministe prend la décision de tri. Une couche de décision choisit, pour chaque question, le fournisseur le moins cher capable d'y répondre.

Le choix du domaine e-commerce est tracé dans l'[ADR 0002](../adr/0002-e-commerce-domain.md).

## Objectifs produit

- Classer chaque ticket : catégorie, urgence, sentiment, entités, signaux de risque (client VIP, tentative de prompt injection).
- Prendre la décision de tri de façon auditable : réponse automatique, brouillon validé par un agent, ou escalade.
- Détecter les incidents : un pic de tickets similaires ouvre un incident, auquel chaque ticket du groupe est rattaché.
- Mesurer et plafonner le coût par ticket, par tenant et par étape.

## Objectifs d'apprentissage

| Domaine | Concepts pratiqués |
| --- | --- |
| Événementiel | RabbitMQ, contrats d'événements versionnés, outbox transactionnelle, consommateurs idempotents |
| Résilience | Retries avec backoff et jitter, DLQ et replay, circuit breaker, bulkhead, timeouts, chaos testing |
| LLMOps / FinOps | Cascade de modèles, routage par étape, budgets, cache sémantique, évaluation continue |
| Kubernetes | k3d puis k3s, Helm, KEDA, NetworkPolicy, probes, GitOps avec ArgoCD |
| Python / FastAPI | Async, Pydantic v2, SQLAlchemy 2 async, Alembic, pytest |

## Hors périmètre en v1

- Interface front riche : le backoffice se limite à une API et à Swagger.
- Envoi réel d'emails : Mailpit capture les messages sortants.
- Intégration à un vrai CRM ou ERP : un service simulé et volontairement instable (`fake-erp`) le remplace.
- Fine-tuning de modèles.

*Dernière revue : 2026-12-06*
