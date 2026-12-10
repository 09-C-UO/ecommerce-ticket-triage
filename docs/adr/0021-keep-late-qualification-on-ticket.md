# 0021. Garder sur le ticket une qualification arrivée après son escalade

- Statut : Accepté
- Date : 2026-12-10

## Contexte et problème

L'[ADR 0015](0015-watchdog-for-stuck-tickets.md) fait ignorer par `Ticket` un `qualification.decided` arrivé après une escalade par le watchdog. L'agent qui reprend le ticket perd alors des réponses utiles : catégorie, client mécontent, soupçon d'injection. Le projet doit pouvoir devenir un vrai service avec un backoffice, où l'agent voit ce que le modèle a compris du ticket. Que fait `Ticket` d'une qualification qui arrive après son escalade ?

## Critères de décision

- Un ticket confié à un agent ne change plus de parcours sans action humaine.
- L'agent voit tout ce que le système sait du ticket.
- Aucun contexte ne lit les tables d'un autre.
- Les retards restent mesurables pour calibrer les échéances et nourrir le dataset doré.

## Options considérées

### Ignorer la qualification tardive (ADR 0015)

- Pour : aucun code ; la machine à états reste minimale.
- Contre : les réponses sont perdues pour l'agent et pour la calibration.

### Garder la qualification, sans changer le statut

- Pour : l'agent voit les réponses du modèle ; le parcours du ticket escaladé reste inchangé.
- Contre : `Ticket` porte la qualification, et la table `tickets` grossit d'une colonne JSONB.

### Garder la qualification et reprendre le parcours

Une décision `auto_reply` tardive ramènerait le ticket vers une réponse automatique.

- Pour : moins de tickets pour les agents.
- Contre : une réponse automatique peut partir pendant qu'un agent rédige la sienne.

### Laisser `backoffice-api` lire la table `qualifications`

- Pour : rien à stocker dans `ticketing`.
- Contre : un contexte lirait les tables d'un autre ([ADR 0019](0019-postgres-role-and-schema-per-context.md)).

## Décision

`Ticket` garde toujours la qualification reçue : réponses, décision de tri, règle appliquée et version de la politique. Une qualification arrivée après l'escalade est enregistrée sur le ticket à titre d'information, sans changer son statut ni sa décision de parcours. Le reste de l'ADR 0015 est inchangé : watchdog unique dans `ticketing-worker`, une échéance par état non final, pas de deadline dans l'enveloppe.

## Conséquences

### Positives

- L'agent voit dans le backoffice ce que le modèle a compris, même pour un ticket escaladé par le watchdog.
- Les qualifications tardives restent en base, pour calibrer les échéances (J2) et enrichir le dataset doré.

### Négatives

- La table `tickets` reçoit une colonne `qualification` (JSONB) ; `ticketing` dépend du format des réponses publié dans `qualification.decided` v1.
- `Ticket` doit distinguer une qualification tardive d'un doublon ([ADR 0022](0022-tell-late-qualification-from-duplicate.md)).

## Liens

- [Flux événementiel](../architecture/event-flow.md)
- [Résilience](../architecture/resilience.md)
- Remplace : [ADR 0015](0015-watchdog-for-stuck-tickets.md)
- Remplacé par : —
