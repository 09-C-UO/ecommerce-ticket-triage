import re
from collections.abc import Callable

from triage.ticketing.domain.submission import (
    CustomerMessage,
    RedactedMessage,
    Redaction,
    Replacement,
)

# IBAN first: its digits would otherwise be read as a phone number.
PERSONAL_DATA_PATTERNS = (
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b")),
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("PHONE", re.compile(r"(?:\+33 ?|\b0)[1-9](?:[ .-]?\d{2}){4}\b")),
)


class RegexPersonalDataRedactor:
    async def redact(self, original_message: CustomerMessage) -> Redaction:
        masker = _Masker()
        return Redaction(
            redacted_message=RedactedMessage(
                subject=masker.mask(original_message.subject),
                body=masker.mask(original_message.body),
            ),
            replacements=masker.replacements(),
        )


class _Masker:
    """Gives the same placeholder to the same value, in subject and body."""

    def __init__(self) -> None:
        self._placeholders_by_value: dict[str, str] = {}
        self._count_by_kind: dict[str, int] = {}

    def mask(self, text: str) -> str:
        for kind, pattern in PERSONAL_DATA_PATTERNS:
            text = pattern.sub(self._placeholder_for(kind), text)
        return text

    def replacements(self) -> tuple[Replacement, ...]:
        return tuple(
            Replacement(placeholder=placeholder, original_value=value)
            for value, placeholder in self._placeholders_by_value.items()
        )

    def _placeholder_for(self, kind: str) -> Callable[[re.Match[str]], str]:
        def placeholder(match: re.Match[str]) -> str:
            value = match.group()
            if value not in self._placeholders_by_value:
                self._count_by_kind[kind] = self._count_by_kind.get(kind, 0) + 1
                self._placeholders_by_value[value] = (
                    f"[{kind}_{self._count_by_kind[kind]}]"
                )
            return self._placeholders_by_value[value]

        return placeholder
