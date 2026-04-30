from fastapi import APIRouter, Depends, HTTPException
from app.storage.dynamodb import DynamoDBRepository
from app.storage.models import S3Bucket


def get_repo() -> DynamoDBRepository:
    return DynamoDBRepository()


router = APIRouter(prefix="/buckets", tags=["buckets"])


@router.get("", response_model=list[S3Bucket], summary="List S3 buckets")
def list_buckets(
    scan_id: str | None = None,
    repo: DynamoDBRepository = Depends(get_repo),
):
    """
    Return all S3 buckets discovered in the specified scan.
    If scan_id is omitted, the latest scan is used.
    """
    resolved = scan_id or repo.get_latest_scan_id()
    if not resolved:
        raise HTTPException(status_code=404, detail="No scans found. Run a scan first.")
    return repo.get_buckets(resolved)
