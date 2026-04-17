import logging
import hmac
import hashlib
import json
from typing import Optional, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
from config import settings

logger = logging.getLogger(__name__)


class TelegramCircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 300):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.is_open = False

    def record_success(self):
        self.failure_count = 0
        self.is_open = False

    def record_failure(self):
        self.failure_count += 1
        if self.failure_count >= self.failure_threshold:
            self.is_open = True
            self.last_failure_time = __import__('time').time()
            logger.warning(f"Circuit breaker opened after {self.failure_count} failures")

    def can_attempt(self) -> bool:
        if not self.is_open:
            return True

        import time
        if time.time() - self.last_failure_time > self.recovery_timeout:
            self.is_open = False
            self.failure_count = 0
            logger.info("Circuit breaker recovery attempted")
            return True

        return False


class TelegramService:
    def __init__(self):
        self.bot_token = settings.telegram_bot_token
        self.webhook_secret = settings.telegram_webhook_secret
        self.circuit_breaker = TelegramCircuitBreaker()
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    @staticmethod
    def validate_webhook_signature(body: str, signature: str) -> bool:
        expected_signature = hmac.new(
            settings.telegram_webhook_secret.encode(),
            body.encode(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(signature, expected_signature)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Send message via Telegram with retry logic."""
        if not self.circuit_breaker.can_attempt():
            logger.error("Circuit breaker is open, skipping Telegram API call")
            return None

        import aiohttp

        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML",
                }
                if reply_markup:
                    payload["reply_markup"] = reply_markup

                async with session.post(
                    f"{self.base_url}/sendMessage",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        self.circuit_breaker.record_success()
                        result = await resp.json()
                        logger.info(f"Sent Telegram message {result.get('result', {}).get('message_id')}")
                        return result.get("result")
                    else:
                        error_text = await resp.text()
                        logger.error(f"Telegram API error {resp.status}: {error_text}")
                        self.circuit_breaker.record_failure()
                        raise Exception(f"Telegram API error: {resp.status}")

        except Exception as e:
            logger.error(f"Failed to send Telegram message: {str(e)}")
            self.circuit_breaker.record_failure()
            raise

    async def send_media_group(
        self,
        chat_id: int,
        media: list,
    ) -> Optional[Dict[str, Any]]:
        """Send media group via Telegram."""
        if not self.circuit_breaker.can_attempt():
            logger.error("Circuit breaker is open, skipping Telegram API call")
            return None

        import aiohttp

        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "chat_id": chat_id,
                    "media": media,
                }

                async with session.post(
                    f"{self.base_url}/sendMediaGroup",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        self.circuit_breaker.record_success()
                        result = await resp.json()
                        logger.info(f"Sent Telegram media group")
                        return result.get("result")
                    else:
                        error_text = await resp.text()
                        logger.error(f"Telegram API error {resp.status}: {error_text}")
                        self.circuit_breaker.record_failure()
                        raise Exception(f"Telegram API error: {resp.status}")

        except Exception as e:
            logger.error(f"Failed to send Telegram media group: {str(e)}")
            self.circuit_breaker.record_failure()
            raise

    async def edit_message(
        self,
        chat_id: int,
        message_id: int,
        text: str,
    ) -> Optional[Dict[str, Any]]:
        """Edit existing message via Telegram."""
        if not self.circuit_breaker.can_attempt():
            return None

        import aiohttp

        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "chat_id": chat_id,
                    "message_id": message_id,
                    "text": text,
                    "parse_mode": "HTML",
                }

                async with session.post(
                    f"{self.base_url}/editMessageText",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        self.circuit_breaker.record_success()
                        result = await resp.json()
                        return result.get("result")
                    else:
                        self.circuit_breaker.record_failure()
                        raise Exception(f"Telegram API error: {resp.status}")

        except Exception as e:
            logger.error(f"Failed to edit Telegram message: {str(e)}")
            self.circuit_breaker.record_failure()
            raise


telegram_service = TelegramService()
