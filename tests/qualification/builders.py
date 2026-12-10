from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from triage.qualification.domain.answers import (
    CascadeLevel,
    ChoiceAnswer,
    PredicateAnswer,
    ScoreAnswer,
)
from triage.qualification.domain.policy import AppliedRule, Condition, Policy, Rule
from triage.qualification.domain.qualification import Qualification
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.qualification.domain.triage_decision import TriageDecision
from triage.qualification.domain.usd_amount import UsdAmount
from triage.shared_kernel.identifiers import TenantId, TicketId

POLICY_VERSION = 7
DECIDED_AT = datetime(2026, 12, 7, 9, 1, tzinfo=UTC)


def a_predicate_answer(
    *, name: str = "vip", probability: float = 0.9
) -> PredicateAnswer:
    return PredicateAnswer(
        name=name,
        probability=probability,
        confidence=0.95,
        level=CascadeLevel(1),
        provider="simulated",
    )


def a_choice_answer(
    *, name: str = "category", choice: str = "order_status", confidence: float = 0.95
) -> ChoiceAnswer:
    return ChoiceAnswer(
        name=name,
        choice=choice,
        confidence=confidence,
        level=CascadeLevel(1),
        provider="simulated",
    )


def a_score_answer(*, name: str = "urgency", score: float = 0.5) -> ScoreAnswer:
    return ScoreAnswer(
        name=name,
        score=score,
        confidence=0.95,
        level=CascadeLevel(1),
        provider="simulated",
    )


def a_cost() -> UsdAmount:
    return UsdAmount(Decimal("0.0042"))


def a_rule(*, name: str, condition: Condition, triage_decision: TriageDecision) -> Rule:
    return Rule(name=name, condition=condition, triage_decision=triage_decision)


def a_policy(*rules: Rule) -> Policy:
    return Policy(tenant_id=TenantId(uuid4()), version=POLICY_VERSION, rules=rules)


def an_applied_rule() -> AppliedRule:
    return AppliedRule(
        rule_name="default",
        triage_decision=TriageDecision.DRAFT_FOR_REVIEW,
        policy_version=POLICY_VERSION,
    )


def a_redacted_message() -> RedactedMessage:
    return RedactedMessage(
        subject="Commande 42 jamais reçue",
        body="Bonjour, écrivez-moi à [EMAIL_1]",
    )


def a_started_qualification() -> Qualification:
    return Qualification.start(
        ticket_id=TicketId(uuid4()),
        tenant_id=TenantId(uuid4()),
        redacted_message=a_redacted_message(),
    )
