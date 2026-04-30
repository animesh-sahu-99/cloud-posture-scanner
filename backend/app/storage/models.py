from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class SecurityGroup(BaseModel):
    id: str
    name: str


class EC2Instance(BaseModel):
    instance_id: str
    instance_type: str
    region: str
    public_ip: str | None = None
    state: str
    security_groups: list[SecurityGroup] = []
    scan_id: str | None = None


class S3Bucket(BaseModel):
    name: str
    region: str
    encryption: str  # "AES256" | "aws:kms" | "None"
    is_public: bool
    scan_id: str | None = None


class CISResult(BaseModel):
    result_id: str
    check_id: str
    title: str
    status: Literal["PASS", "FAIL", "ERROR"]
    evidence: str
    resource_id: str | None = None
    scan_id: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ScanMeta(BaseModel):
    scan_id: str
    timestamp: datetime
    instance_count: int = 0
    bucket_count: int = 0
    checks_passed: int = 0
    checks_failed: int = 0
    checks_total: int = 0


class ScanSummary(BaseModel):
    scan_id: str
    timestamp: datetime
    instance_count: int
    bucket_count: int
    checks_passed: int
    checks_failed: int
    checks_total: int
