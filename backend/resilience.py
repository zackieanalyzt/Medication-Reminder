import logging
import inspect
import time
from functools import wraps
from tenacity import retry, stop_after_attempt, wait_exponential
from datetime import datetime

logger = logging.getLogger(__name__)


class RetryConfig:
    """Configuration for retry behavior."""
    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: int = 1,
        max_delay: int = 60,
        exponential_base: float = 2,
    ):
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base


def with_retry(config: RetryConfig = None):
    """Decorator for automatic retries with exponential backoff."""
    if config is None:
        config = RetryConfig()

    def decorator(func):
        @retry(
            stop=stop_after_attempt(config.max_attempts),
            wait=wait_exponential(
                multiplier=config.initial_delay,
                min=config.initial_delay,
                max=config.max_delay,
            ),
        )
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            return await func(*args, **kwargs)

        @retry(
            stop=stop_after_attempt(config.max_attempts),
            wait=wait_exponential(
                multiplier=config.initial_delay,
                min=config.initial_delay,
                max=config.max_delay,
            ),
        )
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        if hasattr(func, "__call__"):
            import inspect
            if inspect.iscoroutinefunction(func):
                return async_wrapper
        return sync_wrapper

    return decorator


class Timeout:
    """Context manager for operation timeouts."""
    def __init__(self, seconds: int, operation: str = "Operation"):
        self.seconds = seconds
        self.operation = operation
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        if elapsed > self.seconds:
            from exceptions import TimeoutException
            raise TimeoutException(self.operation, self.seconds)

    def check(self):
        """Check if timeout has been exceeded."""
        if time.time() - self.start_time > self.seconds:
            from exceptions import TimeoutException
            raise TimeoutException(self.operation, self.seconds)


class RateLimiter:
    """Simple token bucket rate limiter."""
    def __init__(self, rate: int, per_seconds: int = 60):
        self.rate = rate
        self.per_seconds = per_seconds
        self.tokens = rate
        self.last_update = time.time()

    def allow(self) -> bool:
        """Check if operation is allowed."""
        now = time.time()
        elapsed = now - self.last_update

        self.tokens = min(
            self.rate,
            self.tokens + elapsed * (self.rate / self.per_seconds),
        )
        self.last_update = now

        if self.tokens >= 1:
            self.tokens -= 1
            return True

        return False

    def get_retry_after(self) -> int:
        """Get seconds to wait before next allowed operation."""
        if self.tokens >= 1:
            return 0
        return int((1 - self.tokens) * (self.per_seconds / self.rate)) + 1


class HealthCheck:
    """Simple health check with exponential backoff recovery."""
    def __init__(self, name: str, check_interval: int = 5):
        self.name = name
        self.check_interval = check_interval
        self.healthy = True
        self.last_check = None
        self.consecutive_failures = 0
        self.max_failures = 3

    async def check(self, async_fn) -> bool:
        """Run health check."""
        try:
            result = async_fn() if callable(async_fn) else async_fn
            if inspect.isawaitable(result):
                result = await result
            if result:
                self.healthy = True
                self.consecutive_failures = 0
                self.last_check = datetime.utcnow()
                logger.info(f"Health check passed: {self.name}")
                return True
            else:
                return await self._record_failure()
        except Exception as e:
            logger.error(f"Health check failed: {self.name} - {str(e)}")
            return await self._record_failure()

    async def _record_failure(self) -> bool:
        """Record failure and update health status."""
        self.consecutive_failures += 1
        self.last_check = datetime.utcnow()

        if self.consecutive_failures >= self.max_failures:
            self.healthy = False
            logger.warning(f"Service unhealthy: {self.name}")

        return False

    def is_healthy(self) -> bool:
        """Check if service is considered healthy."""
        return self.healthy

    def reset(self):
        """Reset health status."""
        self.healthy = True
        self.consecutive_failures = 0


class BulkheadPattern:
    """Bulkhead pattern to limit concurrent operations."""
    def __init__(self, max_concurrent: int = 10):
        self.max_concurrent = max_concurrent
        self.current_count = 0
        self.queue = []

    def acquire(self) -> bool:
        """Try to acquire a slot."""
        if self.current_count < self.max_concurrent:
            self.current_count += 1
            return True
        return False

    def release(self):
        """Release a slot."""
        if self.current_count > 0:
            self.current_count -= 1

    def __enter__(self):
        while not self.acquire():
            time.sleep(0.1)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
