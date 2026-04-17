import logging
import json
from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from database import get_db
from services.telegram import telegram_service
from models import MedicationLog, TelegramUser, PatientMedication
from models.log import LogStatusEnum
from schemas.telegram_user import TelegramUserCreate, TelegramUserResponse
from sqlalchemy import and_

router = APIRouter(prefix="/api/v1/telegram", tags=["telegram"])
logger = logging.getLogger(__name__)


@router.post("/register", response_model=TelegramUserResponse, status_code=201)
async def register_telegram_user(
    data: TelegramUserCreate,
    db: Session = Depends(get_db),
):
    """Register a Telegram user (patient or family member)."""
    existing = db.query(TelegramUser).filter(
        TelegramUser.chat_id == data.chat_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Telegram user already registered")

    db_user = TelegramUser(**data.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    logger.info(f"Registered Telegram user {db_user.id} for patient {data.patient_id}")
    return TelegramUserResponse.model_validate(db_user)


@router.get("/users/{patient_id}", response_model=list[TelegramUserResponse])
async def list_telegram_users(
    patient_id: int,
    db: Session = Depends(get_db),
):
    """List all Telegram users for a patient (patient and family)."""
    users = db.query(TelegramUser).filter(
        TelegramUser.patient_id == patient_id
    ).all()
    return [TelegramUserResponse.model_validate(u) for u in users]


@router.post("/webhook")
async def telegram_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_signature: str = Header(None),
):
    """Handle incoming Telegram webhook updates."""
    body = await request.body()

    if not x_signature:
        raise HTTPException(status_code=401, detail="Missing signature")

    if not telegram_service.validate_webhook_signature(body.decode(), x_signature):
        logger.warning("Invalid webhook signature")
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        update = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # Handle callback queries from inline buttons
    if "callback_query" in update:
        callback_query = update["callback_query"]
        callback_data = callback_query.get("data")
        message_id = callback_query.get("message", {}).get("message_id")
        chat_id = callback_query.get("from", {}).get("id")

        logger.info(f"Received callback: {callback_data} from {chat_id}")

        if callback_data == "med_taken":
            await handle_medication_taken(db, message_id)
        elif callback_data == "med_skip":
            await handle_medication_skipped(db, message_id)
        elif callback_data.startswith("med_snooze"):
            await handle_medication_snooze(db, message_id, callback_data)

        return {"ok": True}

    # Handle regular messages
    if "message" in update:
        message = update["message"]
        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "")

        logger.info(f"Received message from {chat_id}: {text}")
        return {"ok": True}

    return {"ok": True}


async def handle_medication_taken(db: Session, message_id: int) -> None:
    """Handle medication taken callback."""
    from datetime import datetime

    log = db.query(MedicationLog).filter(
        MedicationLog.id == message_id
    ).first()

    if log:
        log.status = LogStatusEnum.taken
        log.taken_at = datetime.utcnow()
        db.add(log)
        db.commit()
        logger.info(f"Marked log {log.id} as taken")


async def handle_medication_skipped(db: Session, message_id: int) -> None:
    """Handle medication skipped callback."""
    log = db.query(MedicationLog).filter(
        MedicationLog.id == message_id
    ).first()

    if log:
        log.status = LogStatusEnum.skipped
        db.add(log)
        db.commit()
        logger.info(f"Marked log {log.id} as skipped")


async def handle_medication_snooze(
    db: Session, message_id: int, callback_data: str
) -> None:
    """Handle medication snooze callback."""
    from datetime import datetime, timedelta

    minutes = int(callback_data.split("_")[-1])

    log = db.query(MedicationLog).filter(
        MedicationLog.id == message_id
    ).first()

    if log and log.scheduled_time:
        log.scheduled_time = log.scheduled_time + timedelta(minutes=minutes)
        db.add(log)
        db.commit()
        logger.info(f"Snoozed log {log.id} for {minutes} minutes")
