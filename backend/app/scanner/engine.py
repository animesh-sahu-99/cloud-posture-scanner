import uuid
import logging
from datetime import datetime, timezone

from app.aws.ec2 import discover_instances
from app.aws.s3 import discover_buckets
from app.checks.s3_public import S3PublicAccessCheck
from app.checks.s3_encryption import S3EncryptionCheck
from app.checks.iam_root_mfa import IAMRootMFACheck
from app.checks.cloudtrail import CloudTrailEnabledCheck
from app.checks.sg_open_ports import SecurityGroupOpenPortsCheck
from app.checks.ebs_encryption import EBSEncryptionCheck
from app.checks.iam_password_policy import IAMPasswordPolicyCheck
from app.storage.dynamodb import DynamoDBRepository
from app.storage.models import ScanMeta, ScanSummary

logger = logging.getLogger(__name__)


class ScannerEngine:
    def __init__(self, repo: DynamoDBRepository):
        self.repo = repo

    def run_scan(self) -> ScanSummary:
        scan_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc)
        logger.info(f"Starting scan {scan_id}")

        # ── Discovery ─────────────────────────────
        logger.info("Discovering EC2 instances...")
        instances = discover_instances()

        logger.info("Discovering S3 buckets...")
        buckets = discover_buckets()

        # ── CIS Checks ────────────────────────────
        logger.info("Running CIS checks...")
        all_checks = [
            S3PublicAccessCheck(buckets),
            S3EncryptionCheck(buckets),
            IAMRootMFACheck(),
            CloudTrailEnabledCheck(),
            SecurityGroupOpenPortsCheck(),
            EBSEncryptionCheck(),
            IAMPasswordPolicyCheck(),
        ]

        all_results = []
        for check in all_checks:
            try:
                results = check.run()
                all_results.extend(results)
            except Exception as e:
                logger.error(f"Check {check.check_id} raised an exception: {e}")

        checks_passed = sum(1 for r in all_results if r.status == "PASS")
        checks_failed = sum(1 for r in all_results if r.status == "FAIL")

        # ── Persist to DynamoDB ───────────────────
        logger.info("Persisting results to DynamoDB...")

        meta = ScanMeta(
            scan_id=scan_id,
            timestamp=timestamp,
            instance_count=len(instances),
            bucket_count=len(buckets),
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            checks_total=len(all_results),
        )

        self.repo.save_scan_meta(meta)
        self.repo.save_instances(scan_id, instances)
        self.repo.save_buckets(scan_id, buckets)
        self.repo.save_cis_results(scan_id, all_results)

        logger.info(
            f"Scan {scan_id} complete: {len(instances)} instances, "
            f"{len(buckets)} buckets, {checks_passed}/{len(all_results)} checks passing."
        )

        return ScanSummary(
            scan_id=scan_id,
            timestamp=timestamp,
            instance_count=len(instances),
            bucket_count=len(buckets),
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            checks_total=len(all_results),
        )
