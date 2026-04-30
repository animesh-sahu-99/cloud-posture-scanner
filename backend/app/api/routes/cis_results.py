from fastapi import APIRouter, Depends, HTTPException
from app.storage.dynamodb import DynamoDBRepository
from app.storage.models import CISResult


def get_repo() -> DynamoDBRepository:
    return DynamoDBRepository()


router = APIRouter(prefix="/cis-results", tags=["cis-results"])


@router.get("", response_model=list[CISResult], summary="List CIS check results")
def list_cis_results(
    scan_id: str | None = None,
    repo: DynamoDBRepository = Depends(get_repo),
):
    """
    Return all CIS AWS Benchmark check results for the specified scan.
    If scan_id is omitted, the latest scan is used.

    Each result includes: check_id, title, status (PASS/FAIL/ERROR), and evidence.
    """
    resolved = scan_id or repo.get_latest_scan_id()
    if not resolved:
        raise HTTPException(status_code=404, detail="No scans found. Run a scan first.")
    return repo.get_cis_results(resolved)
