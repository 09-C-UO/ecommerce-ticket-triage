from triage.shared_kernel.identifiers import TenantId, TicketId


class NoRuleMatched(Exception):
    """A policy always ends with a catch-all rule, checked when it is compiled."""

    def __init__(self, tenant_id: TenantId, policy_version: int) -> None:
        super().__init__(
            f"No rule matched in version {policy_version} "
            f"of the policy of tenant {tenant_id.value}"
        )


class QualificationAlreadyDecided(Exception):
    """A qualification is immutable once decided: one decision per ticket."""

    def __init__(self, ticket_id: TicketId) -> None:
        super().__init__(f"The qualification of ticket {ticket_id.value} is decided")


class QuestionNameIsNotUnique(Exception):
    """Rules read an answer by its name alone, whatever its type (ADR 0020)."""

    def __init__(self, question_name: str) -> None:
        super().__init__(f"Two questions are named {question_name!r}")


class TenantHasNoActivePolicy(Exception):
    """A tenant is given an active policy before its first ticket is qualified."""

    def __init__(self, tenant_id: TenantId) -> None:
        super().__init__(f"Tenant {tenant_id.value} has no active policy")
