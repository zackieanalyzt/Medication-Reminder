import hashlib
import hmac
import logging
from time import time
from typing import Any, Dict, Optional

import aiohttp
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
            self.last_failure_time = time()
            logger.warning(f"Circuit breaker opened after {self.failure_count} failures")

    def can_attempt(self) -> bool:
        if not self.is_open:
            return True

        if self.last_failure_time and time() - self.last_failure_time > self.recovery_timeout:
            self.is_open = False
            self.failure_count = 0
            logger.info("Circuit breaker recovery attempted")
            return True

        return False


class TelegramService:
    def __init__(self):
        self.bot_token = settings.telegram_bot_token
        self.webhook_secret = settings.telegram_webhook_secret
        self.webhook_url = settings.telegram_webhook_url
        self.circuit_breaker = TelegramCircuitBreaker()
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}" if self.bot_token else ""

    @property
    def is_configured(self) -> bool:
        return bool(self.bot_token)

    def ensure_configured(self) -> None:
        if not self.is_configured:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured")

    @staticmethod
    def validate_webhook_signature(body: str, signature: str) -> bool:
        if not settings.telegram_webhook_secret:
            return False

        expected_signature = hmac.new(
            settings.telegram_webhook_secret.encode(),
            body.encode(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(signature, expected_signature)

    @staticmethod
    def validate_webhook_secret_token(secret_token: Optional[str]) -> bool:
        if not settings.telegram_webhook_secret:
            return False
        if not secret_token:
            return False
        return hmac.compare_digest(secret_token, settings.telegram_webhook_secret)

    async def _post(
        self,
        method: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        self.ensure_configured()

        if not self.circuit_breaker.can_attempt():
            raise RuntimeError("Telegram circuit breaker is open")

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/{method}",
                json=payload or {},
                timeout=aiohttp.ClientTimeout(total=15),
            ) as resp:
                data = await resp.json(content_type=None)
                if resp.status == 200 and data.get("ok"):
                    self.circuit_breaker.record_success()
                    return data

                self.circuit_breaker.record_failure()
                description = data.get("description", f"Telegram API error: {resp.status}")
                raise RuntimeError(description)

    async def get_me(self) -> Dict[str, Any]:
        result = await self._post("getMe")
        return result.get("result", {})

    async def set_webhook(self, webhook_url: Optional[str] = None) -> Dict[str, Any]:
        url = webhook_url or self.webhook_url
        if not url:
            raise RuntimeError("TELEGRAM_WEBHOOK_URL is not configured")

        payload: Dict[str, Any] = {"url": url}
        if self.webhook_secret:
            payload["secret_token"] = self.webhook_secret

        return await self._post("setWebhook", payload)

    async def answer_callback_query(
        self,
        callback_query_id: str,
        text: Optional[str] = None,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"callback_query_id": callback_query_id}
        if text:
            payload["text"] = text
        return await self._post("answerCallbackQuery", payload)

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
        try:
            payload: Dict[str, Any] = {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
            }
            if reply_markup:
                payload["reply_markup"] = reply_markup

            result = await self._post("sendMessage", payload)
            message = result.get("result")
            logger.info(f"Sent Telegram message {message.get('message_id') if message else None}")
            return message
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {str(e)}")
            raise

    async def send_media_group(
        self,
        chat_id: int,
        media: list,
    ) -> Optional[Dict[str, Any]]:
        """Send media group via Telegram."""
        try:
            result = await self._post(
                "sendMediaGroup",
                {
                    "chat_id": chat_id,
                    "media": media,
                },
            )
            logger.info("Sent Telegram media group")
            return result.get("result")
        except Exception as e:
            logger.error(f"Failed to send Telegram media group: {str(e)}")
            raise

    async def edit_message(
        self,
        chat_id: int,
        message_id: int,
        text: str,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Edit existing message via Telegram."""
        try:
            payload: Dict[str, Any] = {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": text,
                "parse_mode": "HTML",
            }
            if reply_markup is not None:
                payload["reply_markup"] = reply_markup

            result = await self._post("editMessageText", payload)
            return result.get("result")
        except Exception as e:
            logger.error(f"Failed to edit Telegram message: {str(e)}")
            raise


telegram_service = TelegramService()
