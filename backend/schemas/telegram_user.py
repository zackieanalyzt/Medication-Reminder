from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from models.telegram_user import UserTypeEnum


class TelegramUserBase(BaseModel):
    chat_id: int
    telegram_user_id: Optional[int] = None
    telegram_username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    user_type: UserTypeEnum
    patient_id: Optional[int] = None


class TelegramUserCreate(BaseModel):
    chat_id: int
    telegram_user_id: Optional[int] = None
    telegram_username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    user_type: UserTypeEnum = UserTypeEnum.patient
    patient_id: Optional[int] = None


class TelegramUserResponse(TelegramUserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
