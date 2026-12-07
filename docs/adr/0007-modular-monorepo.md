# 0007. Organiser le code en monorepo modulaire, un package et un module par bounded context

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Le système compte cinq bounded contexts et huit déployables : six applicatifs, `outbox-relay` et `fake-erp`. Une seule personne maintient le code. Comment découper dépôts et packages sans dupliquer la plomberie ni laisser les contextes se mélanger ?

## Critères de décision

- Les frontières entre contextes sont vérifiées automatiquement.
- Aucun chemin en double du type `ingest_api/src/ingest_api`.
- Chaque déployable n'installe que ses dépendances.
- Un seul lockfile, une seule CI.

## Options considérées

### Un dépôt par service

- Pour : isolation maximale.
- Contre : versions des contrats à synchroniser entre dépôts ; huit CI pour une personne.

### Monorepo avec un package par déployable

- Pour : isolation des dépendances par package.
- Contre : chemins en double ; un contexte réparti sur plusieurs packages.

### Monorepo avec un package `triage` et un module par bounded context

- Pour : un module = un contexte ; extras du `pyproject.toml` par déployable ; frontières vérifiées par import-linter.
- Contre : l'isolation repose sur un outil, pas sur des packages séparés.

## Décision

Le code vit dans un seul package Python, `triage`, avec un module par bounded context (`ticketing`, `qualification`, `reply`, `incident`, `model_gateway`) et trois modules partagés (`contracts`, `shared_kernel`, `platform`). Chaque contexte suit une architecture hexagonale en quatre couches.

## Conséquences

### Positives

- import-linter casse le build si un contexte en importe un autre ou si une couche importe vers l'extérieur.
- Un Dockerfile multi-target construit chaque déployable.

### Négatives

- Une erreur de configuration des extras peut embarquer des dépendances inutiles dans une image.

## Liens

- [Structure du code](../architecture/code-structure.md)
- [Modèle du domaine](../architecture/domain-model.md)
