import json
import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models import CourseItem, Medication, MedicationLog, Patient, TelegramUser
from models.log import LogStatusEnum
from models.telegram_user import UserTypeEnum
from schemas.telegram import (
    TelegramConnectionResponse,
    TelegramTestMessageRequest,
    TelegramWebhookSetupRequest,
)
from schemas.telegram_user import TelegramUserCreate, TelegramUserResponse
from services.scheduler import scheduler_service
from services.telegram import telegram_service

router = APIRouter(prefix="/api/v1/telegram", tags=["telegram"])
logger = logging.getLogger(__name__)


@router.get("/status", response_model=TelegramConnectionResponse)
async def telegram_status():
    """Verify bot token and fetch bot metadata."""
    bot = await telegram_service.get_me()
    return TelegramConnectionResponse(
        ok=True,
        message="Telegram bot connected",
        bot_id=bot.get("id"),
        bot_username=bot.get("username"),
        webhook_url=telegram_service.webhook_url or None,
    )


@router.post("/setup-webhook", response_model=TelegramConnectionResponse)
async def setup_telegram_webhook(data: TelegramWebhookSetupRequest):
    """Register webhook URL with Telegram."""
    await telegram_service.set_webhook(data.url)
    bot = await telegram_service.get_me()
    return TelegramConnectionResponse(
        ok=True,
        message="Telegram webhook configured",
        bot_id=bot.get("id"),
        bot_username=bot.get("username"),
        webhook_url=data.url or telegram_service.webhook_url or None,
    )


@router.post("/test-message", response_model=TelegramConnectionResponse)
async def send_test_message(data: TelegramTestMessageRequest):
    """Send a test Telegram message."""
    await telegram_service.send_message(chat_id=data.chat_id, text=data.text)
    bot = await telegram_service.get_me()
    return TelegramConnectionResponse(
        ok=True,
        message=f"Sent test message to chat_id {data.chat_id}",
        bot_id=bot.get("id"),
        bot_username=bot.get("username"),
    )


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
    """List all Telegram users for a patient."""
    users = db.query(TelegramUser).filter(
        TelegramUser.patient_id == patient_id
    ).all()
    return [TelegramUserResponse.model_validate(u) for u in users]


@router.post("/webhook")
async def telegram_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_signature: Optional[str] = Header(None),
    x_telegram_bot_api_secret_token: Optional[str] = Header(None),
):
    """Handle incoming Telegram webhook updates."""
    body = await request.body()
    body_text = body.decode()

    header_valid = telegram_service.validate_webhook_secret_token(
        x_telegram_bot_api_secret_token
    )
    signature_valid = telegram_service.validate_webhook_signature(body_text, x_signature) if x_signature else False

    if not header_valid and not signature_valid:
        logger.warning("Invalid Telegram webhook authentication")
        raise HTTPException(status_code=401, detail="Invalid webhook authentication")

    try:
        update = json.loads(body)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON") from exc

    if "callback_query" in update:
        await _handle_callback_query(db, update["callback_query"])
        return {"ok": True}

    if "message" in update:
        await _handle_message(db, update["message"])
        return {"ok": True}

    return {"ok": True}


def _parse_callback_data(callback_data: str) -> tuple[str, int, Optional[int]]:
    parts = callback_data.split(":")
    action = parts[0]

    if action in {"med_taken", "med_skip"} and len(parts) == 2:
        return action, int(parts[1]), None

    if action == "med_snooze" and len(parts) == 3:
        return action, int(parts[1]), int(parts[2])

    raise ValueError("Invalid callback data")


async def _handle_callback_query(db: Session, callback_query: dict) -> None:
    callback_data = callback_query.get("data", "")
    callback_query_id = callback_query.get("id")
    message = callback_query.get("message", {})
    message_id = message.get("message_id")
    chat_id = message.get("chat", {}).get("id")

    logger.info(f"Received callback: {callback_data} from chat {chat_id}")

    try:
        action, log_id, minutes = _parse_callback_data(callback_data)
    except (ValueError, TypeError):
        if callback_query_id:
            await telegram_service.answer_callback_query(callback_query_id, "คำสั่งไม่ถูกต้อง")
        return

    if action == "med_taken":
        log = await handle_medication_taken(db, log_id)
        notice = "บันทึกว่าได้รับยาแล้ว"
    elif action == "med_skip":
        log = await handle_medication_skipped(db, log_id)
        notice = "บันทึกว่าข้ามยาแล้ว"
    else:
        log = await handle_medication_snooze(db, log_id, minutes or 30)
        notice = f"เลื่อนแจ้งเตือน {minutes or 30} นาทีแล้ว"

    if callback_query_id:
        await telegram_service.answer_callback_query(callback_query_id, notice)

    if log and chat_id and message_id:
        await _refresh_callback_message(db, log, chat_id, message_id, notice)


async def _handle_message(db: Session, message: dict) -> None:
    chat = message.get("chat", {})
    from_user = message.get("from", {})
    chat_id = chat.get("id")
    text = (message.get("text") or "").strip()

    if not chat_id:
        return

    logger.info(f"Received message from {chat_id}: {text}")

    if text.startswith("/start"):
        await telegram_service.send_message(
            chat_id=chat_id,
            text=(
                "สวัสดีครับ ระบบแจ้งเตือนยาพร้อมทำงานแล้ว\n"
                "ใช้คำสั่ง <code>/link PATIENT_ID</code> เพื่อผูกบัญชี Telegram นี้กับผู้ป่วย"
            ),
        )
        return

    if text.startswith("/link"):
        parts = text.split()
        if len(parts) != 2 or not parts[1].isdigit():
            await telegram_service.send_message(
                chat_id=chat_id,
                text="รูปแบบคำสั่งไม่ถูกต้อง ใช้ <code>/link 123</code>",
            )
            return

        patient_id = int(parts[1])
        patient = db.query(Patient).filter(
            Patient.id == patient_id,
            Patient.deleted_at.is_(None),
        ).first()

        if not patient:
            await telegram_service.send_message(
                chat_id=chat_id,
                text=f"ไม่พบผู้ป่วยรหัส {patient_id}",
            )
            return

        telegram_user = db.query(TelegramUser).filter(
            TelegramUser.chat_id == chat_id
        ).first()

        if not telegram_user:
            telegram_user = TelegramUser(chat_id=chat_id)

        telegram_user.patient_id = patient_id
        telegram_user.telegram_user_id = from_user.get("id")
        telegram_user.telegram_username = from_user.get("username")
        telegram_user.first_name = from_user.get("first_name")
        telegram_user.last_name = from_user.get("last_name")
        telegram_user.user_type = UserTypeEnum.patient
        telegram_user.is_active = True

        db.add(telegram_user)
        db.commit()

        await telegram_service.send_message(
            chat_id=chat_id,
            text=f"เชื่อมบัญชีเรียบร้อยแล้วกับผู้ป่วย {patient.full_name_th} (ID: {patient_id})",
        )
        return

    if text.startswith("/unlink"):
        telegram_user = db.query(TelegramUser).filter(
            TelegramUser.chat_id == chat_id
        ).first()

        if not telegram_user:
            await telegram_service.send_message(
                chat_id=chat_id,
                text="ยังไม่พบบัญชีที่เชื่อมไว้",
            )
            return

        telegram_user.is_active = False
        db.add(telegram_user)
        db.commit()

        await telegram_service.send_message(
            chat_id=chat_id,
            text="ยกเลิกการเชื่อมบัญชี Telegram แล้ว",
        )
        return

    await telegram_service.send_message(
        chat_id=chat_id,
        text="คำสั่งที่รองรับ: /start, /link PATIENT_ID, /unlink",
    )


async def _refresh_callback_message(
    db: Session,
    log: MedicationLog,
    chat_id: int,
    message_id: int,
    status_text: str,
) -> None:
    course_item = db.query(CourseItem).filter(CourseItem.id == log.course_item_id).first()
    if not course_item:
        return

    medication = db.query(Medication).filter(Medication.id == course_item.medication_id).first()
    if not medication:
        return

    message = scheduler_service._format_reminder_message(medication, course_item, log)
    message = f"{message}\n\n<b>สถานะล่าสุด:</b> {status_text}"
    await telegram_service.edit_message(chat_id=chat_id, message_id=message_id, text=message)


async def handle_medication_taken(db: Session, log_id: int) -> Optional[MedicationLog]:
    """Handle medication taken callback."""
    log = db.query(MedicationLog).filter(
        MedicationLog.id == log_id
    ).first()

    if log:
        log.status = LogStatusEnum.taken
        log.taken_at = datetime.utcnow()
        db.add(log)
        db.commit()
        db.refresh(log)
        logger.info(f"Marked log {log.id} as taken")
    return log


async def handle_medication_skipped(db: Session, log_id: int) -> Optional[MedicationLog]:
    """Handle medication skipped callback."""
    log = db.query(MedicationLog).filter(
        MedicationLog.id == log_id
    ).first()

    if log:
        log.status = LogStatusEnum.skipped
        db.add(log)
        db.commit()
        db.refresh(log)
        logger.info(f"Marked log {log.id} as skipped")
    return log


async def handle_medication_snooze(
    db: Session,
    log_id: int,
    minutes: int,
) -> Optional[MedicationLog]:
    """Handle medication snooze callback."""
    log = db.query(MedicationLog).filter(
        MedicationLog.id == log_id
    ).first()

    if log and log.scheduled_time:
        log.scheduled_time = log.scheduled_time + timedelta(minutes=minutes)
        db.add(log)
        db.commit()
        db.refresh(log)
        logger.info(f"Snoozed log {log.id} for {minutes} minutes")
    return log
