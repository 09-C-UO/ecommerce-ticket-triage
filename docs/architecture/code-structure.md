# Arborescence et couches

Le code vit dans un seul package Python 3.13 ([ADR 0010](../adr/0010-python-3-13.md)), `triage`, organisé en un module par bounded context. Chaque contexte suit une architecture hexagonale en quatre couches. Les dépendances pointent vers le domaine, jamais l'inverse.

Ce monorepo modulaire évite les chemins en double du type `ingest_api/src/ingest_api`. Chaque déployable n'installe que ses dépendances grâce aux extras du `pyproject.toml`. Le choix est tracé dans l'[ADR 0007](../adr/0007-modular-monorepo.md).

## Arborescence du monorepo

```text
triage/
├── pyproject.toml                    # package unique, extras par déployable, ruff, mypy, import-linter
├── uv.lock
├── Makefile                          # make check, make up : make help liste les cibles
├── Dockerfile                        # multi-target, ARG SERVICE choisit le déployable
├── src/triage/
│   ├── platform/                     # technique pur, aucun concept métier
│   │   ├── messaging/                # aio-pika : connexion, topologie, consumer de base, retries, DLQ
│   │   ├── outbox/
│   │   ├── idempotency/
│   │   ├── persistence/              # engine async, UnitOfWork de base
│   │   ├── resilience/               # circuit breaker, timeouts
│   │   ├── observability/            # structlog, OpenTelemetry, métriques
│   │   └── settings.py
│   ├── contracts/                    # Published Language
│   │   ├── envelope.py
│   │   ├── ticketing_events_v1.py
│   │   ├── qualification_events_v1.py
│   │   ├── reply_events_v1.py
│   │   ├── incident_events_v1.py
│   │   └── model_gateway_api_v1.py   # questions, réponses, niveaux
│   ├── shared_kernel/
│   │   └── identifiers.py            # TenantId, TicketId : rien d'autre
│   ├── ticketing/
│   │   ├── domain/
│   │   │   ├── ticket.py             # agrégat Ticket et son cycle de vie
│   │   │   ├── review.py             # entité Review, validation d'un brouillon
│   │   │   ├── submission.py         # value objects de ce que le client a soumis
│   │   │   ├── ticket_status.py
│   │   │   ├── events.py             # événements de domaine
│   │   │   └── errors.py
│   │   ├── application/
│   │   │   ├── ports.py              # TicketRepository, UnitOfWork, Clock
│   │   │   └── use_cases/            # un fichier par cas d'usage, nommé comme sa commande
│   │   │       ├── receive_ticket.py
│   │   │       ├── record_qualification.py
│   │   │       ├── approve_draft.py
│   │   │       └── send_reply.py
│   │   ├── infrastructure/
│   │   │   ├── persistence/          # tables, repositories, unit_of_work
│   │   │   └── messaging/            # traducteur domaine vers contrats
│   │   └── entrypoints/
│   │       ├── ingest_http/          # déployable ingest-api : app, routes, bootstrap
│   │       ├── backoffice_http/      # déployable backoffice-api
│   │       └── ticketing_worker/     # déployable ticketing-worker : consumer, envoi, watchdog
│   ├── qualification/                # même découpage ; domain/ contient policy_evaluator.py
│   ├── reply/                        # infrastructure/erp/ = Anti-Corruption Layer
│   ├── incident/
│   ├── model_gateway/                # infrastructure/providers/ = une ACL par fournisseur
│   └── outbox_relay/                 # déployable technique, s'appuie sur platform/outbox
├── migrations/                       # Alembic, un dossier de versions par contexte
├── tests/                            # même arborescence que src/triage
│   ├── ticketing/
│   │   ├── builders.py               # objets de test prêts à l'emploi
│   │   ├── fakes.py                  # adapters en mémoire des ports
│   │   ├── unit/                     # domaine et application, fakes en mémoire, zéro I/O
│   │   └── integration/              # Postgres et RabbitMQ réels via testcontainers
│   ├── contracts/                    # compatibilité des événements publiés
│   └── architecture/                 # test qui fait respecter les contrats import-linter
├── tools/
│   ├── fake_erp/
│   └── load/                         # générateur de tickets, scénarios de chaos
├── eval/
│   ├── golden/*.jsonl
│   └── run_eval.py
├── docs/                             # documentation docs-as-code (ADR, architecture, glossaire)
├── deploy/
│   ├── compose/                      # compose.yaml, .env.example, postgres/initdb/
│   ├── helm/                         # base-service, chart parapluie, values-local, values-vps
│   └── argocd/
└── .github/workflows/
```

## Règles vérifiées par import-linter

- Dans chaque contexte : `entrypoints` → `infrastructure` → `application` → `domain`, jamais dans l'autre sens.
- Indépendance des contextes : `ticketing`, `qualification`, `reply`, `incident` et `model_gateway` ne s'importent jamais entre eux. Ils ne partagent que `contracts`, `shared_kernel` et `platform`.
- `domain` et `application` n'importent aucun framework : ni Pydantic, ni SQLAlchemy, ni FastAPI, ni aio-pika, ni httpx.
- `platform` n'importe aucun contexte.

Les contrats vivent dans `pyproject.toml`, section `[tool.importlinter]`. Ils ne nomment que les contextes qui existent : `ticketing` et `qualification` en J1, puis un de plus à chaque jalon qui en ajoute un. Le test `tests/architecture/test_import_contracts.py` les exécute, donc `make test` casse dès qu'une flèche est violée.

## Couches d'un service

| Couche | Contient | Peut importer | Ne doit jamais importer |
| --- | --- | --- | --- |
| `domain` | Entités, value objects, machine à états du ticket, événements de domaine, règles métier pures | Bibliothèque standard uniquement | Pydantic, SQLAlchemy, FastAPI, aio-pika, httpx |
| `application` | Cas d'usage (un par fichier, dans `use_cases/`), ports définis comme `Protocol` | `domain` | `infrastructure`, `entrypoints`, tout framework |
| `infrastructure` | Adapters qui implémentent les ports : repositories SQLAlchemy, Unit of Work, publisher, clients HTTP des fournisseurs | `application`, `domain`, `platform`, `contracts` | `entrypoints` |
| `entrypoints` | Routers FastAPI, consumers aio-pika, DTO HTTP, traduction des erreurs en codes HTTP ou en décision ack, retry ou DLQ | `application`, bootstrap | Accès direct à la base ou au broker |

Chaque déployable a son `bootstrap.py` dans son dossier `entrypoints/`. C'est le seul endroit qui connaît toutes les couches : il instancie les adapters et les injecte dans les cas d'usage. FastAPI `Depends` ne sert qu'à récupérer ces cas d'usage dans les routes, jamais à construire de la logique.

## SOLID appliqué

| Principe | Application concrète |
| --- | --- |
| Responsabilité unique | Un handler par cas d'usage (`ReceiveTicket`, `QualifyTicket`, `SendReply`) ; le router HTTP ne fait que traduire |
| Ouvert / fermé | Ajouter un fournisseur = ajouter une classe qui implémente `DecisionProvider`, sans toucher à la cascade |
| Substitution de Liskov | Une suite de tests de contrat commune tourne contre chaque fournisseur et chaque repository (fake en mémoire et SQLAlchemy) |
| Ségrégation des interfaces | Ports petits et spécialisés : `TicketRepository`, `EventPublisher`, `Clock`, `IdGenerator`, plutôt qu'un service « base de données » générique |
| Inversion des dépendances | `application` dépend de `Protocol` ; les implémentations sont choisies dans `bootstrap.py`, ce qui permet les tests unitaires sans I/O |

## ACID appliqué

ACID s'applique à l'intérieur d'un service, dans une transaction Postgres. Entre services, il n'y a pas de transaction distribuée : la cohérence est éventuelle, portée par l'outbox et l'idempotence (voir [résilience](resilience.md)).

| Propriété | Garantie dans le projet |
| --- | --- |
| Atomicité | Le Unit of Work écrit l'état métier, la ligne d'outbox et la ligne `processed_events` dans un seul commit : tout ou rien |
| Cohérence | Contraintes en base (clé unique d'idempotence, `CHECK` sur les statuts, clés étrangères) en plus des invariants du domaine |
| Isolation | `READ COMMITTED` par défaut ; transitions d'état protégées par une colonne `version` (verrou optimiste) ; `SELECT … FOR UPDATE SKIP LOCKED` pour le relais d'outbox |
| Durabilité | WAL Postgres, sauvegardes CloudNativePG ; l'ack RabbitMQ n'est envoyé qu'après le commit |

## Exemple : un handler et son Unit of Work

```python
class ReceiveTicket:
    def __init__(
        self,
        unit_of_work: TicketingUnitOfWork,
        redactor: PersonalDataRedactor,
        id_generator: IdGenerator,
        clock: Clock,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._redactor = redactor
        self._id_generator = id_generator
        self._clock = clock

    async def __call__(self, submission: Submission) -> TicketId:
        async with self._unit_of_work as unit_of_work:
            already_received_ticket_id = await unit_of_work.tickets.find_id_by_idempotency_key(
                submission.tenant_id, submission.idempotency_key
            )
            if already_received_ticket_id is not None:
                return already_received_ticket_id

            ticket = Ticket.receive(
                ticket_id=self._id_generator.new_ticket_id(),
                submission=submission,
                redacted_message=await self._redactor.redact(submission.original_message),
                received_at=self._clock.now(),
            )
            await unit_of_work.tickets.add(ticket)
            await unit_of_work.commit()
            return ticket.id
```

Le cas d'usage reçoit `Submission`, un value object du domaine : `Ticket.receive` ne voit jamais un objet de la couche `application`, que le contrat de couches lui interdit d'importer. Le cas d'usage ne connaît ni SQLAlchemy ni RabbitMQ. Au commit, le Unit of Work collecte les événements enregistrés par les agrégats modifiés et les écrit dans l'outbox, dans la même transaction. En test unitaire, il reçoit un `InMemoryTicketingUnitOfWork` ; en production, `bootstrap.py` lui donne `SqlAlchemyTicketingUnitOfWork`.

Pour un doublon, le cas d'usage ne cherche que l'identifiant du ticket déjà reçu : il n'a pas besoin de recharger l'agrégat. `RecordQualification` devra au contraire recharger un `Ticket` complet depuis la base. La reconstitution de l'agrégat sans repasser par `Ticket.receive`, qui enregistrerait un second `TicketReceived`, se décide avec la persistance.

*Dernière revue : 2026-12-06*
