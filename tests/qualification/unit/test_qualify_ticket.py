from uuid import uuid4

import pytest

from tests.qualification.builders import (
    DECIDED_AT,
    a_cost,
    a_policy,
    a_predicate_answer,
    a_redacted_message,
    a_rule,
)
from tests.qualification.fakes import (
    FixedClock,
    InMemoryQualificationUnitOfWork,
    StubDecisionProvider,
)
from triage.qualification.application.ports import ProvidedAnswers
from triage.qualification.application.use_cases.qualify_ticket import QualifyTicket
from triage.qualification.domain.errors import TenantHasNoActivePolicy
from triage.qualification.domain.events import QualificationDecided
from triage.qualification.domain.policy import AppliedRule, Policy
from triage.qualification.domain.questionnaire import (
    PredicateQuestion,
    Questionnaire,
)
from triage.qualification.domain.triage_decision import TriageDecision
from triage.shared_kernel.identifiers import TicketId

pytestmark = pytest.mark.anyio

A_QUESTIONNAIRE = Questionnaire(
    questions=(PredicateQuestion(name="vip", instructions="Is the customer a VIP?"),)
)


def an_escalating_policy() -> Policy:
    return a_policy(
        a_rule(
            name="escalate_everything",
            condition=lambda _answers: True,
            triage_decision=TriageDecision.ESCALATE,
        )
    )


def a_unit_of_work_with_active(policy: Policy) -> InMemoryQualificationUnitOfWork:
    unit_of_work = InMemoryQualificationUnitOfWork()
    unit_of_work.policies.active_policies.append(policy)
    return unit_of_work


def a_decision_provider() -> StubDecisionProvider:
    return StubDecisionProvider(
        ProvidedAnswers(answers=(a_predicate_answer(),), cost=a_cost())
    )


def qualify_ticket_with(
    unit_of_work: InMemoryQualificationUnitOfWork,
    decision_provider: StubDecisionProvider,
) -> QualifyTicket:
    return QualifyTicket(
        unit_of_work=unit_of_work,
        questionnaire=A_QUESTIONNAIRE,
        decision_provider=decision_provider,
        clock=FixedClock(DECIDED_AT),
    )


async def test_a_qualified_ticket_has_its_qualification_saved() -> None:
    policy = an_escalating_policy()
    unit_of_work = a_unit_of_work_with_active(policy)
    ticket_id = TicketId(uuid4())

    await qualify_ticket_with(unit_of_work, a_decision_provider())(
        ticket_id, policy.tenant_id, a_redacted_message()
    )

    [saved_qualification] = unit_of_work.qualifications.saved_qualifications
    assert saved_qualification.ticket_id == ticket_id


async def test_qualifying_a_ticket_writes_qualification_decided_to_the_outbox() -> None:
    policy = an_escalating_policy()
    unit_of_work = a_unit_of_work_with_active(policy)
    ticket_id = TicketId(uuid4())

    await qualify_ticket_with(unit_of_work, a_decision_provider())(
        ticket_id, policy.tenant_id, a_redacted_message()
    )

    assert unit_of_work.outbox == [
        QualificationDecided(
            ticket_id=ticket_id,
            tenant_id=policy.tenant_id,
            redacted_message=a_redacted_message(),
            answers=(a_predicate_answer(),),
            cost=a_cost(),
            applied_rule=AppliedRule(
                rule_name="escalate_everything",
                triage_decision=TriageDecision.ESCALATE,
                policy_version=policy.version,
            ),
            decided_at=DECIDED_AT,
        )
    ]


async def test_the_model_is_asked_the_questionnaire() -> None:
    policy = an_escalating_policy()
    decision_provider = a_decision_provider()

    await qualify_ticket_with(a_unit_of_work_with_active(policy), decision_provider)(
        TicketId(uuid4()), policy.tenant_id, a_redacted_message()
    )

    assert decision_provider.asked_questionnaires == [A_QUESTIONNAIRE]


async def test_an_already_qualified_ticket_is_not_qualified_again() -> None:
    policy = an_escalating_policy()
    unit_of_work = a_unit_of_work_with_active(policy)
    decision_provider = a_decision_provider()
    qualify_ticket = qualify_ticket_with(unit_of_work, decision_provider)
    ticket_id = TicketId(uuid4())
    await qualify_ticket(ticket_id, policy.tenant_id, a_redacted_message())

    await qualify_ticket(ticket_id, policy.tenant_id, a_redacted_message())

    assert len(unit_of_work.qualifications.saved_qualifications) == 1
    assert len(unit_of_work.outbox) == 1
    assert len(decision_provider.asked_questionnaires) == 1


async def test_a_tenant_without_active_policy_cannot_have_tickets_qualified() -> None:
    unit_of_work = a_unit_of_work_with_active(an_escalating_policy())
    decision_provider = a_decision_provider()
    tenant_without_policy = a_policy().tenant_id

    with pytest.raises(TenantHasNoActivePolicy):
        await qualify_ticket_with(unit_of_work, decision_provider)(
            TicketId(uuid4()), tenant_without_policy, a_redacted_message()
        )

    assert unit_of_work.qualifications.saved_qualifications == []
    assert unit_of_work.outbox == []
    assert decision_provider.asked_questionnaires == []
