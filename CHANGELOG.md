# Changelog

Ce fichier liste les changements visibles du projet, du plus récent au plus ancien.

Le format suit [Keep a Changelog 1.1.0](https://keepachangelog.com/fr/1.1.0/) et le projet suit le [versionnage sémantique](https://semver.org/lang/fr/). Chaque jalon donne une version mineure : J1 donne `0.1.0`, J7 donne `0.7.0`.

## [Unreleased]

### Added

- Documentation de départ en docs-as-code : `README.md`, `CONTRIBUTING.md`, guide d'écriture et glossaire du langage commun.
- Architecture migrée depuis le document de conception vers `docs/architecture/`, avec les diagrammes C4 de contexte et de conteneurs en Mermaid.
- ADR 0001 à 0011 pour les décisions structurantes prises avant le premier code.
- Licence MIT.
- Event Storming du cycle de vie d'un ticket (`docs/architecture/event-storming.md`) et catalogue des événements d'intégration (`docs/event-catalog.md`).
- ADR 0012 à 0018 : masquage à la réception, envoi des réponses par `ticketing`, nommage des événements, watchdog, embeddings par la gateway, déployable `ticketing-worker`, validation intégrée à `Ticket`.

### Changed

- Événements renommés : `ticket.qualified` devient `qualification.decided`, `ticket.awaiting_review` devient `reply.drafted`, `ticket.reviewed` devient `review.rejected` ; `ticket.responded` et `llm.call.recorded` ne sont plus publiés.
- Cycle de vie du ticket : nouveaux états `DRAFT_REJECTED` et `REPLY_APPROVED`, escalade sur échéance dépassée.
- `Review` devient une entité de `Ticket` ; `Reply` se limite aux brouillons.
- Critère de sortie de J1 : un ticket reçu revient dans `ticketing` à l'état `QUALIFIED`.
