# Couche de décision

Le modèle propose, les règles décident. Des fournisseurs de modèles répondent à des questions typées avec des probabilités ; `qualification-worker` transforme ensuite ces probabilités en décision de tri avec des règles déterministes.

## Interface interne

L'interface reprend les trois types de questions de la Decisions API d'OpenAI (`predicate`, `choice`, `score`). Cette API devient ainsi un fournisseur parmi d'autres, sans dépendance à un seul vendeur.

```python
class Choice(BaseModel):
    value: str
    description: str | None = None

class Question(BaseModel):
    type: Literal["predicate", "choice", "score"]
    name: str
    instructions: str
    choices: list[Choice] | None = None      # choice
    levels: list[Choice] | None = None       # score, 2 à 10 niveaux

class DecisionRequest(BaseModel):
    tenant_id: str
    step: Literal["classify", "safety", "draft", "agent_erp"]
    input: str
    questions: list[Question]
    max_level: int = 2

class Answer(BaseModel):
    name: str
    type: str
    probability: float | None = None          # predicate
    choice: str | None = None                 # choice
    score: float | None = None                # score
    probabilities: dict[str, float] = {}
    confidence: float
    level: int                                # niveau de la cascade qui a répondu
    provider: str
```

## Cascade de fournisseurs

Chaque question part au niveau le moins cher. Si la confiance est sous le seuil calibré pour cette question, elle monte au niveau suivant, jusqu'à `max_level`. Seules les questions incertaines montent : une requête de cinq questions peut en résoudre trois au niveau 0 et deux au niveau 2.

| Niveau | Fournisseur | Où il tourne | Probabilités | Rôle |
| --- | --- | --- | --- | --- |
| 0 | Embeddings + régression logistique (scikit-learn) | Pod CPU dans le cluster | Natives (`predict_proba`) | Cas évidents, majorité du volume visée |
| 1 | Petit modèle 3–4B via Ollama | GPU de l'hôte | Logprobs si disponibles, sinon vote sur plusieurs échantillons | Cas moyens, mode dégradé hors ligne |
| 2 | Decisions API (`gpt-6-luna`) | Cloud | Natives | Cas ambigus |
| 3 | LLM génératif (gamme intermédiaire ou haute) | Cloud | Aucune : sortie structurée | Rédaction des réponses, agent ERP, cas complexes |

Le niveau 3 ne sert pas à classer : il est réservé à `responder`. L'étape `incident` ne pose pas de question : elle passe par l'endpoint d'embedding de la [passerelle LLM](model-gateway.md). Le niveau 0 exige un dataset étiqueté ; tant qu'il n'existe pas, la cascade démarre au niveau 1.

Le routage, les budgets et la protection des fournisseurs sont décrits dans [passerelle LLM](model-gateway.md).

Le port `DecisionProvider` de `qualification` renvoie les réponses et le coût des appels, que la qualification garde et que `qualification.decided` publie. Tant que `decision-gateway` n'existe pas, `SimulatedDecisionProvider` le remplace : il répond sûr de lui, sans frais, chaque prédicat faux et chaque choix au premier de sa liste, si bien que la règle par défaut décide.

Jusqu'à J4, chaque tenant reçoit le même questionnaire fixe, `FIXED_QUESTIONNAIRE`, qui reprend les questions de la politique d'exemple ci-dessous. En J4, chaque politique déclarera les questions que ses règles lisent ([ADR 0020](../adr/0020-expose-answer-confidence-to-rules.md)).

## Moteur de règles

Les politiques sont stockées par tenant et versionnées. Chaque décision enregistre la règle et la version appliquées. Le choix de YAML et de simpleeval est tracé dans l'[ADR 0006](../adr/0006-yaml-rules-with-simpleeval.md), les noms exposés aux expressions dans l'[ADR 0020](../adr/0020-expose-answer-confidence-to-rules.md).

Le document YAML ne contient que les règles : le tenant et la version sont des colonnes de la table `policies` (voir [modèle de données](data-model.md)).

```yaml
rules:
  - name: injection_suspected
    when: "predicate.prompt_injection >= 0.5"
    triage_decision: escalate
  - name: vip_or_angry
    when: "predicate.vip >= 0.8 or predicate.negative_sentiment >= 0.85"
    triage_decision: escalate
  - name: simple_and_sure
    when: "choice.category in ['password_reset', 'order_status'] and confidence.category >= 0.9"
    triage_decision: auto_reply
  - name: default
    when: "True"
    triage_decision: draft_for_review
```

Les règles sont évaluées dans l'ordre avec simpleeval : la première qui correspond gagne. Quatre noms sont exposés aux expressions, et aucune fonction :

- `predicate.<question>` : probabilité d'une réponse `predicate` ;
- `choice.<question>` : valeur choisie d'une réponse `choice` ;
- `score.<question>` : score d'une réponse `score` ;
- `confidence.<question>` : confiance de la réponse, quel que soit son type.

Le nom d'une question est donc unique dans une requête. Une condition rend un booléen ; la dernière règle d'une politique est la règle par défaut, de condition `"True"`, entre guillemets pour que YAML la lise comme une chaîne.

L'ordre d'évaluation est une règle métier : il vit dans le domaine, dans `Policy.apply`, qui ne voit que des conditions Python. L'infrastructure compile chaque `when` en condition au chargement de la politique (`compile_policy`) : le domaine ignore YAML et simpleeval. La compilation rejette une syntaxe invalide, un nom non exposé, une clé inconnue et une politique sans règle par défaut. Une réponse absente lue par une condition fait échouer l'évaluation.

Les seuils viennent de la calibration sur le dataset doré (voir [observabilité et évaluation](observability.md)). Ils pèsent le coût d'une mauvaise réponse automatique contre celui d'une validation humaine inutile.

*Dernière revue : 2026-12-06*
