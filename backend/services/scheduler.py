import logging
from datetime import datetime, timedelta, time
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from database import SessionLocal
from models import (
    MedicationLog,
    CourseItem,
    DoseSchedule,
    MedicationCourse,
    Medication,
    FailedNotification,
    SchedulerHeartbeat,
    TelegramUser,
)
from services.telegram import telegram_service

logger = logging.getLogger(__name__)


class MedicationScheduler:
    def __init__(self):
        self.scheduler_name = "medication-reminder"

    def get_pending_medications(self, db: Session) -> List[MedicationLog]:
        """Get medications that need to be reminded (within next hour)."""
        now = datetime.utcnow()
        one_hour_later = now + timedelta(hours=1)

        # Find dose schedules that should trigger soon
        pending = db.query(MedicationLog).filter(
            and_(
                MedicationLog.status.is_(None),
                MedicationLog.scheduled_time.isnot(None),
                MedicationLog.scheduled_time <= one_hour_later,
                MedicationLog.scheduled_time > now - timedelta(minutes=30),
            )
        ).with_for_update(skip_locked=True).all()

        return pending

    def get_missed_medications(self, db: Session) -> List[MedicationLog]:
        """Get medications that were missed (past scheduled time without status)."""
        now = datetime.utcnow()

        missed = db.query(MedicationLog).filter(
            and_(
                MedicationLog.status.is_(None),
                MedicationLog.scheduled_time < now - timedelta(minutes=5),
            )
        ).with_for_update(skip_locked=True).all()

        return missed

    def get_recipient_chat_ids(self, db: Session, course_item: CourseItem) -> List[int]:
        """Get all active Telegram recipients for the patient owning this course item."""
        if not course_item.course:
            return []

        users = db.query(TelegramUser).filter(
            and_(
                TelegramUser.patient_id == course_item.course.patient_id,
                TelegramUser.is_active.is_(True),
            )
        ).all()
        return [user.chat_id for user in users]

    async def send_medication_reminder(self, db: Session, log: MedicationLog) -> bool:
        """Send medication reminder to patient."""
        try:
            course_item = db.query(CourseItem).filter(
                CourseItem.id == log.course_item_id
            ).first()

            if not course_item:
                logger.error(f"CourseItem {log.course_item_id} not found")
                return False

            medication = db.query(Medication).filter(
                Medication.id == course_item.medication_id
            ).first()

            if not medication:
                logger.error(f"Medication {course_item.medication_id} not found")
                return False

            chat_ids = self.get_recipient_chat_ids(db, course_item)
            if not chat_ids:
                logger.warning(f"No Telegram recipients configured for course item {course_item.id}")
                self._record_failed_notification(db, log, None, "no_recipients")
                return False

            message = self._format_reminder_message(medication, course_item, log)
            sent_count = 0

            for chat_id in chat_ids:
                result = await telegram_service.send_message(
                    chat_id=chat_id,
                    text=message,
                    reply_markup=self._get_reminder_buttons(log.id),
                )

                if result:
                    telegram_message_id = result.get("message_id")
                    logger.info(f"Reminder sent for log {log.id}, message {telegram_message_id}, chat {chat_id}")
                    sent_count += 1

            if sent_count > 0:
                return True

            logger.error(f"Failed to send reminder for log {log.id}")
            self._record_failed_notification(db, log, None, "send_failed")
            return False

        except Exception as e:
            logger.error(f"Error sending reminder: {str(e)}")
            self._record_failed_notification(db, log, None, str(e))
            return False

    def mark_missed(self, db: Session, log: MedicationLog) -> None:
        """Mark medication as missed if not taken."""
        from models.log import LogStatusEnum
        log.status = LogStatusEnum.missed
        db.add(log)
        db.commit()
        logger.info(f"Marked log {log.id} as missed")

    def update_heartbeat(self, db: Session) -> None:
        """Update scheduler heartbeat."""
        heartbeat = db.query(SchedulerHeartbeat).filter(
            SchedulerHeartbeat.scheduler_name == self.scheduler_name
        ).first()

        if not heartbeat:
            heartbeat = SchedulerHeartbeat(scheduler_name=self.scheduler_name)

        heartbeat.last_run = datetime.utcnow()
        db.add(heartbeat)
        db.commit()

    @staticmethod
    def _format_reminder_message(
        medication: Medication, course_item: CourseItem, log: MedicationLog
    ) -> str:
        """Format reminder message in Thai."""
        med_name = medication.name_th or medication.name_th
        dose = course_item.dose_amount or "ตามแพทย์บอก"
        instruction = course_item.instruction_th or course_item.administration_method_th

        message = (
            f"<b>⏰ เตือนเวลากินยา</b>\n\n"
            f"💊 ยา: {med_name}\n"
            f"💉 ปริมาณ: {dose}\n"
            f"📋 วิธีใช้: {instruction}\n"
        )

        if course_item.prn_condition_th:
            message += f"⚠️ เมื่อ: {course_item.prn_condition_th}\n"

        message += "\nกรุณากดปุ่มเมื่อกินยาแล้ว"

        return message

    @staticmethod
    def _get_reminder_buttons(log_id: int) -> dict:
        """Get inline keyboard buttons for reminder."""
        return {
            "inline_keyboard": [
                [
                    {
                        "text": "✅ กินแล้ว",
                        "callback_data": f"med_taken:{log_id}",
                    },
                    {
                        "text": "⏭️ เลื่อนไป 30 นาที",
                        "callback_data": f"med_snooze:{log_id}:30",
                    },
                ],
                [
                    {
                        "text": "❌ ข้ามไป",
                        "callback_data": f"med_skip:{log_id}",
                    },
                ],
            ]
        }

    @staticmethod
    def _record_failed_notification(
        db: Session, log: MedicationLog, telegram_message_id: int, error: str
    ) -> None:
        """Record failed notification for retry."""
        failed = FailedNotification(
            medication_log_id=log.id,
            course_item_id=log.course_item_id,
            telegram_message_id=telegram_message_id,
            status="failed",
            error_message=error,
            retry_count=0,
        )
        db.add(failed)
        db.commit()
        logger.info(f"Recorded failed notification for log {log.id}")


scheduler_service = MedicationScheduler()
