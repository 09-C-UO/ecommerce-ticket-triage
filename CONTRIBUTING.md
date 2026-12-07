# Contribuer à triage

`triage` est un projet solo, mené en peer programming avec un assistant. Ce fichier fixe le flux de travail et la Definition of Done ; les règles d'écriture sont dans le [guide d'écriture](docs/writing-guide.md).

## Flux de travail

- Les commits vont directement sur `main`. C'est une exception assumée pour un projet solo : sans relecteur humain, une pull request n'apporte pas de revue.
- Messages de commit au format Conventional Commits : `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
- Un commit contient le code et la documentation qui le décrit, jamais l'un sans l'autre.

## Definition of Done

Un changement est terminé quand toutes les cases qui le concernent sont cochées.

- [ ] Les tests passent.
- [ ] Les contrôles automatiques passent (ruff, mypy, import-linter, une fois l'outillage en place).
- [ ] Une décision structurante a son ADR (règle des trois questions sur cinq, voir [ADR-0001](docs/adr/0001-record-architecture-decisions.md)).
- [ ] Un conteneur, un système externe ou une relation a changé : les diagrammes C4 sont à jour.
- [ ] Un nouveau terme métier apparaît : il est dans le [glossaire](docs/glossary.md).
- [ ] Un événement change : le catalogue du [flux événementiel](docs/architecture/event-flow.md) est à jour.
- [ ] Une alerte ou une procédure d'exploitation apparaît : son runbook existe (à partir de J2).
- [ ] Un changement visible par l'utilisateur est noté dans `CHANGELOG.md`, section `[Unreleased]`.
- [ ] Le diff de documentation a été relu une fois rendu sur GitHub, flèches des diagrammes comptées.

## Fin de jalon

Chaque jalon donne une version mineure : J1 donne `0.1.0`, J2 `0.2.0`, et ainsi de suite jusqu'à J7.

1. Relire toutes les pages vivantes de `docs/` et mettre à jour leur ligne `Dernière revue`.
2. Faire jouer le `README.md` par un relecteur qui n'a pas le contexte (un sous-agent neuf qui ne reçoit que le README), dans un dossier vierge. Corriger chaque écart.
3. Dans `CHANGELOG.md`, renommer `[Unreleased]` en `[0.N.0] - AAAA-MM-JJ` et ouvrir une nouvelle section `[Unreleased]` vide.
4. Mettre à jour la version dans `pyproject.toml`.
5. Committer avec le message `chore: release 0.N.0`, puis poser un tag annoté : `git tag -a v0.N.0 -m "J<N> : <titre du jalon>"`.
6. Refaire l'[auto-évaluation de la documentation](docs/self-assessment.md).

## Écrire un ADR

1. Copier `docs/adr/template.md` vers `docs/adr/NNNN-titre-en-kebab-case.md`, avec le numéro suivant.
2. Remplir les critères avant de comparer les options, et garder au moins deux options.
3. Passer le statut à `Accepté` au moment du commit, et ajouter la ligne dans `docs/adr/index.md`.
4. Pour changer une décision acceptée, écrire un nouvel ADR ; dans l'ancien, ne changer que le statut : `Remplacé par ADR-NNNN`.
