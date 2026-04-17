import pytest
from exceptions import (
    ResourceNotFoundException,
    ValidationException,
    CircuitBreakerOpenException,
    TimeoutException,
    RateLimitException,
)
from resilience import RateLimiter, HealthCheck, BulkheadPattern, Timeout
import time


class TestCustomExceptions:
    def test_resource_not_found(self):
        """Test ResourceNotFoundException."""
        exc = ResourceNotFoundException("Patient", 123)
        assert exc.code == "RESOURCE_NOT_FOUND"
        assert "Patient" in exc.message
        assert exc.status_code == 404

    def test_validation_exception(self):
        """Test ValidationException."""
        exc = ValidationException("Invalid age")
        assert exc.code == "VALIDATION_ERROR"
        assert exc.status_code == 422

    def test_circuit_breaker_exception(self):
        """Test CircuitBreakerOpenException."""
        exc = CircuitBreakerOpenException("Telegram")
        assert exc.code == "CIRCUIT_BREAKER_OPEN"
        assert "circuit breaker" in exc.message.lower()

    def test_timeout_exception(self):
        """Test TimeoutException."""
        exc = TimeoutException("Database query", 30)
        assert exc.code == "TIMEOUT_ERROR"
        assert "30" in exc.message

    def test_rate_limit_exception(self):
        """Test RateLimitException."""
        exc = RateLimitException(5)
        assert exc.code == "RATE_LIMIT_EXCEEDED"
        assert exc.status_code == 429


class TestRateLimiter:
    def test_rate_limiter_allow(self):
        """Test rate limiter allows requests within limit."""
        limiter = RateLimiter(rate=5, per_seconds=60)

        # Should allow first 5 requests
        for _ in range(5):
            assert limiter.allow() is True

        # Should deny 6th request
        assert limiter.allow() is False

    def test_rate_limiter_recovery(self):
        """Test rate limiter recovers over time."""
        limiter = RateLimiter(rate=1, per_seconds=1)

        # Use up the token
        assert limiter.allow() is True
        assert limiter.allow() is False

        # Wait and try again
        time.sleep(1.1)
        assert limiter.allow() is True

    def test_rate_limiter_get_retry_after(self):
        """Test getting retry-after time."""
        limiter = RateLimiter(rate=2, per_seconds=60)

        # Use up tokens
        limiter.allow()
        limiter.allow()

        # Should indicate retry needed
        retry_after = limiter.get_retry_after()
        assert retry_after > 0


class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_health_check_success(self):
        """Test successful health check."""
        health = HealthCheck("Test Service")

        result = await health.check(lambda: True)
        assert result is True
        assert health.is_healthy()
        assert health.consecutive_failures == 0

    @pytest.mark.asyncio
    async def test_health_check_failure(self):
        """Test failed health check."""
        health = HealthCheck("Test Service")

        result = await health.check(lambda: False)
        assert result is False
        assert health.consecutive_failures == 1

    @pytest.mark.asyncio
    async def test_health_check_unhealthy_after_failures(self):
        """Test service marked unhealthy after max failures."""
        health = HealthCheck("Test Service")
        health.max_failures = 2

        await health.check(lambda: False)
        assert health.is_healthy()

        await health.check(lambda: False)
        assert not health.is_healthy()

    def test_health_check_reset(self):
        """Test health check reset."""
        health = HealthCheck("Test Service")
        health.healthy = False
        health.consecutive_failures = 5

        health.reset()
        assert health.is_healthy()
        assert health.consecutive_failures == 0


class TestTimeout:
    def test_timeout_not_exceeded(self):
        """Test timeout context when not exceeded."""
        with Timeout(2, "Quick operation") as timeout:
            time.sleep(0.5)
            timeout.check()  # Should not raise

    def test_timeout_exceeded(self):
        """Test timeout context when exceeded."""
        with pytest.raises(TimeoutException):
            with Timeout(1, "Slow operation") as timeout:
                time.sleep(1.5)
                timeout.check()


class TestBulkheadPattern:
    def test_bulkhead_allows_up_to_limit(self):
        """Test bulkhead pattern up to max concurrent."""
        bulkhead = BulkheadPattern(max_concurrent=2)

        assert bulkhead.acquire()
        assert bulkhead.acquire()
        assert not bulkhead.acquire()

    def test_bulkhead_context_manager(self):
        """Test bulkhead pattern as context manager."""
        bulkhead = BulkheadPattern(max_concurrent=1)

        with bulkhead:
            assert bulkhead.current_count == 1
            assert not bulkhead.acquire()

        assert bulkhead.current_count == 0
        assert bulkhead.acquire()

    def test_bulkhead_release(self):
        """Test bulkhead pattern release."""
        bulkhead = BulkheadPattern(max_concurrent=1)

        bulkhead.acquire()
        assert not bulkhead.acquire()

        bulkhead.release()
        assert bulkhead.acquire()
