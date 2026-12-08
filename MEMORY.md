# Conventions de travail

Ce fichier fixe la façon de travailler en peer programming avec l'assistant. L'état du projet est dans [`REPRISE.md`](REPRISE.md).

## Mode de travail

- L'assistant présente le plan et les choix structurants avec une recommandation, puis attend la décision. Il explique brièvement chaque concept nouveau pour le projet.
- Depuis la pièce 3 de J1, l'assistant écrit le code et les tests, puis passe `make check`. Sur « je tape celle-ci », il revient au mode où il donne le pseudo-code, les modules et les tests attendus, puis relit.
- Relecture : problèmes classés par gravité (bugs, mypy, nommage, commentaires, forme), corrections en blocs `diff`.
- « corrige » : l'assistant corrige, montre le diff par rapport à la version d'origine, et sauvegarde celle-ci avant d'écraser.
- « ici, pour la copier » : fichier complet dans la réponse, vérifié avec `make check`, jamais laissé dans le dépôt.
- La plomberie technique (`platform/`, configuration) s'écrit après accord.
- Les bases de l'architecture hexagonale (ports, adapters, cas d'usage, Unit of Work) sont connues : ne pas les réexpliquer.
- Si le code contredit un ADR ou la documentation d'architecture, le signaler et demander.

## Commits

- L'assistant ne committe que sur demande explicite (« commit ») et ne pousse jamais sans demande.
- Conventional Commits : `feat:` sans espace avant les deux-points, sujet sur une ligne, corps après une ligne vide.
- Aucun trailer `Co-Authored-By` ni aucune mention de l'assistant dans les commits.
- Un commit contient le code et la doc qui le décrit. Avant un commit : doc touchée et `CHANGELOG.md` (`[Unreleased]`) à jour, `make check` vert.

## Style du code

- Le code se lit comme un livre : noms du [glossaire](docs/glossary.md), aucune abréviation, commentaires pour le pourquoi seulement.
- Un nom s'explique dans son bounded context : contester les noms génériques (`action`, `status`, `event`) pendant les relectures.
- Aucun paramètre spéculatif, aucun booléen qui change le comportement, pas d'abstraction avant le deuxième usage réel, sauf les ports. Moins de code, moins de surface d'attaque.
- Builders de test en arguments nommés uniquement (`*`).
- Règles complètes : `docs/architecture/coding-principles.md`.

## Documentation

- `docs/` dans le dépôt est la source de vérité ; l'ancien document de conception hors dépôt est archivé : ne pas le lire ni le modifier.
- Documentation en français ; noms de code, de fichiers et d'événements en anglais, entre backticks.
- Un ADR accepté ne change pas : un changement de décision crée un nouvel ADR, l'ancien ne change que de statut.
