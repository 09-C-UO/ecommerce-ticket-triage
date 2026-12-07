# 0003. Utiliser RabbitMQ comme broker de messages

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Les services communiquent par événements, sans s'appeler entre eux. Le broker doit supporter des retries par paliers, des dead letter queues et du backpressure, et un consommateur en panne ne doit pas bloquer les autres.

## Critères de décision

- Retries différés et DLQ sans code applicatif lourd.
- Une file, des retries et une DLQ par consommateur.
- Mémoire modeste : le cluster local dispose de 10 Go pour toute la pile.
- Opérateur Kubernetes disponible.

## Options considérées

### RabbitMQ

- Pour : dead-letter exchanges, TTL par file, prefetch et priorités natifs ; opérateur RabbitMQ Cluster ; métrique de longueur de file pour KEDA.
- Contre : pas de relecture de l'historique : un message consommé disparaît.

### Redpanda (compatible Kafka)

- Pour : journal persistant, relecture de l'historique.
- Contre : retries et DLQ à construire à la main ; plus gourmand en mémoire.

### Redis Streams

- Pour : Redis est déjà présent.
- Contre : DLQ et retries différés à écrire ; mélange cache et messagerie dans le même composant.

## Décision

Le broker est RabbitMQ, avec un exchange `topic` nommé `tickets`. DLQ et retries natifs l'emportent sur la relecture d'historique.

## Conséquences

### Positives

- Topologie par consommateur : `qualification.q`, `qualification.retry.5s`, `.30s`, `.5m`, `qualification.dlq`.
- KEDA met les workers à l'échelle selon la longueur de leur file.

### Négatives

- RabbitMQ ne garantit pas l'ordre avec des retries et plusieurs consommateurs : l'enveloppe porte la version de l'agrégat.
- Redpanda reste envisageable plus tard si la relecture d'historique devient un besoin.

## Liens

- [Flux événementiel](../architecture/event-flow.md)
- [ADR-0004 : client aio-pika](0004-aio-pika-client.md)
