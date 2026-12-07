from triage.shared_kernel.identifiers import TenantId


class NoRuleMatched(Exception):
    """An active policy always ends with a catch-all rule, checked at activation."""

    def __init__(self, tenant_id: TenantId, policy_version: int) -> None:
        super().__init__(
            f"No rule matched in version {policy_version} "
            f"of the policy of tenant {tenant_id.value}"
        )
