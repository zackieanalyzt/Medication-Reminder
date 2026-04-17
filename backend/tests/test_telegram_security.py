import pytest
import hmac
import hashlib
import json
from services.telegram import TelegramService


class TestTelegramSecurity:
    def test_validate_webhook_signature_valid(self):
        """Test webhook signature validation with valid signature."""
        service = TelegramService()
        body = json.dumps({"test": "data"})
        signature = hmac.new(
            service.webhook_secret.encode(),
            body.encode(),
            hashlib.sha256,
        ).hexdigest()

        assert service.validate_webhook_signature(body, signature)

    def test_validate_webhook_signature_invalid(self):
        """Test webhook signature validation with invalid signature."""
        service = TelegramService()
        body = json.dumps({"test": "data"})
        invalid_signature = "invalid_signature_12345"

        assert not service.validate_webhook_signature(body, invalid_signature)

    def test_validate_webhook_signature_tampered_body(self):
        """Test webhook signature validation with tampered body."""
        service = TelegramService()
        body = json.dumps({"test": "data"})
        signature = hmac.new(
            service.webhook_secret.encode(),
            body.encode(),
            hashlib.sha256,
        ).hexdigest()

        tampered_body = json.dumps({"test": "tampered"})
        assert not service.validate_webhook_signature(tampered_body, signature)

    def test_circuit_breaker_opens_after_failures(self):
        """Test circuit breaker opens after threshold failures."""
        from services.telegram import TelegramCircuitBreaker

        breaker = TelegramCircuitBreaker(failure_threshold=3)

        assert breaker.can_attempt()
        breaker.record_failure()
        assert breaker.can_attempt()
        breaker.record_failure()
        assert breaker.can_attempt()
        breaker.record_failure()
        assert not breaker.can_attempt()

    def test_circuit_breaker_resets_on_success(self):
        """Test circuit breaker resets on success."""
        from services.telegram import TelegramCircuitBreaker

        breaker = TelegramCircuitBreaker(failure_threshold=2)

        breaker.record_failure()
        breaker.record_failure()
        assert not breaker.can_attempt()

        breaker.record_success()
        assert breaker.can_attempt()
        assert breaker.failure_count == 0
