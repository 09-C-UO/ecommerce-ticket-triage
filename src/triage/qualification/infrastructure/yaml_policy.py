import ast
from types import SimpleNamespace

import yaml
from pydantic import BaseModel, ConfigDict, StrictStr
from simpleeval import EvalWithCompoundTypes

from triage.qualification.domain.answers import (
    Answer,
    ChoiceAnswer,
    PredicateAnswer,
    ScoreAnswer,
)
from triage.qualification.domain.policy import Condition, Policy, Rule
from triage.qualification.domain.triage_decision import TriageDecision
from triage.shared_kernel.identifiers import TenantId

# The only names a condition may read (ADR 0020).
EXPOSED_NAMES = frozenset({"predicate", "choice", "score", "confidence"})
CATCH_ALL_CONDITION = "True"


class UnknownNameInCondition(Exception):
    def __init__(self, name: str, expression: str) -> None:
        super().__init__(f"Unknown name {name!r} in condition {expression!r}")


class PolicyHasNoCatchAllRule(Exception):
    def __init__(self) -> None:
        super().__init__(
            f"The last rule of a policy must have the condition {CATCH_ALL_CONDITION!r}"
        )


class ConditionIsNotBoolean(Exception):
    def __init__(self, expression: str) -> None:
        super().__init__(f"Condition {expression!r} did not evaluate to a boolean")


class _RuleDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: StrictStr
    when: StrictStr
    triage_decision: TriageDecision


class _PolicyDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rules: list[_RuleDocument]


def compile_policy(tenant_id: TenantId, version: int, rules_document: str) -> Policy:
    document = _PolicyDocument.model_validate(yaml.safe_load(rules_document))
    _ensure_policy_ends_with_catch_all_rule(document)
    return Policy(
        tenant_id=tenant_id,
        version=version,
        rules=tuple(_compile_rule(rule) for rule in document.rules),
    )


def _ensure_policy_ends_with_catch_all_rule(document: _PolicyDocument) -> None:
    if not document.rules or document.rules[-1].when != CATCH_ALL_CONDITION:
        raise PolicyHasNoCatchAllRule


def _compile_rule(rule: _RuleDocument) -> Rule:
    return Rule(
        name=rule.name,
        condition=_compile_condition(rule.when),
        triage_decision=rule.triage_decision,
    )


def _compile_condition(expression: str) -> Condition:
    parsed_expression = EvalWithCompoundTypes().parse(expression)
    _ensure_only_exposed_names(parsed_expression, expression)

    def condition(answers: tuple[Answer, ...]) -> bool:
        evaluator = EvalWithCompoundTypes(names=_names_from(answers), functions={})
        result = evaluator.eval(expression, previously_parsed=parsed_expression)
        if not isinstance(result, bool):
            raise ConditionIsNotBoolean(expression)
        return result

    return condition


def _ensure_only_exposed_names(parsed_expression: ast.AST, expression: str) -> None:
    for node in ast.walk(parsed_expression):
        if isinstance(node, ast.Name) and node.id not in EXPOSED_NAMES:
            raise UnknownNameInCondition(node.id, expression)


def _names_from(answers: tuple[Answer, ...]) -> dict[str, SimpleNamespace]:
    # SimpleNamespace, not dict: simpleeval tries getattr first, so a question
    # named "keys" would read the dict method instead of the answer.
    return {
        "predicate": SimpleNamespace(
            **{
                answer.name: answer.probability
                for answer in answers
                if isinstance(answer, PredicateAnswer)
            }
        ),
        "choice": SimpleNamespace(
            **{
                answer.name: answer.choice
                for answer in answers
                if isinstance(answer, ChoiceAnswer)
            }
        ),
        "score": SimpleNamespace(
            **{
                answer.name: answer.score
                for answer in answers
                if isinstance(answer, ScoreAnswer)
            }
        ),
        "confidence": SimpleNamespace(
            **{answer.name: answer.confidence for answer in answers}
        ),
    }
