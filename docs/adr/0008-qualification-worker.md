# 0008. Réunir classification et décision dans `qualification-worker`

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

La première conception séparait un `classifier` (pose les questions au modèle) et un `policy-engine` (applique la politique et choisit l'action), reliés par un événement. Chaque déployable de plus ajoute un saut réseau, une file, une DLQ et un objet Kubernetes à maintenir, pour une seule personne.

## Critères de décision

- Classification et action sont enregistrées ensemble ou pas du tout.
- Un nouveau déployable seulement si ses besoins de scaling ou de sécurité divergent.

## Options considérées

### Deux workers, `classifier` puis `policy-engine`

- Pour : responsabilités séparées au niveau du déploiement.
- Contre : un événement intermédiaire, une file et une DLQ de plus ; un état « classé mais pas décidé » à gérer.

### Un seul worker, `qualification-worker`

- Pour : masquage des données personnelles, questions, politique et action dans une seule transaction.
- Contre : un worker plus gros ; la séparation se fait dans le code (`PolicyEvaluator`), pas dans le déploiement.

## Décision

Classification et décision sont réunies dans `qualification-worker`, du bounded context `qualification`. Il consomme `ticket.received` et émet `ticket.qualified`, qui porte les réponses et l'action choisie.

## Conséquences

### Positives

- Pas d'état intermédiaire à surveiller.
- Le modèle propose, les règles décident : la séparation reste lisible dans le domaine.

### Négatives

- Les deux étapes se mettent à l'échelle ensemble.

## Liens

- [Conteneurs (C4 niveau 2)](../architecture/containers.md)
- [Couche de décision](../architecture/decision-layer.md)
