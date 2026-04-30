import logging
from app.aws.client import get_client

logger = logging.getLogger(__name__)


def get_account_summary() -> dict:
    """Return IAM account summary (root MFA, account alias, etc.)."""
    try:
        client = get_client("iam")
        return client.get_account_summary().get("SummaryMap", {})
    except Exception as e:
        logger.warning(f"IAM GetAccountSummary failed: {e}")
        return {}


def get_password_policy() -> dict | None:
    """Return the IAM account password policy, or None if not set."""
    try:
        client = get_client("iam")
        return client.get_account_password_policy().get("PasswordPolicy", {})
    except client.exceptions.NoSuchEntityException:
        return None
    except Exception as e:
        logger.warning(f"IAM GetAccountPasswordPolicy failed: {e}")
        return None


def list_virtual_mfa_devices() -> list[dict]:
    """List virtual MFA devices (used to check root MFA)."""
    try:
        client = get_client("iam")
        resp = client.list_virtual_mfa_devices(AssignmentStatus="Assigned")
        return resp.get("VirtualMFADevices", [])
    except Exception as e:
        logger.warning(f"IAM ListVirtualMFADevices failed: {e}")
        return []
