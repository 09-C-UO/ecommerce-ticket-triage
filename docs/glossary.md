# Glossaire du langage commun

Chaque terme métier a un seul nom dans le code et un seul sens dans tout le projet. Un nom de classe, de méthode ou de variable reprend ces termes mot pour mot.

## Termes métier

| Terme métier | Nom dans le code | Sens |
| --- | --- | --- |
| Ticket | `Ticket` | Demande d'un client, de sa réception à sa réponse finale |
| Qualification | `Qualification` | Réponses aux questions sur un ticket et action décidée |
| Politique | `Policy` | Ensemble versionné de règles d'un tenant |
| Réponse automatique | `Action.AUTO_REPLY` | Réponse envoyée sans intervention humaine |
| Brouillon à valider | `Action.DRAFT_FOR_REVIEW` | Réponse proposée, envoyée après validation d'un agent |
| Escalade | `Action.ESCALATE` | Ticket confié en priorité à un agent, sans brouillon |
| Validation | `Review` | Décision d'un agent sur un brouillon |
| Réponse | `Reply` | Texte rédigé pour un ticket : brouillon, puis approuvé, puis envoyé |
| Incident | `Incident` | Regroupement de tickets similaires sur une fenêtre de temps |
| Niveau de cascade | `CascadeLevel` | Rang du fournisseur qui a répondu, de 0 à 3 |
| Budget | `Budget` | Plafond de dépense d'un tenant pour une étape et un mois |
| Tenant | `TenantId` | Site e-commerce client du service ; toutes ses données sont cloisonnées |

## Trois sens du mot « Policy »

Le mot désigne trois choses différentes dans la littérature. Le projet le réserve au sens métier.

| Sens | Nom retenu dans le code | Exemple |
| --- | --- | --- |
| Règles décisionnelles d'un tenant | `Policy` | Policy version 7 du tenant `acme`, évaluée par `PolicyEvaluator` |
| Réaction « quand cet événement arrive, faire cela » (Event Storming) | `When<Event><Action>` | `WhenTicketIsQualifiedDraftReply`, `WhenDeadlineIsMissedEscalateTicket` |
| Algorithme interchangeable (« policy pattern », synonyme de Strategy) | `Provider` ou nom du rôle | `OllamaProvider`, `OpenAiDecisionsProvider` |

## Termes d'architecture

| Terme | Sens dans ce projet |
| --- | --- |
| Bounded context | Partie du modèle qui a son propre langage et son schéma Postgres : `ticketing`, `qualification`, `reply`, `incident`, `model_gateway` |
| Événement de domaine | Fait enregistré par un agrégat, interne à son contexte (`domain/events.py`) |
| Événement d'intégration | Fait publié aux autres contextes, au format versionné de `contracts/` |
| Outbox | Table où un service écrit ses événements dans la même transaction que son état |
| DLQ | Dead letter queue : file où finit un message après le dernier retry ou sur erreur définitive |
| Dataset doré | Tickets étiquetés à la main qui servent à mesurer chaque changement de modèle, de prompt ou de règle |

Les autres termes techniques sont expliqués à leur première apparition dans la [documentation d'architecture](architecture/index.md).

*Dernière revue : 2026-12-06*
