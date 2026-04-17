import logging
from fastapi import APIRouter
from prometheus_client import generate_latest
from fastapi.responses import Response
from metrics import registry

router = APIRouter(prefix="/metrics", tags=["metrics"])
logger = logging.getLogger(__name__)


@router.get("/prometheus")
async def prometheus_metrics():
    """Export metrics in Prometheus format."""
    return Response(
        content=generate_latest(registry),
        media_type="text/plain; charset=utf-8",
    )
