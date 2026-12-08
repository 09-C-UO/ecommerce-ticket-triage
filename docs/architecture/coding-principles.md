# Principes d'écriture du code

Le code doit se lire comme un livre : les noms racontent l'intention, les commentaires n'expliquent que le pourquoi, et chaque ligne absente est une ligne qui ne peut ni casser ni être attaquée. Ces règles priment sur la concision.

## Le langage du domaine, mot pour mot

- Les noms de classes, méthodes et variables reprennent le [langage commun](../glossary.md) : `Ticket.receive()`, `policy.apply(answers)`, `reply.approve_by(agent)`.
- Interdits : `process`, `handle`, `data`, `info`, `manager`, `helper`, `utils`, `misc`. Un nom vague cache une décision qui n'a pas été prise.
- Une classe porte le nom de ce qu'elle fait, pas de son rôle dans l'architecture : `ReceiveTicket`, pas `ReceiveTicketUseCase`, `TicketService` ou `TicketHandler`. Le dossier dit déjà le rôle : `application/use_cases/`.
- Aucune abréviation : `seconds_before_next_retry`, pas `delay` ; `already_received_ticket`, pas `t`.
- Les booléens se lisent comme une question : `is_vip`, `has_exceeded_budget`, `can_be_sent_automatically`.
- Les builders de test n'acceptent que des arguments nommés (`*` en tête de signature) : `a_predicate_answer(name="vip", probability=0.9)` se lit sans ouvrir le builder.

## Des fonctions qui se lisent de haut en bas

- Une fonction publique raconte l'histoire en appelant des étapes nommées ; chaque étape vit juste en dessous.
- Un seul niveau d'abstraction par fonction : pas de requête SQL au milieu d'une règle métier.
- Les invariants s'écrivent comme des phrases : `self._ensure_ticket_is_qualified()` plutôt qu'un `if` anonyme.

## Les types comme documentation

- Value objects plutôt que types primitifs : `TenantId`, `Probability`, `UsdAmount` au lieu de `str` et `float`.
- `Enum` pour les états et les actions, jamais de chaînes magiques.
- mypy en mode strict : un type manquant est une erreur de build.

## Commentaires : le pourquoi, jamais le quoi

- Un commentaire n'existe que pour une raison invisible dans le code : une contrainte externe, un compromis, un lien vers un ADR.
- Docstrings uniquement sur les ports et les contrats publiés, là où un autre contexte dépend du texte.

## Le meilleur code est celui qui n'existe pas

- Aucun paramètre « au cas où » : chaque paramètre correspond à un besoin actuel et nommé.
- Pas de booléen qui change le comportement d'une fonction (`force=True`, `dry_run=False`) : deux comportements, deux fonctions.
- Pas de `**kwargs` transmis à l'aveugle, pas de valeurs par défaut qui cachent une décision.
- Pas d'abstraction avant le deuxième usage réel. Seule exception : les ports, qui existent pour les tests et pour l'inversion de dépendance.
- Pas de code mort, pas de fonctionnalité commentée : Git s'en souvient.

## Moins de code, moins de surface d'attaque

- Chaque dépendance, route HTTP, option de configuration et permission doit justifier son existence ; sinon elle est supprimée.
- Refus par défaut : une route sans authentification explicite est une erreur.
- Aucune option de configuration ne permet de désactiver un contrôle de sécurité.
- La validation se fait une seule fois, à la frontière (schémas Pydantic dans `entrypoints`) ; le domaine fait ensuite confiance à ses types.
- Échouer tôt et explicitement : jamais de `None` silencieux (voir la section suivante).

## Issues attendues, invariants et pannes

Une issue d'un appel se traite selon sa nature : valeur de retour, exception de domaine ou exception technique. Le projet ne suit pas le pattern Result à la Rust : sans opérateur `?`, chaque appel devrait déballer son résultat, et les frameworks lèvent de toute façon des exceptions.

| Nature | Exemple | Traitement |
| --- | --- | --- |
| Issue métier attendue, que l'appelant doit traiter | Soumission en double, qualification arrivée trop tard | Union de résultats nommés en type de retour |
| Invariant violé : commande qui n'aurait pas dû arriver | Répondre deux fois au même ticket | Exception de domaine nommée, définie dans `domain/errors.py` |
| Panne technique | Postgres injoignable, timeout, erreur 503 | Exception du framework, laissée remonter |

- Une issue attendue a un nom métier et une dataclass par cas : `type ReceptionOutcome = NewTicketReceived | DuplicateSubmission`.
- L'appelant traite chaque cas avec un `match` qui se termine par `assert_never`. mypy signale alors chaque `match` qui oublie un cas ajouté plus tard.
- Une issue attendue sans appelant pour la lire reste une valeur simple. L'union de résultats arrive avec son premier lecteur, comme toute abstraction.
- `domain` et `application` ne contiennent aucun `try`/`except`. Le Unit of Work annule la transaction dans `__aexit__`, et l'exception poursuit sa route.
- Les exceptions sont traduites une seule fois, dans `entrypoints` : en code HTTP pour une API, en ack, retry ou DLQ pour un consommateur (voir [résilience](resilience.md)).

```python
match outcome:
    case NewTicketReceived(ticket_id=ticket_id):
        return CreatedTicket(ticket_id)
    case DuplicateSubmission(ticket_id=ticket_id):
        return AlreadyReceivedTicket(ticket_id)
    case _ as unreachable:
        assert_never(unreachable)
```

## Exemple

Avant : il faut lire tout le corps pour deviner ce qui se passe, et le paramètre `force` cache une décision.

```python
async def process(t, r, force=False, **kw):
    # check ticket ok
    if t.s == "R" and not force:
        return None
    t.r = r
    t.s = "R"
```

Après : le code dit ce qu'il fait, et la règle métier se lit comme une phrase.

```python
class Ticket:
    def record_response(self, response: SentResponse) -> None:
        self._ensure_ticket_has_not_been_answered_yet()
        self._final_response = response
        self._status = TicketStatus.RESPONDED
        self._record_event(TicketResponded(ticket_id=self.id, sent_at=response.sent_at))

    def _ensure_ticket_has_not_been_answered_yet(self) -> None:
        if self._status is TicketStatus.RESPONDED:
            raise TicketHasAlreadyBeenAnswered(self.id)
```

## Contrôles automatiques

| Outil | Règle |
| --- | --- |
| ruff | Complexité cyclomatique maximale de 8 (C901), 4 arguments maximum par fonction hors `self` (PLR0913), règles de sécurité Bandit (S), pas de `print` (T20), pas de booléen qui change le comportement (FBT), pas de paramètre inutilisé (ARG), pas de code commenté (ERA), nommage PEP 8 (N), pas d'appel bloquant dans du code async (ASYNC), imports absolus uniquement (TID252) |
| mypy | Mode strict sur `src` et `tests` |
| import-linter | Couches, indépendance des contextes, domaine et application sans framework, `platform` sans contexte (voir [arborescence et couches](code-structure.md)) |
| Revue de code | Chaque nom lu à voix haute doit avoir un sens pour quelqu'un du support |

`make check` lance tous les contrôles automatiques ; la configuration vit dans `pyproject.toml`.

*Dernière revue : 2026-12-06*
