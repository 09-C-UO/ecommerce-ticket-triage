# 0004. Utiliser aio-pika comme client RabbitMQ

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Les services sont asynchrones (asyncio). Il faut un client RabbitMQ. Le projet sert à comprendre la messagerie : ack, retries, dead-letter exchange et prefetch doivent être visibles dans le code, pas cachés par un framework.

## Critères de décision

- Compatible asyncio.
- Chaque mécanisme de fiabilité est écrit et donc compris.
- Maintenu et documenté.

## Options considérées

### aio-pika

- Pour : client asyncio bas niveau ; ack, nack, publisher confirms et topologie sont explicites.
- Contre : plus de code à écrire, notamment le consumer de base.

### FastStream

- Pour : décorateurs, sérialisation Pydantic et documentation AsyncAPI fournis.
- Contre : le framework décide de l'ack et des retries à notre place ; c'est précisément ce qu'il faut apprendre.

### pika

- Pour : client historique, très documenté.
- Contre : synchrone ; inadapté aux services asyncio.

## Décision

Le client est aio-pika. Chaque mécanisme (ack, retries, DLX, prefetch) est écrit à la main, donc compris.

## Conséquences

### Positives

- Un seul consumer de base dans `platform/messaging` décide ack, retry ou DLQ ; les contextes n'écrivent que leur logique.

### Négatives

- Le code de `platform/messaging` est à écrire et à tester, y compris la reconnexion.
- Tout calcul CPU synchrone doit sortir de la boucle async, sinon les heartbeats sont ratés.

## Liens

- [ADR-0003 : RabbitMQ](0003-rabbitmq-broker.md)
- [Résilience](../architecture/resilience.md)
