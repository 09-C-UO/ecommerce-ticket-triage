# Patterns de conception

Une vingtaine de patterns ont leur place ici, chacun parce qu'un problème précis du projet l'appelle. Un pattern n'entre dans le code que lorsque son problème y est présent ; son nom n'apparaît dans une classe que s'il aide la lecture.

Le mot « Policy » est réservé aux règles d'un tenant : voir le [glossaire](../glossary.md).

## Couche de décision : Strategy, Chain of Responsibility, Decorator

| Pattern | Où | Problème résolu |
| --- | --- | --- |
| Strategy | Port `DecisionProvider` ; implémentations `LocalModelProvider`, `OllamaProvider`, `OpenAiDecisionsProvider`, `GenerativeProvider` | Des fournisseurs interchangeables derrière une même interface |
| Chain of Responsibility | `DecisionCascade` | Chaque niveau répond ou passe la question au suivant quand sa confiance est sous le seuil |
| Decorator | `Metered`, `SemanticallyCached`, `ProtectedByCircuitBreaker`, `RateLimited` | Les préoccupations transverses s'ajoutent par composition, sans toucher aux fournisseurs ni ajouter de paramètres |
| Adapter / Anti-Corruption Layer | Chaque fournisseur ; client ERP dans `reply` | Les modèles externes sont traduits à la frontière et ne fuient jamais dans le domaine |
| Composition root | `bootstrap.py` de chaque déployable | Toute la configuration des chaînes se lit à un seul endroit |

La composition remplace les options de configuration. L'étape `safety` n'a pas de cache : ce n'est pas un booléen `cache_enabled=False`, le décorateur est simplement absent.

```python
classification_cascade = DecisionCascade(
    providers_from_cheapest_to_most_expensive=[
        Metered(SemanticallyCached(LocalModelProvider(local_model_path))),
        Metered(ProtectedByCircuitBreaker(OllamaProvider(ollama_url))),
        Metered(ProtectedByCircuitBreaker(OpenAiDecisionsProvider(openai_api_key))),
    ],
    confidence_thresholds=classification_confidence_thresholds,
)

safety_cascade = DecisionCascade(
    providers_from_cheapest_to_most_expensive=[
        Metered(ProtectedByCircuitBreaker(OllamaProvider(ollama_url))),
        Metered(ProtectedByCircuitBreaker(OpenAiDecisionsProvider(openai_api_key))),
    ],
    confidence_thresholds=safety_confidence_thresholds,
)
```

## Domaine

| Pattern | Où | Problème résolu |
| --- | --- | --- |
| Aggregate + factory nommée | `Ticket.receive()`, `Qualification.start()`, `Reply.draft()` | Un objet ne peut exister que dans un état valide dès sa création |
| Value Object auto-validé | `Probability`, `ConfidenceThreshold`, `UsdAmount`, `TenantId` | Une probabilité de 1.2 est refusée à la construction, une fois pour toutes |
| Machine à états explicite | `TicketStatus`, `ReplyStatus`, `IncidentStatus` | Les transitions autorisées se lisent dans une seule table |
| Domain Event | `TicketResponded`, `ReplyApproved`, `QualificationDecided` | Les agrégats enregistrent ce qui s'est passé ; le Unit of Work le publie via l'outbox |
| Domain Service | `PolicyEvaluator` | Une logique métier qui n'appartient à aucun agrégat |
| Règles en données | `Policy` (YAML) évaluée par simpleeval, première règle qui correspond | Les règles changent sans redéploiement, avec versionnement et audit |
| Réactions métier | `WhenQualificationIsDecidedDraftReply`, `WhenDeadlineIsMissedEscalateTicket` | Chaque « quand X, alors Y » est une classe nommée, trouvable par son nom |

La machine à états du ticket tient dans une seule table :

```python
ALLOWED_NEXT_STATUSES: Final[dict[TicketStatus, frozenset[TicketStatus]]] = {
    TicketStatus.RECEIVED: frozenset({TicketStatus.QUALIFIED, TicketStatus.ESCALATED}),
    TicketStatus.QUALIFIED: frozenset({TicketStatus.REPLY_APPROVED, TicketStatus.AWAITING_REVIEW, TicketStatus.ESCALATED}),
    TicketStatus.AWAITING_REVIEW: frozenset({TicketStatus.REPLY_APPROVED, TicketStatus.DRAFT_REJECTED, TicketStatus.ESCALATED}),
    TicketStatus.DRAFT_REJECTED: frozenset({TicketStatus.AWAITING_REVIEW, TicketStatus.ESCALATED}),
    TicketStatus.ESCALATED: frozenset({TicketStatus.REPLY_APPROVED}),
    TicketStatus.REPLY_APPROVED: frozenset({TicketStatus.RESPONDED}),
    TicketStatus.RESPONDED: frozenset(),
}
```

## Application

| Pattern | Où | Problème résolu |
| --- | --- | --- |
| Command + cas d'usage | `ReceiveTicket`, `QualifyTicket`, `ApproveDraft` : un fichier, une classe | Chaque intention du système a un nom et un seul point d'entrée |
| Unit of Work + Repository | Chaque contexte | Atomicité de l'état, de l'outbox et de l'idempotence ; collecte des événements |
| Ports & Adapters | `application/ports.py` et `infrastructure/` | Tests unitaires sans I/O, fournisseurs remplaçables |
| CQRS léger | Requêtes de lecture dédiées dans `backoffice-api` | Les tableaux de bord lisent des vues SQL sans tordre les agrégats ; pas d'event sourcing |
| Process Manager | Watchdog de `ticketing` : une échéance par état | Un ticket bloqué finit toujours devant un humain |

## Validation : trois endroits, aucune classe Validator

| Où | Ce qui est validé | Comment |
| --- | --- | --- |
| Frontière (`entrypoints`, `contracts`) | Forme des données externes : types, tailles, formats | Schémas Pydantic, rejet immédiat |
| Value Objects | Invariants locaux d'une valeur | Contrôle dans le constructeur |
| Agrégats | Règles métier qui dépendent de l'état | Méthodes `_ensure_…` qui lèvent une exception de domaine nommée |

Une politique YAML est validée à son activation, pas à son évaluation : schéma vérifié et expressions compilées une fois. Une règle invalide ne peut donc jamais devenir active.

## Intégration et résilience

| Pattern | Où | Problème résolu |
| --- | --- | --- |
| Transactional Outbox | Table `outbox` + `outbox-relay` | Aucun événement perdu entre la base et le broker |
| Idempotent Receiver | Table `processed_events` | Un message reçu deux fois n'est traité qu'une fois |
| Envelope + Correlation Identifier | Enveloppe commune | Tracer un ticket de bout en bout |
| Message Translator | `infrastructure/messaging/` de chaque contexte | Les événements de domaine évoluent sans casser les contrats publiés |
| Claim Check, réduit au texte original | Le sujet et le corps originaux restent dans `ticketing` ; les événements portent le texte masqué | Les données personnelles ne circulent pas dans le broker |
| Competing Consumers | Réplicas des workers sous KEDA | Absorber la charge en ajoutant des pods |
| Dead Letter Channel + retry par paliers | Files `.retry.*` et `.dlq` | Séparer l'erreur passagère de l'erreur définitive |
| Circuit Breaker, Bulkhead, Timeout, Token Bucket | Gateway et client ERP | Une dépendance lente ou en panne ne fait pas tomber le reste |
| Cycle de message par composition | Consumer de base dans `platform/messaging` qui reçoit un cas d'usage | Un seul endroit décide ack, retry ou DLQ ; les contextes n'écrivent que leur logique |

## Tests

| Pattern | Exemple | Problème résolu |
| --- | --- | --- |
| Test Data Builder | `a_ticket().from_vip_customer().with_body("Colis jamais reçu").build()` | Les tests se lisent comme des phrases |
| Fakes en mémoire | `InMemoryTicketRepository`, `FixedClock` | Tests unitaires rapides et déterministes |
| Tests de contrat | Une suite commune contre chaque fournisseur et chaque repository | Les implémentations sont réellement interchangeables |

## Écartés volontairement

| Pattern | Pourquoi pas ici |
| --- | --- |
| Event Sourcing | Coût de complexité très élevé ; l'audit est déjà couvert par le journal des décisions et les événements |
| Command Bus, Mediator | Un appel direct au cas d'usage suffit ; un bus cache le flux au lecteur |
| Repository générique `Repository[T]` | Chaque repository expose des méthodes métier, pas un CRUD universel |
| State pattern du GoF (une classe par état) | Pour sept états, une table de transitions se lit mieux que cinq classes |
| Specification en code | Les conditions vivent dans les politiques YAML ; à introduire seulement si des conditions se combinent dans le code |
| Classes Validator | Elles sortent les règles des objets censés les garantir |
| Null Object | La composition le rend inutile : un décorateur absent ne coûte rien |
| Service Locator, Singleton | Dépendances cachées ; tout passe par `bootstrap.py` |
| Registre de plugins dynamique | Les fournisseurs sont connus à l'avance ; une liste explicite dans `bootstrap.py` suffit |
| Abstract Factory, Visitor, Observer maison | Aucun problème du projet ne les appelle |

*Dernière revue : 2026-12-06*
