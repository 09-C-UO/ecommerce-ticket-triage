# 0006. Écrire les politiques en YAML, évaluées avec simpleeval

- Statut : Remplacé par ADR-0020
- Date : 2026-12-06

## Contexte et problème

Le modèle propose des probabilités ; des règles déterministes décident de l'action (`auto_reply`, `draft_for_review`, `escalate`). Chaque tenant a ses règles, qui changent plus souvent que le code. Comment écrire et évaluer ces règles ?

## Critères de décision

- Une règle change sans redéploiement.
- Chaque décision enregistre la règle et la version appliquées (audit).
- Une expression ne peut accéder qu'aux valeurs fournies par le moteur.
- Lisible par quelqu'un du support.

## Options considérées

### Règles en code Python

- Pour : typage, tests, aucune dépendance.
- Contre : un changement de seuil demande un déploiement ; pas de version par tenant.

### YAML avec expressions évaluées par simpleeval

- Pour : lisible ; versionné en base par tenant ; simpleeval n'expose que les noms fournis.
- Contre : expressions en chaînes de caractères, vérifiées seulement à l'activation.

### Moteur de règles dédié (OPA, CEL, json-logic)

- Pour : langage conçu pour ça, outillé.
- Contre : un langage de plus à apprendre et un composant de plus à opérer, pour une liste de quatre règles.

## Décision

Les politiques sont des documents YAML versionnés par tenant. Les règles sont évaluées dans l'ordre avec simpleeval ; la première qui correspond gagne. Seuls les noms `predicate`, `choice` et `score` sont exposés aux expressions.

## Conséquences

### Positives

- Une politique est validée à son activation (schéma vérifié, expressions compilées) : une règle invalide ne peut pas devenir active.
- Les seuils recalculés chaque semaine sont proposés comme nouvelle version, jamais appliqués automatiquement.

### Négatives

- simpleeval limite les noms accessibles mais reste un évaluateur d'expressions : seuls des administrateurs écrivent les politiques.
- Une erreur de logique dans une règle ne se voit qu'à l'évaluation sur le dataset doré.

## Liens

- [Couche de décision](../architecture/decision-layer.md)
