import logging
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key

from app.config import settings
from app.storage.models import EC2Instance, S3Bucket, CISResult, ScanMeta, ScanSummary

logger = logging.getLogger(__name__)


def _dynamo_resource():
    kwargs: dict = {
        "region_name": settings.aws_default_region,
        "aws_access_key_id": settings.aws_access_key_id,
        "aws_secret_access_key": settings.aws_secret_access_key,
    }
    if settings.aws_endpoint_url:
        kwargs["endpoint_url"] = settings.aws_endpoint_url
    return boto3.resource("dynamodb", **kwargs)


class DynamoDBRepository:
    def __init__(self):
        self.db = _dynamo_resource()
        self.prefix = settings.dynamodb_table_prefix

    def _table(self, name: str):
        return self.db.Table(f"{self.prefix}-{name}")

    # ─────────────────────────────────────────
    # Table bootstrap
    # ─────────────────────────────────────────
    def create_tables_if_not_exist(self):
        existing = {t.name for t in self.db.tables.all()}

        table_defs = [
            {
                "TableName": f"{self.prefix}-scans",
                "KeySchema": [{"AttributeName": "scan_id", "KeyType": "HASH"}],
                "AttributeDefinitions": [{"AttributeName": "scan_id", "AttributeType": "S"}],
                "BillingMode": "PAY_PER_REQUEST",
            },
            {
                "TableName": f"{self.prefix}-ec2-instances",
                "KeySchema": [
                    {"AttributeName": "scan_id", "KeyType": "HASH"},
                    {"AttributeName": "instance_id", "KeyType": "RANGE"},
                ],
                "AttributeDefinitions": [
                    {"AttributeName": "scan_id", "AttributeType": "S"},
                    {"AttributeName": "instance_id", "AttributeType": "S"},
                ],
                "BillingMode": "PAY_PER_REQUEST",
            },
            {
                "TableName": f"{self.prefix}-s3-buckets",
                "KeySchema": [
                    {"AttributeName": "scan_id", "KeyType": "HASH"},
                    {"AttributeName": "bucket_name", "KeyType": "RANGE"},
                ],
                "AttributeDefinitions": [
                    {"AttributeName": "scan_id", "AttributeType": "S"},
                    {"AttributeName": "bucket_name", "AttributeType": "S"},
                ],
                "BillingMode": "PAY_PER_REQUEST",
            },
            {
                "TableName": f"{self.prefix}-cis-results",
                "KeySchema": [
                    {"AttributeName": "scan_id", "KeyType": "HASH"},
                    {"AttributeName": "result_id", "KeyType": "RANGE"},
                ],
                "AttributeDefinitions": [
                    {"AttributeName": "scan_id", "AttributeType": "S"},
                    {"AttributeName": "result_id", "AttributeType": "S"},
                ],
                "BillingMode": "PAY_PER_REQUEST",
            },
        ]

        for defn in table_defs:
            if defn["TableName"] not in existing:
                self.db.create_table(**defn)
                logger.info(f"Created DynamoDB table: {defn['TableName']}")

    # ─────────────────────────────────────────
    # Write helpers
    # ─────────────────────────────────────────
    def save_scan_meta(self, meta: ScanMeta):
        self._table("scans").put_item(
            Item={
                "scan_id": meta.scan_id,
                "timestamp": meta.timestamp.isoformat(),
                "instance_count": meta.instance_count,
                "bucket_count": meta.bucket_count,
                "checks_passed": meta.checks_passed,
                "checks_failed": meta.checks_failed,
                "checks_total": meta.checks_total,
            }
        )

    def save_instances(self, scan_id: str, instances: list[EC2Instance]):
        table = self._table("ec2-instances")
        with table.batch_writer() as batch:
            for inst in instances:
                batch.put_item(
                    Item={
                        "scan_id": scan_id,
                        "instance_id": inst.instance_id,
                        "instance_type": inst.instance_type,
                        "region": inst.region,
                        "public_ip": inst.public_ip or "",
                        "state": inst.state,
                        "security_groups": [sg.model_dump() for sg in inst.security_groups],
                    }
                )

    def save_buckets(self, scan_id: str, buckets: list[S3Bucket]):
        table = self._table("s3-buckets")
        with table.batch_writer() as batch:
            for b in buckets:
                batch.put_item(
                    Item={
                        "scan_id": scan_id,
                        "bucket_name": b.name,
                        "region": b.region,
                        "encryption": b.encryption,
                        "is_public": b.is_public,
                    }
                )

    def save_cis_results(self, scan_id: str, results: list[CISResult]):
        table = self._table("cis-results")
        with table.batch_writer() as batch:
            for r in results:
                batch.put_item(
                    Item={
                        "scan_id": scan_id,
                        "result_id": r.result_id,
                        "check_id": r.check_id,
                        "title": r.title,
                        "status": r.status,
                        "evidence": r.evidence,
                        "resource_id": r.resource_id or "",
                        "timestamp": r.timestamp.isoformat(),
                    }
                )

    # ─────────────────────────────────────────
    # Read helpers
    # ─────────────────────────────────────────
    def list_scans(self) -> list[ScanMeta]:
        response = self._table("scans").scan()
        items = response.get("Items", [])
        scans = [
            ScanMeta(
                scan_id=i["scan_id"],
                timestamp=datetime.fromisoformat(i["timestamp"]),
                instance_count=int(i.get("instance_count", 0)),
                bucket_count=int(i.get("bucket_count", 0)),
                checks_passed=int(i.get("checks_passed", 0)),
                checks_failed=int(i.get("checks_failed", 0)),
                checks_total=int(i.get("checks_total", 0)),
            )
            for i in items
        ]
        return sorted(scans, key=lambda s: s.timestamp, reverse=True)

    def get_latest_scan_id(self) -> str | None:
        scans = self.list_scans()
        return scans[0].scan_id if scans else None

    def get_instances(self, scan_id: str) -> list[EC2Instance]:
        resp = self._table("ec2-instances").query(
            KeyConditionExpression=Key("scan_id").eq(scan_id)
        )
        return [
            EC2Instance(
                instance_id=i["instance_id"],
                instance_type=i["instance_type"],
                region=i["region"],
                public_ip=i.get("public_ip") or None,
                state=i["state"],
                security_groups=i.get("security_groups", []),
                scan_id=scan_id,
            )
            for i in resp.get("Items", [])
        ]

    def get_buckets(self, scan_id: str) -> list[S3Bucket]:
        resp = self._table("s3-buckets").query(
            KeyConditionExpression=Key("scan_id").eq(scan_id)
        )
        return [
            S3Bucket(
                name=i["bucket_name"],
                region=i["region"],
                encryption=i["encryption"],
                is_public=bool(i.get("is_public", False)),
                scan_id=scan_id,
            )
            for i in resp.get("Items", [])
        ]

    def get_cis_results(self, scan_id: str) -> list[CISResult]:
        resp = self._table("cis-results").query(
            KeyConditionExpression=Key("scan_id").eq(scan_id)
        )
        return [
            CISResult(
                result_id=i["result_id"],
                check_id=i["check_id"],
                title=i["title"],
                status=i["status"],
                evidence=i["evidence"],
                resource_id=i.get("resource_id") or None,
                scan_id=scan_id,
                timestamp=datetime.fromisoformat(i["timestamp"]),
            )
            for i in resp.get("Items", [])
        ]
