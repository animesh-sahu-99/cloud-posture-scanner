import logging
from app.aws.client import get_client
from app.storage.models import EC2Instance, SecurityGroup

logger = logging.getLogger(__name__)


def discover_instances(region: str = "us-east-1") -> list[EC2Instance]:
    """Discover all EC2 instances in the given region."""
    client = get_client("ec2", region)
    instances: list[EC2Instance] = []

    try:
        paginator = client.get_paginator("describe_instances")
        for page in paginator.paginate():
            for reservation in page.get("Reservations", []):
                for inst in reservation.get("Instances", []):
                    sgs = [
                        SecurityGroup(
                            id=sg.get("GroupId", ""),
                            name=sg.get("GroupName", ""),
                        )
                        for sg in inst.get("SecurityGroups", [])
                    ]
                    instances.append(
                        EC2Instance(
                            instance_id=inst["InstanceId"],
                            instance_type=inst.get("InstanceType", "unknown"),
                            region=region,
                            public_ip=inst.get("PublicIpAddress"),
                            state=inst.get("State", {}).get("Name", "unknown"),
                            security_groups=sgs,
                        )
                    )
    except Exception as e:
        logger.error(f"EC2 discovery failed in {region}: {e}")

    return instances
