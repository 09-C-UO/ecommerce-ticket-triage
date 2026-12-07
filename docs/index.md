# Documentation de triage

`triage` trie automatiquement les tickets de support d'un site e-commerce fictif : un modèle classe chaque ticket, des règles déterministes prennent la décision de tri, et une cascade choisit le fournisseur le moins cher capable de répondre.

Le projet est en conception : aucun code n'est encore écrit. Le premier jalon, J1, livre un socle événementiel en Docker Compose.

## Par où commencer

| Je veux… | Lire |
| --- | --- |
| Comprendre le produit en cinq minutes | [Vue d'ensemble](architecture/overview.md) |
| Voir les pièces du système | [Contexte](architecture/context.md), puis [conteneurs](architecture/containers.md) |
| Savoir pourquoi un choix a été fait | [Décisions d'architecture (ADR)](adr/index.md) |
| Connaître le sens exact d'un mot | [Glossaire](glossary.md) |
| Connaître les champs d'un événement | [Catalogue des événements](event-catalog.md) |
| Suivre un ticket de bout en bout | [Event Storming](architecture/event-storming.md) |
| Savoir ce qui vient ensuite | [Feuille de route](architecture/roadmap.md) |
| Écrire ou modifier la documentation | [Guide d'écriture](writing-guide.md) |
| Connaître l'état de la documentation | [Auto-évaluation](self-assessment.md) |

## Organisation

| Dossier | Type de document | Contenu |
| --- | --- | --- |
| `architecture/` | Explication | Comment le système est construit, et pourquoi |
| `adr/` | Explication figée | Une décision par fichier, jamais modifiée une fois acceptée |
| `glossary.md` | Référence | Le langage commun du domaine |
| `event-catalog.md` | Référence | Les événements publiés entre contextes |
| `runbooks/` (à partir de J2) | Guide pratique | Que faire quand une alerte se déclenche |

*Dernière revue : 2026-12-06*
