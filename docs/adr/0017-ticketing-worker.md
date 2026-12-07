# 0017. Ajouter le déployable `ticketing-worker`

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Après l'Event Storming, `ticketing` consomme trois événements (`qualification.decided`, `reply.drafted`, `incident.detected`), envoie les réponses par SMTP ([ADR 0013](0013-ticketing-delivers-replies.md)) et fait tourner le watchdog ([ADR 0015](0015-watchdog-for-stuck-tickets.md)). Le critère de sortie de J1 exige déjà que `ticketing` enregistre la qualification. Dans quel déployable tourne ce travail ?

## Critères de décision

- Un nouveau déployable seulement si ses besoins de scaling ou de sécurité divergent ([ADR 0008](0008-qualification-worker.md)).
- Le même patron pour tous les consommateurs de RabbitMQ.
- J1 reste petit.

## Options considérées

### Nouveau déployable `ticketing-worker`

- Pour : les API HTTP restent des API ; tous les consommateurs sont des workers, mis à l'échelle par KEDA sur leur file ; seul ce déployable sort en SMTP.
- Contre : un déployable de plus, soit neuf au total.

### Dans `backoffice-api`

- Pour : aucun déployable de plus.
- Contre : un processus HTTP qui consomme aussi des files, envoie des emails et fait tourner le watchdog ; scaling sur le CPU des requêtes, pas sur la file ; `backoffice-api` entre dans J1.

## Décision

`ticketing-worker`, du contexte `ticketing`, consomme les événements des autres contextes, envoie les réponses et fait tourner le watchdog. `ingest-api` et `backoffice-api` restent des API HTTP. J1 livre `ingest-api`, `qualification-worker` et `ticketing-worker`.

## Conséquences

### Positives

- Les besoins divergent réellement : sortie SMTP et scaling sur la file, contre HTTP et scaling sur le CPU.
- J1 prouve la chorégraphie dans les deux sens : `ticketing` publie, `qualification` répond, `ticketing` enregistre.

### Négatives

- Neuf déployables au lieu de huit ([ADR 0007](0007-modular-monorepo.md)) : un Deployment, une file et une DLQ de plus.

## Liens

- [Conteneurs (C4 niveau 2)](../architecture/containers.md)
- [Event Storming](../architecture/event-storming.md)
- Remplace : —
- Remplacé par : —
