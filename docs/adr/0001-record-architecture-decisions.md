# 0001. Documenter les décisions d'architecture avec des ADR

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Les choix structurants de `triage` ont été pris dans un document de conception, avant le code. Une fois le code écrit, la raison d'un choix se perd : on voit le résultat, plus l'alternative écartée. Il faut un endroit stable pour la décision et son pourquoi.

## Critères de décision

- La décision vit à côté du code, dans le même dépôt et le même historique.
- Une décision se retrouve par son numéro et son titre.
- Le format coûte moins d'une heure par décision.

## Options considérées

### Rien de plus que le document de conception

- Pour : aucun effort supplémentaire.
- Contre : le document vit hors du dépôt ; les décisions se mélangent avec la description et ne portent ni date ni statut.

### ADR au format MADR dans `docs/adr/`

- Pour : une décision par fichier, datée, avec ses options écartées ; relue avec le code.
- Contre : discipline à tenir à chaque décision.

## Décision

Chaque décision structurante a son ADR dans `docs/adr/`, au format MADR en français ([modèle](template.md)).

Règles :

- Fichier `NNNN-titre-en-kebab-case.md`, numéro sur quatre chiffres, sans trou.
- Statuts : Proposé, Accepté, Rejeté, Déprécié, Remplacé.
- Un ADR accepté ne se modifie plus. Un changement de décision crée un nouvel ADR qui remplace l'ancien ; seul le statut de l'ancien change.
- Un ADR s'écrit si au moins trois de ces cinq questions ont « oui » pour réponse : la décision coûte cher à changer, elle touche tout le projet, elle comptera encore dans deux ans, des alternatives ont été évaluées, elle risque d'être mal comprise.

## Conséquences

### Positives

- Un commentaire dans le code peut renvoyer à une décision : `# Voir ADR-0005`.
- Les décisions remplacées restent lisibles, avec leur contexte d'origine.

### Négatives

- Les premiers ADR (0002 à 0010) sont écrits après la décision, le même jour. Le document de conception ne donnait pas toutes les alternatives : celles qui manquaient ont été proposées par l'assistant le 2026-12-06, puis validées par le porteur du projet.

## Liens

- [Index des ADR](index.md)
