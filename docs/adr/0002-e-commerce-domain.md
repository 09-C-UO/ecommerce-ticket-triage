# 0002. Prendre le support e-commerce comme domaine métier fictif

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

`triage` est un projet d'apprentissage : il lui faut un domaine métier fictif mais crédible. Le domaine doit produire des tickets variés, des actions sur un système externe et des incidents en rafale.

## Critères de décision

- Les tickets se classent en catégories nettes, avec des cas ambigus.
- Un système externe existe et justifie un agent qui agit (consulter, rembourser).
- Des pannes réelles produisent des pics de tickets similaires.
- Un dataset public ou synthétique est facile à obtenir.

## Options considérées

### E-commerce : commandes, livraisons, remboursements

- Pour : un ERP justifie l'agent et l'Anti-Corruption Layer ; une panne de paiement ou un retard transporteur crée un incident naturel.
- Contre : domaine très courant, peu original.

### Support SaaS générique (comptes, facturation, bugs)

- Pour : proche d'un métier de développeur.
- Contre : peu d'actions sur un système externe ; les incidents se confondent avec le monitoring technique.

## Décision

Le domaine est le support d'un site e-commerce : commandes, livraisons, remboursements. L'agent ERP et la détection d'incidents en découlent naturellement.

## Conséquences

### Positives

- `fake-erp` simule un vrai système externe, avec statut de commande et remboursement.
- Les catégories du dataset doré sont évidentes : statut de commande, livraison, remboursement, mot de passe.

### Négatives

- Le remboursement est une action à risque : plafond, validation humaine et outils en lecture seule sont obligatoires pour l'agent ERP.

## Liens

- [Vue d'ensemble](../architecture/overview.md)
