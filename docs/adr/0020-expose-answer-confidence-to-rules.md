# 0020. Exposer la confiance des réponses aux règles des politiques

- Statut : Accepté
- Date : 2026-12-08

## Contexte et problème

L'[ADR 0006](0006-yaml-rules-with-simpleeval.md) écrit les politiques en YAML, évaluées avec simpleeval, et n'expose que les noms `predicate`, `choice` et `score`. Une règle comme « catégorie simple et modèle sûr de lui » doit pourtant lire la confiance d'une réponse `choice`. Or `choice.category` donne déjà la valeur choisie : `choice.confidence` serait lu comme la question nommée `confidence`. Comment une règle lit-elle la confiance d'une réponse ?

## Critères de décision

- Une expression ne peut accéder qu'aux valeurs fournies par le moteur.
- Un nom dans une expression a un seul sens.
- Lisible par quelqu'un du support.
- Une erreur d'écriture casse au chargement de la politique, pas à l'évaluation.

## Options considérées

### Garder trois noms, la réponse entière derrière chacun

`choice.category.choice`, `choice.category.confidence`.

- Pour : aucun nom de plus.
- Contre : expressions plus longues pour le cas courant ; les attributs de la réponse (`level`, `provider`) deviennent lisibles par les règles.

### Ajouter un quatrième nom, `confidence`

`choice.category` donne la valeur, `confidence.category` sa confiance.

- Pour : expressions courtes ; chaque nom donne une seule valeur ; seul ce que les règles lisent est exposé.
- Contre : le nom d'une question doit être unique dans une requête, tous types confondus.

## Décision

Quatre noms sont exposés : `predicate`, `choice`, `score` et `confidence`, et aucune fonction. La compilation d'une politique vérifie la syntaxe, rejette tout autre nom et exige une dernière règle de condition `"True"`. Le reste de l'ADR 0006 est inchangé : YAML versionné par tenant, évaluation dans l'ordre, première règle qui correspond.

## Conséquences

### Positives

- `confidence.category >= 0.9` se lit comme une phrase.
- Une faute de frappe (`predicat.vip`) ou un appel de fonction (`rand()`) est rejeté au chargement.

### Négatives

- La requête de questions doit garantir l'unicité des noms de question.
- Une réponse absente lue par une condition n'est détectée qu'à l'évaluation : la politique ne déclare pas encore ses questions.

## Liens

- Remplace : [ADR 0006](0006-yaml-rules-with-simpleeval.md)
- Remplacé par : —
- [Couche de décision](../architecture/decision-layer.md)
