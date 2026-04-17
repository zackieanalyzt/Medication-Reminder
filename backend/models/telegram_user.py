from sqlalchemy import Column, BigInteger, String, Enum as SQLEnum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from models.base import Base, TimestampMixin
import enum


class UserTypeEnum(str, enum.Enum):
    patient = "patient"
    family = "family"
    caregiver = "caregiver"


class TelegramUser(Base, TimestampMixin):
    __tablename__ = "telegram_users"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    chat_id = Column(BigInteger, nullable=False, unique=True)
    telegram_user_id = Column(BigInteger, nullable=True)
    telegram_username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    patient_id = Column(BigInteger, ForeignKey("medication_reminder.patients.id", ondelete="CASCADE"), nullable=True)
    user_type = Column(SQLEnum(UserTypeEnum), nullable=False, default=UserTypeEnum.patient)
    is_active = Column(Boolean, default=True)

    patient = relationship("Patient")

    def __repr__(self):
        return f"<TelegramUser(chat_id={self.chat_id}, user_type={self.user_type})>"
