import uuid
from app.checks.base import CISCheck
from app.storage.models import CISResult, S3Bucket


class S3PublicAccessCheck(CISCheck):
    """CIS 2.1.1 — Ensure no S3 buckets allow public access."""

    check_id = "CIS-2.1.1"
    title = "Ensure no S3 buckets allow public access"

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
            status = "FAIL" if bucket.is_public else "PASS"
            evidence = (
                f"Bucket '{bucket.name}' is publicly accessible via ACL or bucket policy."
                if bucket.is_public
                else f"Bucket '{bucket.name}' has no public access."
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
