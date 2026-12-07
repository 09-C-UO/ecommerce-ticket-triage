# triage

`triage` trie automatiquement les tickets de support d'un site e-commerce fictif. Un modèle classe chaque ticket, des règles déterministes décident s'il faut répondre automatiquement, proposer un brouillon à un agent ou escalader, et une cascade choisit le fournisseur de modèle le moins cher capable de répondre.

C'est un projet d'apprentissage : architecture événementielle avec RabbitMQ, DDD, LLMOps et FinOps, Kubernetes avec k3d puis k3s.

## État du projet

Le projet est en conception : l'architecture et les décisions sont écrites, aucun code n'est encore exécutable. Le premier jalon, J1, fera traverser tout le pipeline à un ticket, en Docker Compose. Voir la [feuille de route](docs/architecture/roadmap.md).

## Prérequis

| Outil | Version | Vérification |
| --- | --- | --- |
| uv | 0.9 ou plus | `uv --version` |
| Python | 3.13, installé et choisi par uv | `uv python find 3.13` |
| Git | toute version récente | `git --version` |

`uv python find 3.13` affiche le chemin d'un interpréteur 3.13. Si la commande échoue, `uv python install 3.13` l'installe. Le `python3` du système peut être une autre version : passer toujours par `uv run`.

Docker et k3d seront nécessaires à partir des jalons J1 et J3.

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
