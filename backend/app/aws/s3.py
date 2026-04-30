import logging
from app.aws.client import get_client
from app.storage.models import S3Bucket

logger = logging.getLogger(__name__)


def _get_region(client, bucket_name: str) -> str:
    try:
        loc = client.get_bucket_location(Bucket=bucket_name)
        return loc.get("LocationConstraint") or "us-east-1"
    except Exception:
        return "us-east-1"


def _get_encryption(client, bucket_name: str) -> str:
    try:
        enc = client.get_bucket_encryption(Bucket=bucket_name)
        rules = enc.get("ServerSideEncryptionConfiguration", {}).get("Rules", [])
        if rules:
            sse = rules[0].get("ApplyServerSideEncryptionByDefault", {})
            return sse.get("SSEAlgorithm", "None")
    except Exception:
        pass
    return "None"


def _is_public(client, bucket_name: str) -> bool:
    # Check bucket policy status
    try:
        status = client.get_bucket_policy_status(Bucket=bucket_name)
        if status.get("PolicyStatus", {}).get("IsPublic", False):
            return True
    except Exception:
        pass

    # Check ACL grants
    try:
        acl = client.get_bucket_acl(Bucket=bucket_name)
        public_uris = {
            "http://acs.amazonaws.com/groups/global/AllUsers",
            "http://acs.amazonaws.com/groups/global/AuthenticatedUsers",
        }
        for grant in acl.get("Grants", []):
            if grant.get("Grantee", {}).get("URI") in public_uris:
                return True
    except Exception:
        pass

    return False


def discover_buckets() -> list[S3Bucket]:
    """Discover all S3 buckets with region, encryption, and public-access status."""
    client = get_client("s3")
    buckets: list[S3Bucket] = []

    try:
        response = client.list_buckets()
        for bucket in response.get("Buckets", []):
            name = bucket["Name"]
            buckets.append(
                S3Bucket(
                    name=name,
                    region=_get_region(client, name),
                    encryption=_get_encryption(client, name),
                    is_public=_is_public(client, name),
                )
            )
    except Exception as e:
        logger.error(f"S3 discovery failed: {e}")

    return buckets
