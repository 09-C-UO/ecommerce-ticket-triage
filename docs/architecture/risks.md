# Angles morts et critiques

Le risque principal n'est pas technique : c'est le périmètre. Cinq contextes, sept déployables applicatifs, Kubernetes et du LLMOps pour une seule personne peuvent ne jamais atteindre un premier ticket traité de bout en bout.

Les points ci-dessous sont classés par moment où il faut les traiter (voir [jalons](roadmap.md)).

## Avant ou pendant J1

| Angle mort | Risque | Réponse proposée |
| --- | --- | --- |
| Contextes trouvés sur le papier | Les frontières viennent de cette réflexion, pas du métier ; elles peuvent être fausses | Fait : l'[Event Storming](event-storming.md) du 2026-12-06 a validé les cinq contextes et déplacé le masquage et l'envoi des réponses vers `ticketing` |
| Trop de déployables | Chaque déployable de plus ajoute un saut réseau, une file, une DLQ et un objet Kubernetes à maintenir | Appliqué : classification et décision réunies dans `qualification-worker`, en une transaction ([ADR 0008](../adr/0008-qualification-worker.md)). Règle générale : un nouveau déployable seulement si ses besoins de scaling ou de sécurité divergent |
| Données personnelles dans les événements | `ticket.received` porterait le corps du ticket, copié ensuite dans RabbitMQ, les DLQ, les logs et Langfuse | Fait : `ticketing` masque le texte à la réception ; seul le texte masqué circule, l'original ne quitte jamais `ticketing` ([ADR 0012](../adr/0012-redact-personal-data-at-reception.md)) |
| Décisions non traçables | Les choix d'architecture se perdent une fois le code écrit | Un ADR par décision dans `docs/adr/` ([index des ADR](../adr/index.md)) |

## Pendant J2, résilience

| Angle mort | Risque | Réponse proposée |
| --- | --- | --- |
| Ordre des messages | Avec des retries et plusieurs consommateurs, RabbitMQ ne garantit pas l'ordre : `ticketing` peut recevoir `reply.drafted` avant `qualification.decided` | Numéro de version de l'agrégat dans l'enveloppe ; transitions qui ignorent un événement périmé et mettent en attente un événement trop en avance |
| Tickets bloqués | En chorégraphie, personne ne remarque un ticket dont l'événement est parti en DLQ | Un watchdog dans `ticketing-worker` : une échéance par état, escalade humaine quand elle est dépassée ([ADR 0015](../adr/0015-watchdog-for-stuck-tickets.md)) |
| Évolution des contrats | Un champ renommé casse un autre contexte en production | Ajouts seulement dans une version ; une rupture crée un nouveau type v2 ; tests de compatibilité sur `contracts/` |
| Croissance des tables techniques | `outbox` et `processed_events` grossissent sans fin | Purge par CronJob, avec une rétention supérieure à la durée maximale de retry et de replay |
| Tests des machines à états | Les tests par exemples ratent les séquences d'événements inattendues | Tests par propriétés avec Hypothesis sur `Ticket`, `Reply` et `Incident` |

## De J3 à J5

| Angle mort | Risque | Réponse proposée |
| --- | --- | --- |
| Boucle de développement lente sur K8s | Rebuild et redéploiement à chaque modification | Tilt ou Skaffold pour synchroniser le code dans les pods |
| Migrations pendant un déploiement | Ancienne et nouvelle version tournent ensemble pendant un rolling update | Migrations en deux temps (expand puis contract) ; arrêt propre des consommateurs |
| Code bloquant dans la boucle async | scikit-learn, Presidio et le calcul d'embeddings sont synchrones : heartbeats aio-pika ratés, reconnexions en chaîne | `asyncio.to_thread` ou un pool de processus pour tout calcul CPU |
| Équité entre tenants | Un tenant qui envoie 10 000 tickets retarde tous les autres | Quota par tenant à l'ingestion ; priorités RabbitMQ pour les tickets VIP ou urgents |
| Pas d'objectifs de service | Des alertes techniques sans lien avec ce que vit l'utilisateur | SLO à fixer (délai de qualification, taux d'erreur) et alertes sur le budget d'erreur |
| Pas de test de charge | Impossible de prouver que KEDA réagit correctement | Scénarios Locust ou k6 dans `tools/load/`, requis pour valider J5 |
| Non-déterminisme des modèles | Deux évaluations du même prompt donnent des résultats différents ; un modèle retiré casse la production | Température 0, réponses brutes stockées, versions de modèles épinglées, évaluation obligatoire avant tout changement de modèle |

## De J6 à J7

| Angle mort | Risque | Réponse proposée |
| --- | --- | --- |
| Émetteur des JWT non défini | Un système d'authentification maison est une source de failles | Keycloak dans le cluster : l'identité est un sous-domaine générique, elle s'achète ou s'installe |
| Droit à l'effacement | Les données d'un client sont répandues dans cinq schémas, les logs et les traces | Rétention datée par table ; effacement orchestré par un événement `customer.erasure_requested` |
| Chaîne d'approvisionnement | Dépendance ou image compromise | Renovate, Trivy, SBOM, images signées avec cosign, Pod Security Standards en restricted, RBAC minimal |
| Jailbreaks non testés | Le jeu de tickets malveillants vieillit plus vite que les attaques | Séance de red teaming à chaque changement de modèle ; nouveaux cas ajoutés au dataset doré |

*Dernière revue : 2026-12-06*
