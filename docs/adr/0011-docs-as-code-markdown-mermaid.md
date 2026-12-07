# 0011. Écrire la documentation en Markdown et Mermaid, dans le dépôt, sans site pour l'instant

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

L'architecture vivait dans un document hors du dépôt. Deux sources de vérité finissent toujours par diverger. Il faut choisir le format, l'outil de diagrammes et la manière de publier la documentation.

## Critères de décision

- Une seule source de vérité, versionnée avec le code.
- Lisible sur GitHub sans outil installé.
- Publiable plus tard en site statique sans réécriture.
- Diagrammes en texte, relus comme du code.

## Options considérées

### Format

- Markdown (GFM) : rendu GitHub natif ; accepté par tous les générateurs de site.
- AsciiDoc : inclusions et conditions natives, utile pour des manuels longs ; inutile ici.

### Diagrammes

- Mermaid en flowchart avec la notation C4 : rendu par GitHub, syntaxe stable, un seul outil pour l'architecture, les séquences et les états.
- Mermaid `C4Context` / `C4Container` : sémantique C4 fidèle, mais expérimental ; une erreur peut effacer une relation sans message.
- Structurizr DSL : un vrai modèle, mais Docker requis, pas de rendu GitHub ; Lite et le CLI sont en fin de vie.
- D2, PlantUML : pas de rendu GitHub.

### Site

- Maintenant, avec Zensical ou Material for MkDocs : Material arrive en fin de vie le 5 mai 2027 ; Zensical est encore en version 0.1.x et son rendu Mermaid n'est pas vérifié.
- Plus tard : le dépôt suffit à un projet solo ; FastAPI fournit déjà la référence de l'API HTTP.

## Décision

- La documentation est en Markdown (GFM), dans `docs/`, en français. Le document de conception d'origine est archivé.
- Les diagrammes sont en Mermaid, en flowchart avec la notation C4.
- Pas de site pour l'instant. La documentation respecte dès maintenant les règles qui la rendent publiable sans modification (voir [Guide d'écriture](../writing-guide.md)).
- Le choix d'un générateur se refait à la fin de J2, quand `contracts/` est stable, ou plus tôt si trouver une page par les dossiers prend plus d'une minute. Candidat : Zensical, après vérification du rendu Mermaid.

## Conséquences

### Positives

- Une seule source de vérité, relue avec le code.
- Le passage à un site demande seulement un fichier de configuration et une navigation.

### Négatives

- Sans `mmdc` en CI, une erreur Mermaid peut faire disparaître une flèche sans message : on compte les flèches au rendu.
- Pas de recherche plein texte tant qu'il n'y a pas de site.

## Liens

- [Accueil de la documentation](../index.md)
