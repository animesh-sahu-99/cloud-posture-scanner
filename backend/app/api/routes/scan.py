from fastapi import APIRouter, Depends, HTTPException
from app.storage.dynamodb import DynamoDBRepository
from app.storage.models import ScanSummary
from app.scanner.engine import ScannerEngine


def get_repo() -> DynamoDBRepository:
    return DynamoDBRepository()


router = APIRouter(prefix="/scan", tags=["scan"])


@router.post("", response_model=ScanSummary, summary="Trigger a posture scan")
def trigger_scan(repo: DynamoDBRepository = Depends(get_repo)):
    """
    Run a full posture scan:
    - Discovers EC2 instances and S3 buckets
    - Executes all 7 CIS AWS Benchmark checks
    - Stores results in DynamoDB
    - Returns a scan summary with a unique scan_id
    """
    engine = ScannerEngine(repo)
    return engine.run_scan()
