from enum import StrEnum


class TriageDecision(StrEnum):
    AUTO_REPLY = "auto_reply"
    DRAFT_FOR_REVIEW = "draft_for_review"
    ESCALATE = "escalate"
