import logging
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from metrics import MetricsRecorder

logger = logging.getLogger(__name__)


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware to record HTTP metrics."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.time()

        # Skip metrics for metrics endpoint itself
        if "/metrics" in request.url.path:
            return await call_next(request)

        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(f"Request failed: {str(e)}")
            raise

        # Record metrics
        duration = time.time() - start_time
        endpoint = request.url.path.split("?")[0]  # Remove query params

        MetricsRecorder.record_request(
            method=request.method,
            endpoint=endpoint,
            status=response.status_code,
            duration=duration,
        )

        return response
