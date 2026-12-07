# 0013. Confier l'envoi des réponses au client à `ticketing`

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Pour envoyer une réponse, il faut l'adresse du client et les valeurs originales masquées dans le texte. Ces données vivent dans `ticketing` et ne circulent pas dans le broker ([ADR 0012](0012-redact-personal-data-at-reception.md)). La conception initiale faisait envoyer la réponse par `responder`, du contexte `reply`, qui n'a accès à aucune des deux. Quel contexte livre la réponse au client ?

## Critères de décision

- Aucune donnée personnelle dans les événements.
- Un seul contexte envoie des réponses, qu'elles viennent du modèle ou d'un agent.
- `ticketing` reste la seule source de vérité du cycle de vie d'un ticket.

## Options considérées

### `ticketing` livre, `reply` rédige seulement

- Pour : `ticketing` possède déjà le client, le canal et les valeurs originales ; la réponse d'un agent sur un ticket escaladé ne quitte jamais `ticketing` ; moins d'événements publiés.
- Contre : la context map et le découpage des conteneurs changent ; `reply` ne sait pas si sa réponse est partie.

### `responder` livre

- Pour : aucun changement de la conception initiale.
- Contre : l'adresse du client et les valeurs originales doivent voyager dans un événement ; deux contextes envoient des réponses (le modèle via `reply`, l'agent via `ticketing`).

## Décision

`ticketing` livre toutes les réponses : réponse automatique, brouillon validé et réponse écrite par un agent. `reply` rédige les brouillons et publie `reply.drafted`. L'envoi tourne dans le nouveau déployable `ticketing-worker` ([ADR 0017](0017-ticketing-worker.md)). Une réponse approuvée dans `backoffice-api` lui parvient par l'outbox de `ticketing`, sur la clé de routage privée `ticketing.internal.reply_approved`.

## Conséquences

### Positives

- La réinjection des valeurs originales et l'envoi SMTP se font au même endroit, avec la clé d'idempotence de l'envoi.
- `reply.sent`, la réponse d'un agent et la validation d'un brouillon deviennent des événements internes à `ticketing` : trois contrats publiés de moins.

### Négatives

- `reply` ne connaît pas le sort de ses brouillons, sauf un refus (`review.rejected`). Si un remboursement validé doit être exécuté par `reply` (J6), la validation redeviendra un événement publié.
- L'agrégat `Reply` perd ses états « approuvée » et « envoyée ».

## Liens

- [Event Storming](../architecture/event-storming.md)
- [Modèle du domaine](../architecture/domain-model.md)
- Remplace : —
- Remplacé par : —
