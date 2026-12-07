# triage

`triage` trie automatiquement les tickets de support d'un site e-commerce fictif. Un modèle classe chaque ticket, des règles déterministes décident s'il faut répondre automatiquement, proposer un brouillon à un agent ou escalader, et une cascade choisit le fournisseur de modèle le moins cher capable de répondre.

C'est un projet d'apprentissage : architecture événementielle avec RabbitMQ, DDD, LLMOps et FinOps, Kubernetes avec k3d puis k3s.

## État du projet

Le projet est en conception : l'architecture, les décisions et l'outillage sont en place, aucun code applicatif n'est encore écrit. Le premier jalon, J1, fera traverser tout le pipeline à un ticket, en Docker Compose. Voir la [feuille de route](docs/architecture/roadmap.md).

## Prérequis

| Outil | Version | Vérification |
| --- | --- | --- |
| uv | 0.9 ou plus | `uv --version` |
| Python | 3.13, installé et choisi par uv | `uv python find 3.13` |
| Git | toute version récente | `git --version` |
| Docker | avec Compose v2 | `docker compose version` |

`uv python find 3.13` affiche le chemin d'un interpréteur 3.13. Si la commande échoue, `uv python install 3.13` l'installe. Le `python3` du système peut être une autre version : passer toujours par `uv run`.

k3d sera nécessaire à partir du jalon J3.

## Premiers pas

1. Copier `deploy/compose/.env.example` vers `deploy/compose/.env` et remplacer chaque `change-me` par un mot de passe.
2. Lancer `make install`. uv crée `.venv` avec toutes les dépendances. En cas d'échec, vérifier `uv python find 3.13`.
3. Lancer `make up`. La commande rend la main quand Postgres et RabbitMQ sont `Healthy`. En cas d'échec, `docker compose --file deploy/compose/compose.yaml logs` montre la cause.
4. Lancer `make check`. Tous les contrôles passent.

`make help` liste les autres commandes ; `make down` arrête la pile en gardant les données.

## Documentation

- [Accueil de la documentation](docs/index.md) : par où commencer selon ce que vous cherchez.
- [Architecture](docs/architecture/index.md) : contexte, conteneurs, domaine, flux événementiel.
- [Décisions d'architecture](docs/adr/index.md) : un ADR par choix structurant.
- [Glossaire](docs/glossary.md) : le langage commun du domaine.
- [CHANGELOG](CHANGELOG.md) : les changements, une version par jalon.

## Contribuer

Le flux de travail, la Definition of Done et le cycle de version sont dans [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Le projet est distribué sous licence MIT : voir [LICENSE](LICENSE).
