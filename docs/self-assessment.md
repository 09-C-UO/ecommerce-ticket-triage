# Auto-évaluation de la documentation

La documentation obtient 29 points sur 36 sur les neuf questions qui s'appliquent aujourd'hui. Six questions sur quinze portent sur l'exploitation (incidents, runbooks, onboarding) et sont sans objet tant qu'aucun service ne tourne.

La grille est celle du guide « Documenter » de Stéphane Robert : quinze questions, A = 4, B = 3, C = 2, D = 1. Les questions sans objet ne sont pas notées et le total n'est pas ramené sur 60.

## Évaluation du 2026-12-06 (avant J1)

| N° | Question | Note | Constat |
| --- | --- | --- | --- |
| 1 | Les services critiques ont-ils un Service Overview ? | Sans objet | Aucun service ne tourne |
| 2 | Des runbooks pour les incidents fréquents ? | Sans objet | Aucun incident possible avant J1 |
| 3 | Des postmortems après les incidents majeurs ? | Sans objet | Idem |
| 4 | Combien de temps pour trouver une doc ? | A (4) | `docs/index.md` oriente par besoin en moins d'une minute |
| 5 | La documentation est-elle centralisée ? | A (4) | Une seule source : `docs/` ; le document de conception est archivé |
| 6 | La recherche fonctionne-t-elle ? | C (2) | Pas de site ni de dépôt distant : navigation par dossiers et `grep` |
| 7 | Chaque document a-t-il un owner ? | B (3) | Projet solo, owner unique écrit dans `CONTRIBUTING.md`, pas dans chaque page |
| 8 | Les documents sont-ils revus régulièrement ? | B (3) | Cycle défini (fin de jalon) mais pas encore exercé |
| 9 | Âge de la doc la plus obsolète ? | A (4) | Tout date du 2026-12-06 |
| 10 | La doc sert-elle pendant les incidents ? | Sans objet | Pas d'incident |
| 11 | Les nouveaux l'utilisent-ils pour l'onboarding ? | Sans objet | Pas de nouvel arrivant ; le test du README par un relecteur naïf le remplace |
| 12 | La doc est-elle mise à jour après les incidents ? | Sans objet | Pas d'incident |
| 13 | La doc fait-elle partie de la Definition of Done ? | B (3) | Checklist dans `CONTRIBUTING.md`, sans pull request pour l'imposer |
| 14 | Y a-t-il des templates par type de document ? | B (3) | Modèle d'ADR seulement ; le modèle de runbook arrive à J2 |
| 15 | La doc est-elle versionnée ? | B (3) | Dans Git, sans revue par pull request (projet solo) ; aucun commit encore |

## Actions

| Action | Question | Quand |
| --- | --- | --- |
| Premier commit de la documentation | 15 | Maintenant |
| Modèle de runbook, puis runbook « rejouer une DLQ » | 2, 14 | J2 |
| Service overview court pour chaque déployable | 1 | J3, quand les charts Helm existent |
| Site statique avec recherche plein texte | 6 | Fin de J2, ou plus tôt si la navigation par dossiers ne suffit plus, voir [ADR-0011](adr/0011-docs-as-code-markdown-mermaid.md) |
| Refaire cette évaluation | toutes | À chaque fin de jalon |

*Dernière revue : 2026-12-06*
