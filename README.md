# Tri automatique des tickets d'assistance e-commerce

Lorsqu'un client écrit au service d'assistance d'une boutique en ligne, son message parvient d'abord à ce système, qui en retire aussitôt les données personnelles. Un modèle de langage répond ensuite à une série de questions : la demande est-elle simple, le client est-il mécontent, le message dissimule-t-il une tentative d'injection ? Ces réponses ne suffisent toutefois pas à décider. Ce sont les règles propres à chaque boutique qui tranchent, en choisissant entre une réponse automatique, un brouillon soumis à un agent ou une escalade. Par ailleurs, afin de contenir les coûts, chaque question s'adresse d'abord au fournisseur de modèle le moins cher ; elle ne remonte vers un fournisseur plus onéreux que si la réponse obtenue manque d'assurance.

La boutique, en revanche, est fictive, car le projet poursuit avant tout un objectif d'apprentissage. Mené en binôme avec un assistant, il permet d'explorer l'architecture événementielle avec RabbitMQ, la conception pilotée par le domaine (DDD), l'exploitation des modèles de langage (LLMOps) et la maîtrise des coûts du cloud (FinOps), puis Kubernetes, d'abord avec k3d, ensuite avec k3s.

## Où en est le projet

Le premier jalon, J1, est en cours. Il vise à faire traverser l'ensemble du parcours à un ticket, de sa réception jusqu'à la décision de tri, le tout sous Docker Compose. Le domaine sait déjà recevoir un ticket et prendre cette décision, et des tests en attestent ; or il lui manque encore la persistance, la messagerie et les services à déployer, qui constituent donc les prochaines étapes. La [feuille de route](docs/architecture/roadmap.md) détaille la suite, tandis que [REPRISE.md](REPRISE.md) décrit l'état de la session en cours.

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

Le flux de travail, la Definition of Done et le cycle des versions figurent dans [CONTRIBUTING.md](CONTRIBUTING.md) ; quant aux conventions du travail en binôme, elles se trouvent dans [MEMORY.md](MEMORY.md).

## Licence

Le projet est distribué sous licence MIT : voir [LICENSE](LICENSE).
