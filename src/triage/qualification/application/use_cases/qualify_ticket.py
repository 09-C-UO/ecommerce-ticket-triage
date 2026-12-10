from triage.qualification.application.ports import (
    Clock,
    DecisionProvider,
    QualificationUnitOfWork,
)
from triage.qualification.domain.errors import TenantHasNoActivePolicy
from triage.qualification.domain.qualification import Qualification
from triage.qualification.domain.questionnaire import Questionnaire
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.shared_kernel.identifiers import TenantId, TicketId


class QualifyTicket:
    def __init__(
        self,
        unit_of_work: QualificationUnitOfWork,
        questionnaire: Questionnaire,
        decision_provider: DecisionProvider,
        clock: Clock,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._questionnaire = questionnaire
        self._decision_provider = decision_provider
        self._clock = clock

    async def __call__(
        self,
        ticket_id: TicketId,
        tenant_id: TenantId,
        redacted_message: RedactedMessage,
    ) -> None:
        async with self._unit_of_work as unit_of_work:
            if await unit_of_work.qualifications.has_qualification_for(ticket_id):
                return

            active_policy = await unit_of_work.policies.find_active_policy_of(tenant_id)
            if active_policy is None:
                raise TenantHasNoActivePolicy(tenant_id)

            qualification = Qualification.start(
                ticket_id=ticket_id,
                tenant_id=tenant_id,
                redacted_message=redacted_message,
            )
            # Asked inside the transaction (ADR 0008): a slow model holds the
            # connection until J4 splits start and decide in two transactions.
            provided_answers = await self._decision_provider.ask(
                ticket_id=ticket_id,
                tenant_id=tenant_id,
                redacted_message=redacted_message,
                questionnaire=self._questionnaire,
            )
            qualification.decide(
                answers=provided_answers.answers,
                cost=provided_answers.cost,
                applied_rule=active_policy.apply(provided_answers.answers),
                decided_at=self._clock.now(),
            )
            await unit_of_work.qualifications.add(qualification)
            await unit_of_work.commit()
