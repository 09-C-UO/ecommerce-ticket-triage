# 0016. Calculer les embeddings des tickets dans `decision-gateway`

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

`incident-detector` regroupe les tickets similaires à partir de leurs embeddings. Le contrat de `decision-gateway` prévoyait une étape `incident`, sans dire comment l'embedding est obtenu. Un embedding n'est ni une question ni une réponse au sens de l'API de décision.

## Critères de décision

- Un seul composant parle aux modèles.
- Un seul modèle d'embedding et une seule version à suivre : des centroïdes calculés avec deux modèles ne se comparent pas.
- Le coût de chaque appel est mesuré.

## Options considérées

### Endpoint d'embedding dédié dans `decision-gateway`

- Pour : respecte « seule la gateway parle aux modèles » ; réutilise le modèle d'embedding du niveau 0 et du cache sémantique ; appels mesurés comme les autres.
- Contre : un endpoint de plus sur l'API publiée ; un appel HTTP par ticket.

### Modèle d'embedding dans `incident-detector`

- Pour : pas d'appel réseau.
- Contre : un deuxième endroit qui charge un modèle ; deux versions à aligner ; coût non mesuré par la gateway.

## Décision

`decision-gateway` expose un endpoint d'embedding, distinct de l'API de questions, pour l'étape `incident`. `incident-detector` l'appelle à la réception de `qualification.decided`, avec le texte masqué.

## Conséquences

### Positives

- Le modèle d'embedding est versionné à un seul endroit.
- Le routage, le budget et la comptabilité de l'étape `incident` suivent les mêmes règles que les autres étapes.

### Négatives

- `incident-detector` dépend de la disponibilité de la gateway : un embedding en échec part en retry par paliers.

## Liens

- [Passerelle LLM](../architecture/model-gateway.md)
- [Event Storming](../architecture/event-storming.md)
- Remplace : —
- Remplacé par : —
