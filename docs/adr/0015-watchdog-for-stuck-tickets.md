# 0015. Détecter les tickets bloqués avec un watchdog unique dans `ticketing`

- Statut : Remplacé par ADR-0021
- Date : 2026-12-06

## Contexte et problème

En chorégraphie, un ticket dont l'événement part en DLQ, ou dont le worker est en panne, reste bloqué sans que personne ne le voie. La documentation prévoyait deux mécanismes : une deadline dans l'enveloppe, qui ferait « escalader » le ticket par le worker, et un watchdog dans `ticketing`. Or un worker ne peut pas escalader : seul `ticketing` possède l'état du ticket.

## Critères de décision

- Tout ticket finit devant un humain, même si un événement est perdu en DLQ.
- Un seul contexte décide de l'état du ticket.
- Un seul mécanisme à tester.

## Options considérées

### Watchdog seul, dans `ticketing`

- Pour : couvre toutes les pannes, y compris un message qui n'arrive jamais ; l'état reste dans le contexte qui le possède.
- Contre : un worker peut encore dépenser des appels LLM pour un ticket déjà escaladé.

### Watchdog et deadline dans l'enveloppe

- Pour : un worker saute le travail coûteux d'un ticket en retard.
- Contre : un champ et une règle de plus dans chaque consommateur, pour une optimisation que rien ne mesure encore.

## Décision

`ticketing-worker` fait tourner le watchdog : chaque état non final du ticket a une échéance, et la policy `WhenDeadlineIsMissedEscalateTicket` escalade un ticket dont l'échéance est dépassée. L'enveloppe ne porte pas de deadline. Un événement arrivé après l'escalade, comme un `qualification.decided` tardif, est ignoré par la machine à états de `Ticket`.

L'état `REPLY_APPROVED` n'a pas d'échéance : la réponse est déjà décidée. Son envoi passe par l'outbox et le broker (clé privée `ticketing.internal.reply_approved`), et un échec finit en DLQ avec une alerte pour l'administrateur.

## Conséquences

### Positives

- Un ticket bloqué finit toujours dans la file prioritaire des agents.
- Les workers restent simples : ils ne connaissent pas les échéances.

### Négatives

- Les durées d'échéance par état sont à fixer en J2.
- Plusieurs réplicas du watchdog doivent se partager les tickets en retard sans double escalade : `SELECT … FOR UPDATE SKIP LOCKED` et transition protégée par la colonne `version`.

## Liens

- [Résilience](../architecture/resilience.md)
- [Event Storming](../architecture/event-storming.md)
- Remplace : —
- Remplacé par : [ADR 0021](0021-keep-late-qualification-on-ticket.md)
