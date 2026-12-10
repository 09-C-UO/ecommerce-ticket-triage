# Glossaire du langage commun

Chaque terme métier a un seul nom dans le code et un seul sens dans tout le projet. Un nom de classe, de méthode ou de variable reprend ces termes mot pour mot.

## Termes métier

| Terme métier | Nom dans le code | Sens |
| --- | --- | --- |
| Ticket | `Ticket` | Demande d'un client, de sa réception à sa réponse finale |
| Qualification | `Qualification` | Réponses aux questions sur un ticket et décision de tri |
| Politique | `Policy` | Ensemble versionné de règles d'un tenant |
| Décision de tri | `TriageDecision` | Traitement choisi pour un ticket par la politique du tenant : réponse automatique, brouillon à valider ou escalade |
| Règle par défaut | `CATCH_ALL_CONDITION` | Dernière règle d'une politique, de condition `"True"` : une règle s'applique toujours |
| Règle appliquée | `AppliedRule` | Règle de la politique qui a pris la décision de tri, avec la version de la politique |
| Réponse automatique | `TriageDecision.AUTO_REPLY` | Réponse envoyée sans intervention humaine |
| Brouillon à valider | `TriageDecision.DRAFT_FOR_REVIEW` | Réponse proposée, envoyée après validation d'un agent |
| Brouillon refusé | `TicketStatus.DRAFT_REJECTED` | Brouillon rejeté par un agent avec un motif ; un second brouillon est rédigé, un deuxième refus escalade le ticket |
| Escalade | `TriageDecision.ESCALATE` | Ticket confié en priorité à un agent, sans brouillon |
| Validation | `Review` | Décision d'un agent sur un brouillon, validé ou refusé ; entité du `Ticket` |
| Réponse | `Reply` | Brouillon rédigé par `reply` pour un ticket ; `ticketing` l'approuve puis l'envoie |
| Texte masqué | `RedactedMessage`, `subject_redacted`, `body_redacted` | Sujet et corps dont les données personnelles sont remplacées par des marqueurs ; seul texte qui circule entre contextes. Pseudonymisé au sens du RGPD, pas anonymisé : `ticketing` garde la correspondance entre marqueurs et valeurs, et le masquage peut laisser passer une donnée. Il reste une donnée personnelle, soumise à la rétention et à l'effacement |
| Correspondance du masquage | `Redaction`, `Replacement` | Texte masqué accompagné des valeurs originales que chaque marqueur remplace. `Ticket` la garde pour réinjecter les valeurs dans la réponse ; elle ne sort jamais de `ticketing`, pas même dans un événement de domaine |
| Échéance | `status_deadline_at` | Date limite pour quitter un état non final ; dépassée, elle escalade le ticket |
| Incident | `Incident` | Regroupement de tickets similaires sur une fenêtre de temps ; chaque ticket du groupe y est rattaché |
| Niveau de cascade | `CascadeLevel` | Rang du fournisseur qui a répondu, de 0 à 3 |
| Qualification tardive | `QualificationArrivedTooLate` | Qualification reçue par un ticket qui a déjà quitté `RECEIVED`, le plus souvent escaladé par le watchdog ; gardée pour l'agent sans changer le statut, et comptée |
| Questionnaire | `Questionnaire` | Questions posées au modèle sur un ticket (`PredicateQuestion`, `ChoiceQuestion`) ; deux questions ne partagent jamais un nom, puisqu'une règle lit une réponse par son seul nom |
| Coût d'une qualification | `cost` (`UsdAmount`) | Somme en dollars des appels de modèles faits pour qualifier un ticket, renvoyée par le fournisseur |
| Budget | `Budget` | Plafond de dépense d'un tenant pour une étape et un mois |
| Tenant | `TenantId` | Site e-commerce client du service ; toutes ses données sont cloisonnées |

## Trois sens du mot « Policy »

Le mot désigne trois choses différentes dans la littérature. Le projet le réserve au sens métier.

| Sens | Nom retenu dans le code | Exemple |
| --- | --- | --- |
| Règles décisionnelles d'un tenant | `Policy` | Policy version 7 du tenant `acme`, appliquée par `policy.apply(answers)` |
| Réaction « quand cet événement arrive, faire cela » (Event Storming) | `When<Event><Action>` | `WhenQualificationIsDecidedDraftReply`, `WhenDeadlineIsMissedEscalateTicket` |
| Algorithme interchangeable (« policy pattern », synonyme de Strategy) | `Provider` ou nom du rôle | `OllamaProvider`, `OpenAiDecisionsProvider` |

## Termes d'architecture

| Terme | Sens dans ce projet |
| --- | --- |
| Bounded context | Partie du modèle qui a son propre langage et son schéma Postgres : `ticketing`, `qualification`, `reply`, `incident`, `model_gateway` |
| Événement de domaine | Fait enregistré par un agrégat, interne à son contexte (`domain/events.py`) |
| Événement d'intégration | Fait publié aux autres contextes, au format versionné de `contracts/`. Nommé `<agrégat producteur>.<fait au passé>`, publié seulement s'il a un consommateur ailleurs (voir le [catalogue](event-catalog.md)) |
| Watchdog | Tâche de `ticketing-worker` qui escalade les tickets dont l'échéance est dépassée |
| Outbox | Table où un service écrit ses événements dans la même transaction que son état |
| DLQ | Dead letter queue : file où finit un message après le dernier retry ou sur erreur définitive |
| Dataset doré | Tickets étiquetés à la main qui servent à mesurer chaque changement de modèle, de prompt ou de règle |

Les autres termes techniques sont expliqués à leur première apparition dans la [documentation d'architecture](architecture/index.md).

*Dernière revue : 2026-12-06*
