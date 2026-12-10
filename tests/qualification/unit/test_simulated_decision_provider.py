from uuid import uuid4

import pytest

from tests.qualification.builders import a_redacted_message
from triage.qualification.application.ports import ProvidedAnswers
from triage.qualification.domain.answers import ChoiceAnswer, PredicateAnswer
from triage.qualification.domain.triage_decision import TriageDecision
from triage.qualification.infrastructure.fixed_questionnaire import (
    FIXED_QUESTIONNAIRE,
)
from triage.qualification.infrastructure.simulated_decision_provider import (
    SimulatedDecisionProvider,
)
from triage.qualification.infrastructure.yaml_policy import compile_policy
from triage.shared_kernel.identifiers import TenantId, TicketId

pytestmark = pytest.mark.anyio

# The example policy of decision-layer.md.
EXAMPLE_POLICY = """
rules:
  - name: injection_suspected
    when: "predicate.prompt_injection >= 0.5"
    triage_decision: escalate
  - name: vip_or_angry
    when: "predicate.vip >= 0.8 or predicate.negative_sentiment >= 0.85"
    triage_decision: escalate
  - name: simple_and_sure
    when: >-
      choice.category in ['password_reset', 'order_status']
      and confidence.category >= 0.9
    triage_decision: auto_reply
  - name: default
    when: "True"
    triage_decision: draft_for_review
"""


async def simulated_answers_to_the_fixed_questionnaire() -> ProvidedAnswers:
    return await SimulatedDecisionProvider().ask(
        ticket_id=TicketId(uuid4()),
        tenant_id=TenantId(uuid4()),
        redacted_message=a_redacted_message(),
        questionnaire=FIXED_QUESTIONNAIRE,
    )


async def test_every_question_gets_one_answer_with_its_name() -> None:
    provided_answers = await simulated_answers_to_the_fixed_questionnaire()

    assert [answer.name for answer in provided_answers.answers] == [
        question.name for question in FIXED_QUESTIONNAIRE.questions
    ]


async def test_every_predicate_is_answered_false() -> None:
    provided_answers = await simulated_answers_to_the_fixed_questionnaire()

    assert all(
        answer.probability == 0.0
        for answer in provided_answers.answers
        if isinstance(answer, PredicateAnswer)
    )


async def test_every_choice_is_answered_with_its_first_choice() -> None:
    provided_answers = await simulated_answers_to_the_fixed_questionnaire()

    [category] = [
        answer
        for answer in provided_answers.answers
        if isinstance(answer, ChoiceAnswer)
    ]
    assert category.choice == "other"


async def test_simulated_answers_cost_nothing() -> None:
    provided_answers = await simulated_answers_to_the_fixed_questionnaire()

    assert provided_answers.cost.value == 0


async def test_the_default_rule_of_the_example_policy_decides() -> None:
    provided_answers = await simulated_answers_to_the_fixed_questionnaire()
    policy = compile_policy(TenantId(uuid4()), 1, EXAMPLE_POLICY)

    applied_rule = policy.apply(provided_answers.answers)

    assert applied_rule.rule_name == "default"
    assert applied_rule.triage_decision is TriageDecision.DRAFT_FOR_REVIEW
