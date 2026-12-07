# Sécurité

Un ticket est une entrée non fiable écrite par un inconnu : il peut contenir des données personnelles et des instructions destinées au modèle. La sécurité porte donc autant sur le contenu que sur l'infrastructure.

## Données personnelles

- `qualification-worker` masque emails, téléphones, IBAN et noms avec Presidio avant tout appel à un fournisseur cloud ; le corps original reste dans `ticketing.tickets`.
- Les fournisseurs locaux (niveaux 0 et 1) peuvent recevoir le texte original ; les niveaux cloud reçoivent uniquement `body_redacted`.
- `responder` réinjecte les vraies valeurs dans la réponse finale à partir d'une table de correspondance propre au ticket.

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
- NetworkPolicy en refus par défaut : seul `decision-gateway` sort vers Internet, seul `responder` parle à `fake-erp`, chaque service n'atteint que son propre schéma Postgres via un utilisateur dédié.
- `backoffice-api` protégé par JWT avec rôles (`agent`, `admin`) ; le replay de DLQ est réservé à `admin`.

*Dernière revue : 2026-12-06*
