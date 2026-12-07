# 0014. Nommer un événement d'intégration d'après son agrégat producteur, et ne le publier que s'il a un consommateur

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Le catalogue initial mélangeait des faits et des états (`ticket.awaiting_review`), et préfixait par `ticket.` des événements produits par `reply`. Il listait aussi des événements sans consommateur (`llm.call.recorded`). Le nom d'un événement devient une clé de routage RabbitMQ et un contrat versionné : le changer après J1 coûte cher.

## Critères de décision

- Le nom dit qui parle et ce qui s'est passé.
- Un contrat publié a au moins un consommateur dans un autre contexte.
- Les noms se fixent avant le premier contrat écrit dans `contracts/`.

## Options considérées

### `<agrégat producteur>.<fait au passé>`

- Pour : la clé de routage désigne le producteur, car un agrégat n'existe que dans un seul contexte ; le verbe au passé distingue un fait d'un état.
- Contre : renomme quatre événements du catalogue initial.

### `ticket.<fait au passé>` pour tout

- Pour : le sujet commun est le ticket.
- Contre : la clé de routage ne dit plus qui produit l'événement ; un abonnement par producteur devient impossible.

### Garder l'existant

- Pour : aucun changement.
- Contre : `ticket.awaiting_review` décrit un état ; les préfixes trompent sur la propriété.

## Décision

Un événement d'intégration se nomme `<agrégat producteur>.<fait au passé>` en snake_case : `ticket.received`, `qualification.decided`, `reply.drafted`, `review.rejected`. Un fait sans consommateur dans un autre contexte reste un événement de domaine, interne à son contexte.

## Conséquences

### Positives

- Le [catalogue des événements](../event-catalog.md) ne contient que des contrats utiles : six au lieu de huit.
- `llm.call.recorded` disparaît : la table `llm_calls` et les métriques Prometheus suffisent, et le coût par ticket voyage dans `qualification.decided`.

### Négatives

- Les ADR antérieurs citent les anciens noms (`ticket.qualified` dans l'[ADR 0008](0008-qualification-worker.md)) ; un ADR accepté ne se modifie pas, ces mentions restent historiques.
- Un événement interne qui gagne un consommateur devient un contrat : un ajout au catalogue et une version 1.

## Liens

- [Catalogue des événements](../event-catalog.md)
- [Event Storming](../architecture/event-storming.md)
- Remplace : —
- Remplacé par : —
