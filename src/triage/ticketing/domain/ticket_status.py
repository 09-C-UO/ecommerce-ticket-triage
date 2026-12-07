from enum import StrEnum


class TicketStatus(StrEnum):
    RECEIVED = "RECEIVED"
    QUALIFIED = "QUALIFIED"
    ESCALATED = "ESCALATED"
