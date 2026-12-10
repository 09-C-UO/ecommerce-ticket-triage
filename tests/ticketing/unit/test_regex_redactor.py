import pytest

from triage.ticketing.domain.submission import (
    CustomerMessage,
    RedactedMessage,
    Replacement,
)
from triage.ticketing.infrastructure.regex_redactor import RegexPersonalDataRedactor

pytestmark = pytest.mark.anyio


async def redact_body(body: str) -> str:
    redaction = await RegexPersonalDataRedactor().redact(
        CustomerMessage(subject="Commande 42", body=body)
    )
    return redaction.redacted_message.body


@pytest.mark.parametrize(
    ("body", "expected_body"),
    [
        ("Écrivez à jean.dupont@example.com", "Écrivez à [EMAIL_1]"),
        ("Appelez le 06 12 34 56 78", "Appelez le [PHONE_1]"),
        ("Appelez le +33 6 12 34 56 78", "Appelez le [PHONE_1]"),
        ("IBAN FR76 3000 6000 0112 3456 7890 189 merci", "IBAN [IBAN_1] merci"),
    ],
)
async def test_personal_data_is_replaced_by_a_placeholder(
    body: str, expected_body: str
) -> None:
    assert await redact_body(body) == expected_body


async def test_a_text_without_personal_data_is_unchanged() -> None:
    assert await redact_body("Ma commande 42 n'est pas arrivée") == (
        "Ma commande 42 n'est pas arrivée"
    )


async def test_the_same_value_keeps_the_same_placeholder_in_subject_and_body() -> None:
    redaction = await RegexPersonalDataRedactor().redact(
        CustomerMessage(
            subject="Contact jean@example.com",
            body="Réponse à jean@example.com, copie à marie@example.com",
        )
    )

    assert redaction.redacted_message == RedactedMessage(
        subject="Contact [EMAIL_1]",
        body="Réponse à [EMAIL_1], copie à [EMAIL_2]",
    )
    assert redaction.replacements == (
        Replacement(placeholder="[EMAIL_1]", original_value="jean@example.com"),
        Replacement(placeholder="[EMAIL_2]", original_value="marie@example.com"),
    )
