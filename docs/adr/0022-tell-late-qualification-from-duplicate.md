# 0022. Distinguer une qualification tardive d'un doublon, et rendre le retard visible

- Statut : Accepté
- Date : 2026-12-10

## Contexte et problème

`Ticket.record_qualification` sort sans rien dire dès que le ticket a quitté `RECEIVED`. Deux situations s'y confondent : un doublon, puisque RabbitMQ livre un message au moins une fois, et un vrai retard, quand le watchdog a escaladé le ticket avant l'arrivée de la qualification. Un retard signale une échéance trop courte ou une qualification trop lente, mais personne ne le voit. Or [`coding-principles.md`](../architecture/coding-principles.md) cite justement « qualification arrivée trop tard » comme une issue métier attendue, à renvoyer par une union de résultats nommés. Comment `Ticket` signale-t-il ces deux issues ?

## Critères de décision

- Un retard est visible dans l'observabilité ; un doublon ne fait pas de bruit.
- Une situation normale ne part ni en retry ni en DLQ.
- Le code suit la règle de traitement des erreurs de `coding-principles.md`.
- Seul ce qui change l'état du ticket devient un événement.

## Options considérées

### Garder le retour silencieux

- Pour : aucun code.
- Contre : retard et doublon confondus ; le code contredit la doctrine du projet.

### Lever une exception de domaine

- Pour : impossible d'ignorer l'issue.
- Contre : une situation normale finirait en retry puis en DLQ.

### Enregistrer un événement de domaine pour le retard

- Pour : le retard laisse une trace durable.
- Contre : un événement sans changement d'état encombre l'outbox ; la trace durable existe déjà avec l'[ADR 0021](0021-keep-late-qualification-on-ticket.md).

### Renvoyer une union de résultats nommés

`type QualificationOutcome = QualificationRecorded | QualificationArrivedTooLate | DuplicateQualification`

- Pour : chaque issue a un nom ; mypy et `assert_never` signalent un cas oublié ; le worker choisit le log et la métrique.
- Contre : un type de plus et un `match` dans le cas d'usage.

## Décision

`Ticket.record_qualification` renvoie `QualificationOutcome`. Un ticket qui porte déjà une qualification renvoie `DuplicateQualification`. Un ticket qui a quitté `RECEIVED` sans qualification la garde ([ADR 0021](0021-keep-late-qualification-on-ticket.md)) et renvoie `QualificationArrivedTooLate`. Dans `entrypoints`, `ticketing-worker` logue un retard au niveau `info`, avec le tenant et le statut du ticket, et incrémente la métrique `late_qualifications_total` par tenant ; un doublon est logué au niveau `debug`.

## Conséquences

### Positives

- Le taux de qualifications tardives guide le réglage des échéances en J2.
- Le code et `coding-principles.md` disent la même chose.

### Négatives

- La distinction repose sur la qualification portée par le ticket : elle arrive avec l'ADR 0021.
- Une alerte sur `late_qualifications_total` reste à définir avec les SLO.

## Liens

- [Principes d'écriture du code](../architecture/coding-principles.md)
- [Observabilité](../architecture/observability.md)
- Remplace : —
- Remplacé par : —
