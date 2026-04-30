import uuid
import logging
from app.checks.base import CISCheck
from app.storage.models import CISResult
from app.aws.client import get_client

logger = logging.getLogger(__name__)


class EBSEncryptionCheck(CISCheck):
    """CIS 2.2.1 — Ensure EBS volume encryption is enabled by default."""

    check_id = "CIS-2.2.1"
    title = "Ensure EBS volume encryption is enabled by default"

    def run(self) -> list[CISResult]:
        try:
            client = get_client("ec2")
            response = client.get_ebs_encryption_by_default()
            enabled = response.get("EbsEncryptionByDefault", False)

            return [
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="PASS" if enabled else "FAIL",
                    evidence=(
                        "EBS encryption by default is enabled for this region."
                        if enabled
                        else "EBS encryption by default is DISABLED. New EBS volumes will be unencrypted."
                    ),
                )
            ]
        except Exception as e:
            logger.error(f"EBS encryption check failed: {e}")
            return [
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="ERROR",
                    evidence=f"Could not evaluate EBS encryption setting: {e}",
                )
            ]
