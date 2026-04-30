from fastapi import APIRouter, Depends, HTTPException
from app.storage.dynamodb import DynamoDBRepository
from app.storage.models import EC2Instance


def get_repo() -> DynamoDBRepository:
    return DynamoDBRepository()


router = APIRouter(prefix="/instances", tags=["instances"])


@router.get("", response_model=list[EC2Instance], summary="List EC2 instances")
def list_instances(
    scan_id: str | None = None,
    repo: DynamoDBRepository = Depends(get_repo),
):
    """
    Return all EC2 instances discovered in the specified scan.
    If scan_id is omitted, the latest scan is used.
    """
    resolved = scan_id or repo.get_latest_scan_id()
    if not resolved:
        raise HTTPException(status_code=404, detail="No scans found. Run a scan first.")
    return repo.get_instances(resolved)
