from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RedactedMessage:
    subject: str
    body: str
