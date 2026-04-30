from fastapi import APIRouter, Depends
from app.storage.dynamodb import DynamoDBRepository
from app.storage.models import ScanMeta


def get_repo() -> DynamoDBRepository:
    return DynamoDBRepository()


router = APIRouter(prefix="/scans", tags=["scans"])


@router.get("", response_model=list[ScanMeta], summary="List all past scans")
def list_scans(repo: DynamoDBRepository = Depends(get_repo)):
    """
    Return all past scan metadata sorted by timestamp (newest first).
    Use the scan_id from each entry as a query param on other endpoints.
    """
    return repo.list_scans()
