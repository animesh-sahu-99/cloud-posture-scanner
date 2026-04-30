import uuid
from app.checks.base import CISCheck
from app.storage.models import CISResult
from app.aws import iam


class IAMPasswordPolicyCheck(CISCheck):
    """CIS 1.8 — Ensure IAM password policy requires strong configuration."""

    check_id = "CIS-1.8"
    title = "Ensure IAM password policy is configured with strong requirements"

    REQUIRED = {
        "MinimumPasswordLength": (14, "Minimum password length >= 14"),
        "RequireSymbols": (True, "Requires symbols"),
        "RequireNumbers": (True, "Requires numbers"),
        "RequireUppercaseCharacters": (True, "Requires uppercase"),
        "RequireLowercaseCharacters": (True, "Requires lowercase"),
        "MaxPasswordAge": (90, "Max password age <= 90 days"),
    }

    def run(self) -> list[CISResult]:
        policy = iam.get_password_policy()

        if policy is None:
            return [
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="FAIL",
                    evidence="No IAM password policy is configured for this account.",
                )
            ]

        failures = []
        for field, (required_val, label) in self.REQUIRED.items():
            actual = policy.get(field)
            if isinstance(required_val, bool):
                if actual is not True:
                    failures.append(f"{label}: not enforced")
            elif field == "MaxPasswordAge":
                if actual is None or actual > required_val:
                    failures.append(f"{label}: current={actual}")
            else:
                if actual is None or actual < required_val:
                    failures.append(f"{label}: current={actual}")

        if failures:
            return [
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="FAIL",
                    evidence="Password policy weaknesses: " + "; ".join(failures),
                )
            ]

        return [
            CISResult(
                result_id=str(uuid.uuid4()),
                check_id=self.check_id,
                title=self.title,
                status="PASS",
                evidence="IAM password policy meets all CIS requirements.",
            )
        ]
