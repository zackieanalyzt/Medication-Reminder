from pydantic import BaseModel, Field
from typing import Optional


class TelegramWebhookSetupRequest(BaseModel):
    url: Optional[str] = None


class TelegramTestMessageRequest(BaseModel):
    chat_id: int
    text: str = Field(default="ทดสอบระบบแจ้งเตือนยาเรียบร้อยแล้ว")


class TelegramConnectionResponse(BaseModel):
    ok: bool
    message: str
    bot_id: Optional[int] = None
    bot_username: Optional[str] = None
    webhook_url: Optional[str] = None
