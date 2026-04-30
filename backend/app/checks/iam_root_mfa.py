import uuid
from app.checks.base import CISCheck
from app.storage.models import CISResult
from app.aws import iam


class IAMRootMFACheck(CISCheck):
    """CIS 1.5 — Ensure MFA is enabled for the root account."""

    check_id = "CIS-1.5"
    title = "Ensure MFA is enabled for the root account"

    def run(self) -> list[CISResult]:
        summary = iam.get_account_summary()

        # AccountMFAEnabled: 1 = enabled, 0 = disabled
        mfa_enabled = summary.get("AccountMFAEnabled", 0) == 1

        status = "PASS" if mfa_enabled else "FAIL"
        evidence = (
            "Root account has MFA enabled."
            if mfa_enabled
            else "Root account does NOT have MFA enabled. This is a critical risk."
        )

        return [
            CISResult(
                result_id=str(uuid.uuid4()),
                check_id=self.check_id,
                title=self.title,
                status=status,
                evidence=evidence,
                resource_id="root",
            )
        ]
