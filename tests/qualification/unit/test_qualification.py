from uuid import uuid4

import pytest

from tests.qualification.builders import (
    DECIDED_AT,
    a_cost,
    a_predicate_answer,
    a_redacted_message,
    a_started_qualification,
    an_applied_rule,
)
from triage.qualification.domain.errors import QualificationAlreadyDecided
from triage.qualification.domain.events import QualificationDecided
from triage.qualification.domain.qualification import Qualification
from triage.qualification.domain.qualification_status import QualificationStatus
from triage.shared_kernel.identifiers import TenantId, TicketId


def a_decided_qualification() -> Qualification:
    qualification = a_started_qualification()
    qualification.decide(
        (a_predicate_answer(),), a_cost(), an_applied_rule(), DECIDED_AT
    )
    qualification.collect_events()
    return qualification


def test_a_started_qualification_is_in_started_status() -> None:
    qualification = a_started_qualification()

    assert qualification.status is QualificationStatus.STARTED


def test_a_started_qualification_starts_at_version_one() -> None:
    qualification = a_started_qualification()

    assert qualification.version == 1


def test_starting_a_qualification_records_no_event() -> None:
    qualification = a_started_qualification()

    assert qualification.collect_events() == []


def test_deciding_moves_the_qualification_to_decided() -> None:
    qualification = a_started_qualification()

    qualification.decide(
        (a_predicate_answer(),), a_cost(), an_applied_rule(), DECIDED_AT
    )

    assert qualification.status is QualificationStatus.DECIDED


def test_deciding_increments_the_version() -> None:
    qualification = a_started_qualification()

    qualification.decide(
        (a_predicate_answer(),), a_cost(), an_applied_rule(), DECIDED_AT
    )

    assert qualification.version == 2


def test_deciding_records_qualification_decided() -> None:
    ticket_id = TicketId(uuid4())
    tenant_id = TenantId(uuid4())
    qualification = Qualification.start(ticket_id, tenant_id, a_redacted_message())

    qualification.decide(
        (a_predicate_answer(),), a_cost(), an_applied_rule(), DECIDED_AT
    )

    assert qualification.collect_events() == [
        QualificationDecided(
            ticket_id=ticket_id,
            tenant_id=tenant_id,
            redacted_message=a_redacted_message(),
            answers=(a_predicate_answer(),),
            cost=a_cost(),
            applied_rule=an_applied_rule(),
            decided_at=DECIDED_AT,
        )
    ]


def test_collecting_events_empties_the_recorded_events() -> None:
    qualification = a_started_qualification()
    qualification.decide(
        (a_predicate_answer(),), a_cost(), an_applied_rule(), DECIDED_AT
    )

    qualification.collect_events()

    assert qualification.collect_events() == []


def test_a_decided_qualification_cannot_be_decided_again() -> None:
    qualification = a_decided_qualification()

    with pytest.raises(QualificationAlreadyDecided):
        qualification.decide(
            (a_predicate_answer(),), a_cost(), an_applied_rule(), DECIDED_AT
        )

    assert qualification.version == 2
    assert qualification.collect_events() == []
