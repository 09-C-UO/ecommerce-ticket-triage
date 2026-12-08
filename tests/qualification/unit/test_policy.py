import pytest

from tests.qualification.builders import (
    POLICY_VERSION,
    a_policy,
    a_predicate_answer,
    a_rule,
)
from triage.qualification.domain.answers import Answer, PredicateAnswer
from triage.qualification.domain.errors import NoRuleMatched
from triage.qualification.domain.triage_decision import TriageDecision


def always(answers: tuple[Answer, ...]) -> bool:  # noqa: ARG001
    return True


def never(answers: tuple[Answer, ...]) -> bool:  # noqa: ARG001
    return False


def customer_is_vip(answers: tuple[Answer, ...]) -> bool:
    return any(
        isinstance(answer, PredicateAnswer)
        and answer.name == "vip"
        and answer.probability >= 0.8
        for answer in answers
    )


def test_the_first_matching_rule_decides() -> None:
    policy = a_policy(
        a_rule(
            name="never_matches",
            condition=never,
            triage_decision=TriageDecision.AUTO_REPLY,
        ),
        a_rule(
            name="default",
            condition=always,
            triage_decision=TriageDecision.DRAFT_FOR_REVIEW,
        ),
    )

    applied_rule = policy.apply(answers=())

    assert applied_rule.rule_name == "default"
    assert applied_rule.triage_decision is TriageDecision.DRAFT_FOR_REVIEW


def test_a_later_matching_rule_never_overrides_an_earlier_one() -> None:
    policy = a_policy(
        a_rule(
            name="escalate_everything",
            condition=always,
            triage_decision=TriageDecision.ESCALATE,
        ),
        a_rule(
            name="default", condition=always, triage_decision=TriageDecision.AUTO_REPLY
        ),
    )

    applied_rule = policy.apply(answers=())

    assert applied_rule.triage_decision is TriageDecision.ESCALATE


def test_the_applied_rule_carries_the_policy_version() -> None:
    policy = a_policy(
        a_rule(
            name="default",
            condition=always,
            triage_decision=TriageDecision.DRAFT_FOR_REVIEW,
        )
    )

    applied_rule = policy.apply(answers=())

    assert applied_rule.policy_version == POLICY_VERSION


def test_a_condition_reads_the_answers() -> None:
    policy = a_policy(
        a_rule(
            name="vip",
            condition=customer_is_vip,
            triage_decision=TriageDecision.ESCALATE,
        ),
        a_rule(
            name="default",
            condition=always,
            triage_decision=TriageDecision.DRAFT_FOR_REVIEW,
        ),
    )

    vip_decision = policy.apply(
        answers=(a_predicate_answer(name="vip", probability=0.9),)
    )
    regular_decision = policy.apply(
        answers=(a_predicate_answer(name="vip", probability=0.1),)
    )

    assert vip_decision.triage_decision is TriageDecision.ESCALATE
    assert regular_decision.triage_decision is TriageDecision.DRAFT_FOR_REVIEW


def test_a_policy_without_matching_rule_is_rejected() -> None:
    policy = a_policy(
        a_rule(
            name="never_matches",
            condition=never,
            triage_decision=TriageDecision.AUTO_REPLY,
        )
    )

    with pytest.raises(NoRuleMatched):
        policy.apply(answers=())
