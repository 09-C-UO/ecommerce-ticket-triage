# Architecture

Ces pages expliquent comment `triage` est construit et pourquoi. Les décisions elles-mêmes, avec leurs alternatives, sont dans les [ADR](../adr/index.md).

## Comprendre le système

1. [Vue d'ensemble](overview.md) : vision, objectifs, hors périmètre.
2. [Contexte (C4 niveau 1)](context.md) : le système, ses utilisateurs et ses systèmes externes.
3. [Conteneurs (C4 niveau 2)](containers.md) : les déployables et leurs échanges.
4. [Modèle du domaine](domain-model.md) : bounded contexts, context map, agrégats.
5. [Flux événementiel](event-flow.md) : broker, enveloppe, cycle de vie du ticket.
6. [Event Storming](event-storming.md) : chronologie d'un ticket, commandes, policies et hot spots.

## Comprendre une partie

- [Couche de décision](decision-layer.md) : cascade de fournisseurs et moteur de règles.
- [Passerelle LLM](model-gateway.md) : routage, budgets, cache, comptabilité.
- [Résilience](resilience.md) : outbox, idempotence, retries, DLQ, circuit breaker.
- [Modèle de données](data-model.md) : schémas et tables par contexte.
- [Sécurité](security.md) : données personnelles, prompt injection, multi-tenant.
- [Observabilité et évaluation](observability.md).
- [Kubernetes](kubernetes.md) et [environnement local](local-environment.md).

## Écrire le code

- [Structure du code](code-structure.md) : arborescence, couches, règles d'import.
- [Principes d'écriture du code](coding-principles.md).
- [Patterns de conception](design-patterns.md), retenus et écartés.

## Piloter le projet

- [Feuille de route](roadmap.md) : jalons et décisions ouvertes.
- [Angles morts](risks.md) : risques connus et réponses prévues.

*Dernière revue : 2026-12-06*
