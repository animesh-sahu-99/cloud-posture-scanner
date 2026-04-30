import uuid
import logging
from app.checks.base import CISCheck
from app.storage.models import CISResult
from app.aws.client import get_client

logger = logging.getLogger(__name__)


class CloudTrailEnabledCheck(CISCheck):
    """CIS 3.1 — Ensure CloudTrail is enabled in all regions."""

    check_id = "CIS-3.1"
    title = "Ensure CloudTrail is enabled in all regions"

    def run(self) -> list[CISResult]:
        try:
            client = get_client("cloudtrail")
            response = client.describe_trails(includeShadowTrails=False)
            trails = response.get("trailList", [])

            multi_region_trails = [t for t in trails if t.get("IsMultiRegionTrail", False)]

            if multi_region_trails:
                names = ", ".join(t["Name"] for t in multi_region_trails)
                return [
                    CISResult(
                        result_id=str(uuid.uuid4()),
                        check_id=self.check_id,
                        title=self.title,
                        status="PASS",
                        evidence=f"Multi-region CloudTrail trail(s) found: {names}.",
                    )
                ]
            elif trails:
                names = ", ".join(t["Name"] for t in trails)
                return [
                    CISResult(
                        result_id=str(uuid.uuid4()),
                        check_id=self.check_id,
                        title=self.title,
                        status="FAIL",
                        evidence=f"CloudTrail exists ({names}) but is NOT multi-region. All regions may not be covered.",
                    )
                ]
            else:
                return [
                    CISResult(
                        result_id=str(uuid.uuid4()),
                        check_id=self.check_id,
                        title=self.title,
                        status="FAIL",
                        evidence="No CloudTrail trails found. Audit logging is disabled.",
                    )
                ]
        except Exception as e:
            logger.error(f"CloudTrail check failed: {e}")
            return [
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="ERROR",
                    evidence=f"Could not evaluate CloudTrail: {e}",
                )
            ]
