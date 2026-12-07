# 0005. Faire tourner le relais d'outbox dans un processus séparé

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Un service n'écrit jamais directement dans le broker : il écrit l'état métier et l'événement dans sa table `outbox`, dans la même transaction. Quelqu'un doit ensuite lire ces lignes et les publier vers RabbitMQ. Où tourne ce relais ?

## Critères de décision

- Aucun événement perdu en cas de crash.
- Observable et redémarrable sans toucher aux services métier.
- Plusieurs réplicas possibles sans double publication.

## Options considérées

### Tâche de fond dans chaque service

- Pour : un déployable de moins.
- Contre : le relais partage le cycle de vie, les ressources et les pannes du service ; chaque service porte le même code.

### Processus séparé `outbox-relay`

- Pour : se surveille, se met à l'échelle et redémarre seul ; un seul code pour tous les schémas.
- Contre : un déployable de plus.

### Capture de changements avec Debezium

- Pour : pas de polling ; lit directement le journal de Postgres.
- Contre : un composant de plus (Debezium Server) et la réplication logique de Postgres à configurer ; le mécanisme de l'outbox n'est plus écrit à la main, donc moins bien compris.

## Décision

Le relais tourne comme processus séparé, `outbox-relay`. Il lit les lignes non publiées avec `SELECT … FOR UPDATE SKIP LOCKED`, publie avec publisher confirms, puis marque la ligne publiée.

## Conséquences

### Positives

- `SKIP LOCKED` permet plusieurs réplicas sans double publication.
- Un crash entre le commit et la publication ne perd aucun événement : la ligne reste à publier.

### Négatives

- La livraison est « au moins une fois » : les consommateurs doivent être idempotents (table `processed_events`).
- Les tables `outbox` grossissent : une purge par CronJob est nécessaire.

## Liens

- [Résilience](../architecture/resilience.md)
