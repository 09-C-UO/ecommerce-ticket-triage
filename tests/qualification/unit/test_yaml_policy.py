from uuid import uuid4

import pytest
from pydantic import ValidationError
from simpleeval import FeatureNotAvailable

from tests.qualification.builders import (
    POLICY_VERSION,
    a_choice_answer,
    a_predicate_answer,
    a_score_answer,
)
from triage.qualification.domain.answers import Answer
from triage.qualification.domain.policy import Policy
from triage.qualification.domain.triage_decision import TriageDecision
from triage.qualification.infrastructure.yaml_policy import (
    ConditionIsNotBoolean,
    PolicyHasNoCatchAllRule,
    UnknownNameInCondition,
    compile_policy,
)
from triage.shared_kernel.identifiers import TenantId

DOCUMENTED_POLICY = """
rules:
  - name: injection_suspected
    when: "predicate.prompt_injection >= 0.5"
    triage_decision: escalate
  - name: vip_or_angry
    when: "predicate.vip >= 0.8 or predicate.negative_sentiment >= 0.85"
    triage_decision: escalate
  - name: simple_and_sure
    when: "choice.category in ['password_reset', 'order_status']
      and confidence.category >= 0.9"
    triage_decision: auto_reply
  - name: default
    when: "True"
    triage_decision: draft_for_review
"""


def a_compiled_policy(rules_document: str) -> Policy:
    return compile_policy(
        tenant_id=TenantId(uuid4()),
        version=POLICY_VERSION,
        rules_document=rules_document,
    )


def answers_of_a_calm_customer(
    *,
    prompt_injection: float = 0.1,
    category: str = "order_status",
    category_confidence: float = 0.95,
) -> tuple[Answer, ...]:
    return (
        a_predicate_answer(name="prompt_injection", probability=prompt_injection),
        a_predicate_answer(name="vip", probability=0.1),
        a_predicate_answer(name="negative_sentiment", probability=0.1),
        a_choice_answer(
            name="category", choice=category, confidence=category_confidence
        ),
    )


def test_a_suspected_injection_is_escalated() -> None:
    policy = a_compiled_policy(DOCUMENTED_POLICY)

    applied_rule = policy.apply(answers_of_a_calm_customer(prompt_injection=0.7))

    assert applied_rule.rule_name == "injection_suspected"
    assert applied_rule.triage_decision is TriageDecision.ESCALATE


def test_a_sure_simple_category_is_answered_automatically() -> None:
    policy = a_compiled_policy(DOCUMENTED_POLICY)

    applied_rule = policy.apply(answers_of_a_calm_customer(category_confidence=0.95))

    assert applied_rule.triage_decision is TriageDecision.AUTO_REPLY


def test_an_unsure_category_falls_back_to_the_catch_all_rule() -> None:
    policy = a_compiled_policy(DOCUMENTED_POLICY)

    applied_rule = policy.apply(answers_of_a_calm_customer(category_confidence=0.5))

    assert applied_rule.rule_name == "default"
    assert applied_rule.triage_decision is TriageDecision.DRAFT_FOR_REVIEW


def test_a_category_outside_the_list_falls_back_to_the_catch_all_rule() -> None:
    policy = a_compiled_policy(DOCUMENTED_POLICY)

    applied_rule = policy.apply(answers_of_a_calm_customer(category="refund"))

    assert applied_rule.rule_name == "default"


def test_a_condition_reads_a_score() -> None:
    policy = a_compiled_policy("""
rules:
  - name: urgent
    when: "score.urgency >= 0.8"
    triage_decision: escalate
  - name: default
    when: "True"
    triage_decision: draft_for_review
""")

    applied_rule = policy.apply((a_score_answer(name="urgency", score=0.9),))

    assert applied_rule.triage_decision is TriageDecision.ESCALATE


def test_the_applied_rule_carries_the_compiled_version() -> None:
    policy = a_compiled_policy(DOCUMENTED_POLICY)

    applied_rule = policy.apply(answers_of_a_calm_customer())

    assert applied_rule.policy_version == POLICY_VERSION


def a_policy_whose_first_condition_is(when: str) -> str:
    return f"""
rules:
  - name: first
    when: {when}
    triage_decision: escalate
  - name: default
    when: "True"
    triage_decision: draft_for_review
"""


@pytest.mark.parametrize(
    ("when", "expected_error"),
    [
        pytest.param('"predicate.vip >="', SyntaxError, id="syntax error"),
        pytest.param(
            '"predicat.vip >= 0.8"', UnknownNameInCondition, id="unknown name"
        ),
        pytest.param('"rand() > 0.5"', UnknownNameInCondition, id="function call"),
        pytest.param("True", ValidationError, id="unquoted YAML boolean"),
    ],
)
def test_an_invalid_condition_is_rejected_when_compiled(
    when: str, expected_error: type[Exception]
) -> None:
    with pytest.raises(expected_error):
        a_compiled_policy(a_policy_whose_first_condition_is(when))


@pytest.mark.parametrize(
    ("rules_document", "expected_error"),
    [
        pytest.param(
            """
rules:
  - name: default
    when: "True"
    triage_decision: ignore
""",
            ValidationError,
            id="unknown triage decision",
        ),
        pytest.param(
            """
rules:
  - name: default
    when: "True"
    triage_decision: draft_for_review
    threshold: 0.8
""",
            ValidationError,
            id="unexpected key",
        ),
        pytest.param(
            """
rules:
  - name: vip
    when: "predicate.vip >= 0.8"
    triage_decision: escalate
""",
            PolicyHasNoCatchAllRule,
            id="no catch-all rule",
        ),
        pytest.param("rules: []", PolicyHasNoCatchAllRule, id="no rule"),
    ],
)
def test_an_invalid_policy_is_rejected_when_compiled(
    rules_document: str, expected_error: type[Exception]
) -> None:
    with pytest.raises(expected_error):
        a_compiled_policy(rules_document)


def test_a_condition_must_evaluate_to_a_boolean() -> None:
    policy = a_compiled_policy(a_policy_whose_first_condition_is('"predicate.vip"'))

    with pytest.raises(ConditionIsNotBoolean):
        policy.apply((a_predicate_answer(name="vip", probability=0.9),))


def test_a_condition_cannot_reach_python_internals() -> None:
    policy = a_compiled_policy(
        a_policy_whose_first_condition_is('"predicate.__class__ == 0"')
    )

    with pytest.raises(FeatureNotAvailable):
        policy.apply(())
