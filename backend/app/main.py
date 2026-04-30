import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config import settings
from app.scanner.engine import ScannerEngine
from app.storage.dynamodb import DynamoDBRepository

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Bootstrap tables and optionally run an initial scan on startup."""
    repo = DynamoDBRepository()

    logger.info("Creating DynamoDB tables if they don't exist...")
    repo.create_tables_if_not_exist()

    if settings.scan_on_startup:
        logger.info("SCAN_ON_STARTUP=true — running initial posture scan...")
        try:
            engine = ScannerEngine(repo)
            summary = engine.run_scan()
            logger.info(
                f"Initial scan complete. scan_id={summary.scan_id} "
                f"checks={summary.checks_passed}/{summary.checks_total} passing"
            )
        except Exception as e:
            logger.error(f"Initial scan failed: {e}")

    yield


app = FastAPI(
    title="Cloud Posture Scanner",
    description=(
        "A lightweight AWS cloud posture tool that discovers EC2/S3 resources, "
        "runs CIS AWS Benchmark checks, and stores results in DynamoDB.\n\n"
        "**LocalStack** is used to simulate AWS locally — no real AWS account needed.\n\n"
        "Trigger a scan with `POST /api/v1/scan`, then query results via the other endpoints."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"], summary="Health check")
def health():
    """Returns service health status."""
    return {"status": "ok", "service": "cloud-posture-scanner"}
