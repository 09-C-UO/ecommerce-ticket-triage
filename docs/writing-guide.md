# Guide d'écriture de la documentation

La documentation suit les mêmes règles que le code : utile, claire, sans remplissage, et relue avant d'être fusionnée. Ce guide dit où écrire, comment écrire, et comment rester publiable en site statique sans réécriture.

## Choisir le bon document

Une page a un seul type. Une page qui mélange deux types se coupe en deux pages liées.

| Le lecteur veut… | Type | Où |
| --- | --- | --- |
| Comprendre comment et pourquoi | Explication | `docs/architecture/` |
| Connaître la raison d'un choix | ADR | `docs/adr/` |
| Trouver un fait exact | Référence | `docs/glossary.md`, `docs/event-catalog.md` |
| Résoudre un problème précis | Guide pratique, runbook | `docs/runbooks/` (à partir de J2) |
| Démarrer sur le projet | README | `README.md` à la racine |

Avant de créer une page, répondre à quatre questions : qui la lit, quand, combien de fois par mois, et que se passe-t-il sans elle. Sans réponse claire, la page n'est pas créée.

## Écrire clair

- La première phrase d'une page et de chaque section donne l'essentiel.
- Un titre dit ce que la section apporte.
- Une idée par phrase, voix active, acteur nommé. Une phrase de plus de 25 mots se coupe.
- Paragraphe de trois à cinq phrases au plus.
- Un terme a un seul mot dans tout le projet : celui du [glossaire](glossary.md). Un sigle se développe à sa première apparition.
- Liste numérotée pour des étapes, puces pour des éléments parallèles, tableau pour comparer selon les mêmes critères.
- Une étape de procédure contient une action à l'impératif, le résultat attendu observable, et quoi faire en cas d'échec.
- Français pour le texte ; anglais pour les noms de code, de fichiers et d'événements, toujours en `code`.

## Diagrammes

- Mermaid uniquement, dans un bloc de code `mermaid`. Les diagrammes d'architecture sont des `flowchart` avec la notation C4.
- Chaque élément porte son nom, son type entre crochets et, pour un conteneur, sa technologie.
- Chaque flèche va dans un seul sens et porte un verbe ; entre conteneurs, ajouter le protocole.
- Chaque diagramme a un titre dans le texte au-dessus, une phrase de lecture en dessous qui donne le nombre de relations, et une légende.
- Libellés entre guillemets : `id["libellé"]`, `-->|"verbe"|`.
- `make lint` vérifie le Markdown (markdownlint) et les liens relatifs, ancres comprises (lychee). Il ne vérifie ni les liens externes ni les diagrammes.
- Une erreur de syntaxe Mermaid peut faire disparaître une flèche sans message : à chaque modification, compter les flèches du rendu GitHub et comparer avec la phrase de lecture.
- Un diagramme faux nuit plus qu'un diagramme absent : pas de C4 niveau 3 ou 4 tant que le code n'existe pas.

## Rester publiable en site statique

Ces règles permettent de brancher plus tard un générateur (Zensical ou équivalent) sans toucher aux pages.

- Toute la documentation vit dans `docs/`, sauf `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md` et `LICENSE` à la racine. `REPRISE.md` et `MEMORY.md`, notes de travail du peer programming, restent aussi à la racine, hors du futur site.
- Chaque dossier a un `index.md` qui sert de page d'accueil de section.
- Un seul titre `#` par page, en première ligne ; aucun saut de niveau de titre.
- Liens relatifs entre fichiers `.md` de `docs/`, avec l'extension : `[ADR-0003](../adr/0003-rabbitmq-broker.md)`. Jamais de lien de `docs/` vers un fichier hors de `docs/`.
- Un lien vers une section vise un titre sans accent ni guillemet : GitHub et les générateurs de site ne construisent pas les mêmes ancres à partir des caractères accentués.
- Pas de HTML brut dans le texte, pas de frontmatter. Un nom comme `When<Event><Action>` va toujours entre backticks, sinon il est lu comme une balise HTML.
- Chaque bloc de code déclare son langage.
- Noms de fichiers en anglais, en kebab-case, sans numéro sauf pour les ADR.
- Les images vont à côté de la page qui les utilise, avec un texte alternatif qui dit ce qu'elles montrent.

## Fraîcheur

- Les pages vivantes se terminent par `*Dernière revue : AAAA-MM-JJ*`. La date change quand quelqu'un relit la page en entier, pas à chaque retouche.
- Toutes les pages vivantes sont relues à chaque fin de jalon.
- Les ADR et le CHANGELOG ne portent pas cette ligne : un ADR accepté ne change plus, et le CHANGELOG est daté par version.

*Dernière revue : 2026-12-06*
