# Sécurité

Un ticket est une entrée non fiable écrite par un inconnu : il peut contenir des données personnelles et des instructions destinées au modèle. La sécurité porte donc autant sur le contenu que sur l'infrastructure.

## Données personnelles

- `ingest-api` masque emails, téléphones, IBAN et noms dès la réception : expressions régulières en J1, Presidio en J6. Le sujet et le corps originaux restent dans `ticketing.tickets` ([ADR 0012](../adr/0012-redact-personal-data-at-reception.md)).
- Seuls `subject_redacted` et `body_redacted` circulent dans les événements ; tous les niveaux de la cascade, locaux comme cloud, reçoivent le texte masqué.
- `ticketing-worker` réinjecte les vraies valeurs dans la réponse avant l'envoi, à partir de la table `redactions` propre au ticket ([ADR 0013](../adr/0013-ticketing-delivers-replies.md)).

## Prompt injection

- La question `prompt_injection` (prédicat) est posée sur chaque ticket à l'étape `safety`, sans cache.
- Le texte du ticket est toujours passé comme donnée délimitée, jamais concaténé aux instructions.
- L'agent ERP n'a que des outils en lecture, sauf le remboursement, plafonné en montant et toujours soumis à validation humaine.
- Un jeu de tickets malveillants fait partie du dataset doré : une régression sur ce jeu bloque le déploiement.

## Multi-tenant

- Chaque requête porte un `tenant_id` dérivé de la clé API, jamais d'un champ envoyé par le client.
- Toutes les requêtes SQL filtrent par `tenant_id` ; Row-Level Security Postgres en seconde barrière.
- Le cache sémantique et le clustering d'incidents sont cloisonnés par tenant.

## Secrets et réseau

- Clés de fournisseurs dans des `Secret` Kubernetes, chiffrés dans Git avec Sealed Secrets ; jamais dans les images ni les ConfigMaps.
- Seul `decision-gateway` reçoit les clés des fournisseurs LLM.
- NetworkPolicy en refus par défaut : seul `decision-gateway` sort vers Internet, seul `responder` parle à `fake-erp`, seul `ticketing-worker` parle au serveur de messagerie, chaque service n'atteint que son propre schéma Postgres via un utilisateur dédié.
- `backoffice-api` protégé par JWT avec rôles (`agent`, `admin`) ; le replay de DLQ est réservé à `admin`.

*Dernière revue : 2026-12-06*
