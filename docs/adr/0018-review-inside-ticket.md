# 0018. Faire de la validation d'un brouillon une entité de `Ticket`

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Le modèle initial avait deux agrégats dans `ticketing` : `Ticket` et `Review`. L'Event Storming a montré que valider ou refuser un brouillon modifie les deux : `Review` enregistre la décision de l'agent, `Ticket` change d'état. Or une transaction ne modifie qu'un seul agrégat. Où placer la validation ?

## Critères de décision

- Une commande, une transaction, un agrégat.
- Les invariants qui vont ensemble sont vérifiés au même endroit : une validation par brouillon, agent du même tenant, escalade au deuxième refus.
- Pas d'état intermédiaire à surveiller dans un même contexte.

## Options considérées

### `Review` entité de `Ticket`

- Pour : `ApproveDraft` et `RejectDraft` modifient un seul agrégat ; le compteur de refus et l'état du ticket changent ensemble.
- Contre : `Ticket` grossit ; deux agents qui valident le même ticket au même moment se heurtent au verrou optimiste.

### Deux agrégats, reliés par une policy interne

- Pour : agrégats plus petits.
- Contre : une policy et une deuxième transaction à l'intérieur du même contexte ; un état « validé mais ticket pas encore à jour » ; le compteur de refus est réparti entre deux agrégats.

## Décision

La validation (`Review`) est une entité de l'agrégat `Ticket`. `Ticket` porte tous les invariants de validation, et la table `reviews` reste, rattachée au ticket.

## Conséquences

### Positives

- Chaque commande de l'agent modifie un seul agrégat, dans une seule transaction.
- Le deuxième refus escalade le ticket sans policy : c'est un invariant de `Ticket`.

### Négatives

- Un conflit de version entre deux agents se traduit par une erreur à réessayer côté `backoffice-api`.

## Liens

- [Modèle du domaine](../architecture/domain-model.md)
- [Event Storming](../architecture/event-storming.md)
- Remplace : —
- Remplacé par : —
