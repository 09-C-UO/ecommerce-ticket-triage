# Changelog

Ce fichier liste les changements visibles du projet, du plus récent au plus ancien.

Le format suit [Keep a Changelog 1.1.0](https://keepachangelog.com/fr/1.1.0/) et le projet suit le [versionnage sémantique](https://semver.org/lang/fr/). Chaque jalon donne une version mineure : J1 donne `0.1.0`, J7 donne `0.7.0`.

## [Unreleased]

### Added

- Documentation de départ en docs-as-code : `README.md`, `CONTRIBUTING.md`, guide d'écriture et glossaire du langage commun.
- Architecture migrée depuis le document de conception vers `docs/architecture/`, avec les diagrammes C4 de contexte et de conteneurs en Mermaid.
- ADR 0001 à 0011 pour les décisions structurantes prises avant le premier code.
- Licence MIT.
- Event Storming du cycle de vie d'un ticket (`docs/architecture/event-storming.md`) et catalogue des événements d'intégration (`docs/event-catalog.md`).
- ADR 0012 à 0018 : masquage à la réception, envoi des réponses par `ticketing`, nommage des événements, watchdog, embeddings par la gateway, déployable `ticketing-worker`, validation intégrée à `Ticket`.
- Outillage du monorepo : `pyproject.toml` avec un extra par déployable de J1, ruff, mypy strict, pytest et contrats import-linter ; cibles `make check`, `make up` et `make down`.
- Docker Compose (`deploy/compose/compose.yaml`) : Postgres 16 avec pgvector et RabbitMQ 4 avec l'interface de gestion, images épinglées par digest, ports limités à `127.0.0.1`.
- ADR 0019 : un rôle et un schéma Postgres par contexte, créés hors d'Alembic.
- Contrôle de la documentation par markdownlint et lychee dans `make lint`.
- Agrégat `Ticket` du contexte `ticketing` : réception d'un ticket et événement de domaine `TicketReceived`.
- Enregistrement de la qualification sur `Ticket` : passage à `QUALIFIED`, ou directement à `ESCALATED` sur une décision de tri `escalate` ; une qualification tardive est ignorée.
- Cas d'usage `ReceiveTicket` : un doublon de soumission renvoie le ticket déjà reçu ; ports `TicketingUnitOfWork`, `TicketRepository`, `PersonalDataRedactor`, `IdGenerator` et `Clock`, avec leurs fakes en mémoire pour les tests.
- Règle de traitement des erreurs dans `coding-principles.md` : union de résultats nommés pour une issue métier attendue, exception de domaine pour un invariant violé, exception technique traduite dans `entrypoints`.
- Masqueur `RegexPersonalDataRedactor` : emails, téléphones et IBAN remplacés par des marqueurs, une même valeur gardant le même marqueur.
- Politique d'un tenant dans le contexte `qualification` : réponses typées du modèle (`PredicateAnswer`, `ChoiceAnswer`, `ScoreAnswer`), règles appliquées dans l'ordre par `Policy.apply`, la première qui correspond donne la règle appliquée (`AppliedRule`).
- Agrégat `Qualification` du contexte `qualification` : `Qualification.start()` puis `decide()`, qui enregistre l'événement de domaine `QualificationDecided` avec le texte masqué, les réponses et la règle appliquée ; une qualification décidée ne peut pas l'être une seconde fois (`QualificationAlreadyDecided`).
- Compilation d'une politique YAML (`compile_policy`) avec simpleeval : quatre noms exposés (`predicate`, `choice`, `score`, `confidence`), aucune fonction ; syntaxe, noms, schéma et règle par défaut vérifiés au chargement.
- ADR 0020 : la confiance des réponses est exposée aux règles ; il remplace l'ADR 0006.
- Cas d'usage `QualifyTicket` : la politique active du tenant décide à partir des réponses du modèle ; un ticket déjà qualifié n'est pas requalifié, un tenant sans politique active lève `TenantHasNoActivePolicy`. Ports `QualificationUnitOfWork`, `QualificationRepository`, `PolicyRepository`, `DecisionProvider` et `Clock`, avec leurs fakes en mémoire.
- `Questionnaire` : les questions posées au modèle, dont les noms sont uniques tous types confondus (`QuestionNameIsNotUnique`) ; questionnaire fixe `FIXED_QUESTIONNAIRE` pour J1.
- `SimulatedDecisionProvider`, fournisseur sûr de lui et gratuit qui remplace `decision-gateway` en J1.
- ADR 0021 : une qualification arrivée après l'escalade est gardée sur le ticket pour l'agent, sans changer son statut ; il remplace l'ADR 0015.
- ADR 0022 : `Ticket.record_qualification` distinguera une qualification tardive d'un doublon par une union de résultats nommés, et le retard sera compté dans `late_qualifications_total`.
- Coût d'une qualification (`UsdAmount`) : renvoyé par le fournisseur, gardé par `Qualification` et porté par `QualificationDecided` ; colonne `cost_usd` dans la table `qualifications`.

### Changed

- Les cas d'usage vivent dans `application/use_cases/`, un fichier par commande ; une classe porte le nom de ce qu'elle fait, sans suffixe `UseCase`, `Service` ou `Handler`.
- Événements renommés : `ticket.qualified` devient `qualification.decided`, `ticket.awaiting_review` devient `reply.drafted`, `ticket.reviewed` devient `review.rejected` ; `ticket.responded` et `llm.call.recorded` ne sont plus publiés.
- Cycle de vie du ticket : nouveaux états `DRAFT_REJECTED` et `REPLY_APPROVED`, escalade sur échéance dépassée.
- `Review` devient une entité de `Ticket` ; `Reply` se limite aux brouillons.
- Critère de sortie de J1 : un ticket reçu revient dans `ticketing` à l'état `QUALIFIED`.
- L'outbox minimale et `outbox-relay` passent de J2 à J1.
- Le champ `action` de `qualification.decided` devient `triage_decision`, terme du glossaire pour le traitement choisi : réponse automatique, brouillon à valider ou escalade.

### Fixed

- `TicketReceived` ne porte plus les valeurs originales du masquage, conformément à l'ADR 0012 : le masqueur renvoie une `Redaction` (texte masqué et remplacements), que `Ticket` garde, et l'événement ne reçoit que le texte masqué.
