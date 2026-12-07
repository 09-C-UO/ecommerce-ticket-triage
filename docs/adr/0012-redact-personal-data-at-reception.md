# 0012. Masquer les données personnelles à la réception, dans `ticketing`

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

`qualification-worker`, `responder` et `incident-detector` ont besoin du texte du ticket. Aucun contexte ne lit les tables d'un autre, et le corps original ne doit pas circuler dans RabbitMQ, les DLQ ni les logs. La documentation se contredisait : `security.md` confiait le masquage à `qualification-worker`, alors que `body_redacted` est une colonne de `ticketing.tickets`. Qui masque le texte, et comment les autres contextes le reçoivent-ils ?

## Critères de décision

- Le corps original ne quitte jamais le contexte qui l'a reçu.
- Aucun appel synchrone entre contextes, hors `decision-gateway` et l'ERP.
- Un consommateur reçoit dans un seul événement tout ce qu'il lui faut, sans jointure entre deux flux.
- Le moins de pièces possible en J1.

## Options considérées

### Masquer dans `ticketing`, texte masqué porté par les événements

- Pour : le corps original reste dans `ticketing.tickets` ; aucun couplage synchrone ; le même texte masqué alimente tous les niveaux de la cascade, ce qui simplifie le cache sémantique.
- Contre : les niveaux locaux 0 et 1 ne voient plus le texte original ; le masquage alourdit l'image de `ingest-api` (Presidio et son modèle de langue).

### API interne de `ticketing`, lue par les workers (claim-check pur)

- Pour : les niveaux locaux peuvent recevoir le texte original.
- Contre : couplage synchrone ; une panne de `ticketing` bloque la qualification ; le corps original circule en HTTP vers un autre contexte.

### Corps original dans `ticket.received`

- Pour : le plus simple à coder.
- Contre : données personnelles dans le broker, les DLQ, les logs et les traces.

## Décision

`ingest-api` masque le sujet et le corps à la réception, derrière un port de masquage, et stocke l'original avec la version masquée. `ticket.received` porte `subject_redacted` et `body_redacted`. `qualification.decided` les recopie pour `reply` et `incident`, qui n'ont ainsi rien à joindre.

En J1, le port est implémenté par des expressions régulières (emails, téléphones, IBAN). Presidio le remplace en J6.

## Conséquences

### Positives

- Le corps original ne sort jamais de `ticketing`. Le claim-check ne protège plus que cet original : seul le texte masqué circule.
- `ticketing`, qui garde les valeurs originales, est aussi celui qui les réinjecte dans la réponse avant l'envoi ([ADR 0013](0013-ticketing-delivers-replies.md)).

### Négatives

- Les niveaux 0 et 1 perdent le texte original : une légère perte de précision possible, à mesurer sur le dataset doré.
- L'[ADR 0008](0008-qualification-worker.md) citait le masquage parmi les raisons de réunir classification et décision. Cette raison tombe ; la décision de l'ADR 0008 reste valable pour les autres.
- Le masquage tourne dans le chemin HTTP de `ingest-api` : calcul CPU à sortir de la boucle async (`asyncio.to_thread`).
- `qualification.decided` est plus gros, puisqu'il recopie le texte masqué.

## Liens

- [Event Storming](../architecture/event-storming.md)
- [Sécurité](../architecture/security.md)
- [Catalogue des événements](../event-catalog.md)
- Remplace : —
- Remplacé par : —
