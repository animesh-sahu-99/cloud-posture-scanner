import uuid
import logging
from app.checks.base import CISCheck
from app.storage.models import CISResult
from app.aws.client import get_client

logger = logging.getLogger(__name__)

SENSITIVE_PORTS = {22: "SSH", 3389: "RDP"}


class SecurityGroupOpenPortsCheck(CISCheck):
    """CIS 5.2 — Ensure no security groups allow unrestricted access on SSH/RDP."""

    check_id = "CIS-5.2"
    title = "Ensure no security groups allow 0.0.0.0/0 ingress on SSH (22) or RDP (3389)"

    def run(self) -> list[CISResult]:
        client = get_client("ec2")
        results = []

        try:
            paginator = client.get_paginator("describe_security_groups")
            for page in paginator.paginate():
                for sg in page.get("SecurityGroups", []):
                    sg_id = sg["GroupId"]
                    sg_name = sg.get("GroupName", sg_id)
                    violations = []

                    for rule in sg.get("IpPermissions", []):
                        from_port = rule.get("FromPort", 0)
                        to_port = rule.get("ToPort", 65535)

                        for port, protocol_name in SENSITIVE_PORTS.items():
                            if from_port <= port <= to_port:
                                # Check IPv4
                                for ip_range in rule.get("IpRanges", []):
                                    if ip_range.get("CidrIp") == "0.0.0.0/0":
                                        violations.append(f"{protocol_name} (port {port}) open to 0.0.0.0/0")
                                # Check IPv6
                                for ip_range in rule.get("Ipv6Ranges", []):
                                    if ip_range.get("CidrIpv6") == "::/0":
                                        violations.append(f"{protocol_name} (port {port}) open to ::/0")

                    if violations:
                        evidence = f"Security group '{sg_name}' ({sg_id}) violations: {'; '.join(violations)}."
                        status = "FAIL"
                    else:
                        evidence = f"Security group '{sg_name}' ({sg_id}) has no open SSH/RDP rules."
                        status = "PASS"

                    results.append(
                        CISResult(
                            result_id=str(uuid.uuid4()),
                            check_id=self.check_id,
                            title=self.title,
                            status=status,
                            evidence=evidence,
                            resource_id=sg_id,
                        )
                    )
        except Exception as e:
            logger.error(f"Security group check failed: {e}")
            results.append(
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="ERROR",
                    evidence=f"Could not evaluate security groups: {e}",
                )
            )

        if not results:
            results.append(
                CISResult(
                    result_id=str(uuid.uuid4()),
                    check_id=self.check_id,
                    title=self.title,
                    status="PASS",
                    evidence="No security groups found.",
                )
            )

        return results
