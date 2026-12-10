# Reprise du travail

Ce fichier dit où en est le projet et quoi faire ensuite. Il se lit au début de chaque session, avec [`MEMORY.md`](MEMORY.md) pour les conventions de travail, et se met à jour à la fin de chaque session.

## Pour démarrer une session

Avant toute proposition, lire :

1. `CONTRIBUTING.md` (flux de travail, Definition of Done, fin de jalon) et `docs/writing-guide.md`.
2. `docs/architecture/code-structure.md` et `docs/architecture/coding-principles.md`.
3. `docs/architecture/event-storming.md` (section « Réception et qualification (J1) »), `docs/event-catalog.md` et `docs/glossary.md`.
4. `docs/architecture/decision-layer.md`, `domain-model.md`, `data-model.md`, `event-flow.md` et `resilience.md`.
5. Les ADR 0005, 0008, 0012, 0017, 0019 et 0020.
6. Le code : `src/triage/` et `tests/`.

## Poste de travail

- Python 3.13 via `uv` ; toujours passer par `uv run`.
- `make install` installe tous les extras et les outils ; `make check` est la porte de la Definition of Done (Docker requis pour markdownlint et lychee).
- `make up` lance Postgres et RabbitMQ (Docker Compose).
- Le remote passe par un alias SSH défini dans `~/.ssh/config` : le recréer sur un nouveau poste. Commits et tags signés en SSH (`commit.gpgsign true`), identité locale au dépôt.
- `scratch/` est un bac à sable personnel, ignoré par Git.

## État : jalon J1, pièce 3 terminée

Critère de sortie de J1 : un ticket reçu revient dans `ticketing` à l'état `QUALIFIED`.

Fait :

- Pièce 1 et 2, contexte `ticketing` : agrégat `Ticket` (`receive`, `record_qualification`), cas d'usage `ReceiveTicket`, ports et fakes en mémoire, `RegexPersonalDataRedactor`.
- Pièce 3, contexte `qualification` :
  - étape 1 : réponses typées et `Policy.apply` ;
  - étape 2 : agrégat `Qualification` (`start`, puis `decide`), événement `QualificationDecided` ;
  - étape 3 : `compile_policy` dans `qualification/infrastructure/yaml_policy.py`, YAML et simpleeval, ADR 0020 ;
  - étape 4 : cas d'usage `QualifyTicket`, ports et fakes, `Questionnaire` aux noms uniques, `FIXED_QUESTIONNAIRE` et `SimulatedDecisionProvider` dans `infrastructure`. Le fournisseur renvoie le coût (`UsdAmount`), porté par `QualificationDecided` et la colonne `cost_usd`.

## Prochaine étape : pièce 4, `contracts/`

Enveloppe commune, `ticket.received` et `qualification.decided` en version 1, d'après `docs/event-catalog.md`, puis les traducteurs du domaine vers les contrats. Régler d'abord la fuite de données personnelles ci-dessous.

## Pièces suivantes de J1

- Pièce 5, persistance : SQLAlchemy async, Alembic avec un dossier de versions par contexte, `outbox` et `processed_events`.
- Pièce 6, plomberie : `platform/messaging` (aio-pika, topologie de l'exchange `tickets`), `platform/outbox`, `outbox-relay`.
- Pièce 7, déployables : `ingest-api`, `qualification-worker` et `ticketing-worker`, puis le test de bout en bout du critère de sortie.

## Points ouverts

- **Fuite de données personnelles (ADR 0012), à régler avant la pièce 4** : `TicketReceived.redacted_message` porte `replacements[].original_value`, en clair. Choisir entre retirer `replacements` de l'événement et les filtrer dans le traducteur vers `contracts`.
- **`max_level_used`** : à calculer depuis `answers` dans le traducteur vers `contracts` (pièce 4). `max()` d'un tuple vide lève : décider la valeur sans réponse.
- **`ScoreQuestion`** : pas encore de question `score` dans le questionnaire, donc pas de type ; à ajouter avec la première.
- **Appel au modèle dans la transaction** : `QualifyTicket` garde la connexion Postgres pendant l'appel au fournisseur. Sans gravité avec le simulé ; à régler en J4 avec `start()` et `decide()` dans deux transactions.
- **ADR 0021 et 0022, à coder avec `RecordQualification`** : `Ticket` garde la qualification reçue (colonne `qualification`), et `record_qualification` renvoie `QualificationRecorded | QualificationArrivedTooLate | DuplicateQualification` au lieu du `return` silencieux actuel ; `ticketing-worker` logue le retard et incrémente `late_qualifications_total`.
- **Réponse absente lue par une condition** : l'erreur de simpleeval remonte telle quelle en J1. Une exception nommée viendra quand la politique déclarera ses questions (J4).
- **Texte masqué de `Qualification` en base** : la table `qualifications` de `data-model.md` n'a ni `subject` ni `body`, alors qu'en J4 `start()` et `decide()` seront dans deux transactions. À régler à la pièce 5.
- **Reconstitution des agrégats** : comment un repository recharge un `Ticket` ou une `Qualification` sans repasser par la factory. À la pièce 5, avec un ADR si besoin.
- Rôle Postgres de `outbox-relay`, limité aux tables `outbox`.
- Dockerfile multi-target, au premier déployable.
- CI GitHub Actions qui lance `make check` (`make lint` a besoin de Docker).
