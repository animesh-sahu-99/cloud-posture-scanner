from fastapi import APIRouter
from app.api.routes import scan, instances, buckets, cis_results, scans

api_router = APIRouter()
api_router.include_router(scan.router)
api_router.include_router(instances.router)
api_router.include_router(buckets.router)
api_router.include_router(cis_results.router)
api_router.include_router(scans.router)
