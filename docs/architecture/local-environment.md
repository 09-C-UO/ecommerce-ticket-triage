# Contraintes matérielles locales

La machine de développement a 15.9 Go de RAM, 12 cœurs et une RTX 2060 à 6 Go de VRAM. WSL2 reçoit par défaut la moitié de la RAM, soit 7.7 Go, ce qui ne suffit pas pour toute la pile.

## Réglages retenus

- WSL2 à 10 Go via `%UserProfile%\.wslconfig` (`[wsl2]`, `memory=10GB`, `swap=4GB`), ce qui laisse environ 6 Go à Windows.
- Ollama tourne sous Windows, hors de WSL : il utilise le GPU directement et sa RAM ne compte pas dans les 10 Go de WSL.
- Environ 4 Go de VRAM restent libres après l'affichage : un modèle 3–4B quantifié Q4 (2.5 à 3.5 Go) et un modèle d'embeddings (moins de 0.3 Go) tiennent ; un 7–8B ne tient pas sans déborder sur le CPU.

```ini
[wsl2]
memory=10GB
swap=4GB
```

## Budget mémoire dans WSL

Ordres de grandeur, à mesurer au jalon J3.

| Bloc | RAM estimée | Toujours actif |
| --- | --- | --- |
| k3s (serveur + agent) | 0.6–0.8 Go | oui |
| Postgres | 0.3–0.5 Go | oui |
| RabbitMQ | 0.3–0.5 Go | oui |
| Redis | moins de 0.1 Go | oui |
| 7 déployables applicatifs + `outbox-relay` + `fake-erp` | 1–1.5 Go | oui |
| Niveau 0 (scikit-learn) | 0.2–0.4 Go | oui |
| Prometheus + Grafana + Loki + Tempo | 1.5–2 Go | profil observability |
| Langfuse (avec ses dépendances) | 1.5–2.5 Go | profil llmops |

Le socle tient dans 3 à 4 Go. Les profils observability et llmops s'activent à la demande via les valeurs Helm, pas en permanence. Une limite `memory` sur chaque pod évite qu'un service gourmand fasse tomber le nœud.

## Docker Compose avant Kubernetes

De J1 à J2, Postgres et RabbitMQ tournent en Docker Compose (`deploy/compose/compose.yaml`) ; `make up` les démarre et attend leurs healthchecks.

- Les ports n'écoutent que sur `127.0.0.1` : rien n'est exposé au réseau local.
- Les mots de passe viennent de `deploy/compose/.env`, ignoré par Git ; `.env.example` donne la liste des variables. Compose refuse de démarrer s'il en manque une.
- Les images sont épinglées par tag et par digest : un tag peut être republié, un digest non.
- Le script `postgres/initdb/create-context-schemas.sh` crée un rôle et un schéma par contexte ([ADR 0019](../adr/0019-postgres-role-and-schema-per-context.md)). Postgres ne l'exécute que sur un volume vide : après une modification du script, `docker compose --file deploy/compose/compose.yaml down --volumes` efface les données pour le rejouer.

Le GPU dans le cluster (NVIDIA device plugin, image k3s avec le runtime NVIDIA) reste un bonus du dernier jalon : sous WSL, c'est la partie la plus fragile de la configuration.

*Dernière revue : 2026-12-06*
