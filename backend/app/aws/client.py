import boto3
from app.config import settings


def get_client(service: str, region: str | None = None):
    """Return a boto3 client. Routes to LocalStack if AWS_ENDPOINT_URL is set."""
    kwargs: dict = {
        "region_name": region or settings.aws_default_region,
        "aws_access_key_id": settings.aws_access_key_id,
        "aws_secret_access_key": settings.aws_secret_access_key,
    }
    if settings.aws_endpoint_url:
        kwargs["endpoint_url"] = settings.aws_endpoint_url
    return boto3.client(service, **kwargs)


def get_resource(service: str, region: str | None = None):
    """Return a boto3 resource. Routes to LocalStack if AWS_ENDPOINT_URL is set."""
    kwargs: dict = {
        "region_name": region or settings.aws_default_region,
        "aws_access_key_id": settings.aws_access_key_id,
        "aws_secret_access_key": settings.aws_secret_access_key,
    }
    if settings.aws_endpoint_url:
        kwargs["endpoint_url"] = settings.aws_endpoint_url
    return boto3.resource(service, **kwargs)
