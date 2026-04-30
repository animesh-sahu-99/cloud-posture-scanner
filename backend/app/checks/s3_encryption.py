import uuid
from app.checks.base import CISCheck
from app.storage.models import CISResult, S3Bucket


class S3EncryptionCheck(CISCheck):
    """CIS 2.1.2 — Ensure all S3 buckets have server-side encryption enabled."""

    check_id = "CIS-2.1.2"
    title = "Ensure all S3 buckets have server-side encryption enabled"

    def __init__(self, buckets: list[S3Bucket]):
        self.buckets = buckets

    def run(self) -> list[CISResult]:
        if not self.buckets:
            return [
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="PASS",
                    evidence="No S3 buckets found in account.",
                )
            ]

        results = []
        for bucket in self.buckets:
            encrypted = bucket.encryption not in ("None", "", None)
            status = "PASS" if encrypted else "FAIL"
            evidence = (
                f"Bucket '{bucket.name}' is encrypted with {bucket.encryption}."
                if encrypted
                else f"Bucket '{bucket.name}' has no server-side encryption configured."
            )
            results.append(
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status=status,
                    evidence=evidence,
                    resource_id=bucket.name,
                )
            )
        return results
