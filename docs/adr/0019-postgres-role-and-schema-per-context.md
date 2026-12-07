# 0019. Isoler chaque contexte dans Postgres par un rôle et un schéma, créés hors d'Alembic

- Statut : Accepté
- Date : 2026-12-07

## Contexte et problème

Chaque bounded context possède son schéma Postgres, et aucun contexte ne lit les tables d'un autre ([modèle de données](../architecture/data-model.md)). Écrite seulement dans la documentation, cette règle ne tient que par discipline. J1 démarre Postgres en Docker Compose avec deux contextes, `ticketing` et `qualification`. Qui crée les rôles et les schémas, et comment la base fait-elle respecter la frontière ?

## Critères de décision

- La base refuse un accès d'un contexte au schéma d'un autre, sans dépendre du code.
- Les migrations tournent sans privilège de superutilisateur.
- Le même partage des responsabilités tient en Docker Compose puis sous Kubernetes.
- Le moins de pièces possible en J1.

## Options considérées

### Un seul utilisateur pour toute la base, schémas créés par Alembic

- Pour : une seule chaîne de connexion ; rien à créer à la main.
- Contre : la frontière entre contextes ne tient que par les revues de code ; Alembic tourne avec tous les droits.

### Rôles et schémas créés par Alembic

- Pour : tout le schéma de la base est versionné au même endroit.
- Contre : Alembic doit tourner en superutilisateur pour créer des rôles ; les mots de passe des rôles passent par les migrations.

### Rôles et schémas créés par l'infrastructure, tables par Alembic

- Pour : chaque rôle possède son schéma et n'a aucun droit sur les autres ; Alembic tourne avec le rôle du contexte, sans privilège ; sous Kubernetes, CloudNativePG reprend la création des rôles.
- Contre : deux outils au lieu d'un ; en Compose, le script d'initialisation ne tourne que sur un volume vide.

## Décision

Chaque contexte a un rôle Postgres du même nom, propriétaire d'un schéma du même nom, avec ce schéma pour `search_path`. L'infrastructure crée rôles et schémas : en Compose, le script `deploy/compose/postgres/initdb/create-context-schemas.sh` ; sous Kubernetes, l'opérateur Postgres. Alembic ne crée que les tables, avec le rôle du contexte.

## Conséquences

### Positives

- Une requête de `ticketing` vers le schéma `qualification` échoue avec `permission denied for schema qualification` : vérifié à la mise en place de l'outillage.
- Chaque déployable reçoit le mot de passe du seul rôle de son contexte.

### Négatives

- Un contexte ajouté demande une ligne dans le script d'initialisation, puis `docker compose down --volumes` pour le rejouer.
- `outbox-relay` lit les tables `outbox` de tous les contextes : il lui faudra un rôle avec un droit de lecture et de mise à jour sur ces seules tables.

## Liens

- [Modèle de données](../architecture/data-model.md)
- [Environnement local](../architecture/local-environment.md)
- Remplace : —
- Remplacé par : —
