import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from models import FailedNotification, MedicationLog
from services.telegram import telegram_service
from config import settings

logger = logging.getLogger(__name__)


class FailedNotificationProcessor:
    """Process and retry failed notifications."""

    def __init__(self, db: Session):
        self.db = db
        self.max_retries = 5
        self.retry_delay_minutes = 5

    def get_failed_notifications(self, limit: int = 100) -> list:
        """Get notifications ready for retry."""
        cutoff_time = datetime.utcnow() - timedelta(minutes=self.retry_delay_minutes)

        failed = self.db.query(FailedNotification).filter(
            and_(
                FailedNotification.status == "failed",
                FailedNotification.retry_count < self.max_retries,
                or_(
                    FailedNotification.last_retry_at.is_(None),
                    FailedNotification.last_retry_at < cutoff_time,
                ),
            )
        ).limit(limit).all()

        return failed

    async def retry_notification(self, failed_notif: FailedNotification) -> bool:
        """Retry a failed notification."""
        try:
            log = self.db.query(MedicationLog).filter(
                MedicationLog.id == failed_notif.medication_log_id
            ).first()

            if not log:
                logger.error(f"MedicationLog {failed_notif.medication_log_id} not found")
                return False

            # Attempt to resend
            result = await telegram_service.send_message(
                chat_id=0,  # Would need to track chat_id in logs
                text=f"Retry: Medication reminder for log {log.id}",
            )

            if result:
                failed_notif.status = "resolved"
                failed_notif.telegram_message_id = result.get("message_id")
                self.db.add(failed_notif)
                self.db.commit()
                logger.info(f"Resolved failed notification {failed_notif.id}")
                return True
            else:
                failed_notif.retry_count += 1
                failed_notif.last_retry_at = datetime.utcnow()
                self.db.add(failed_notif)
                self.db.commit()
                logger.warning(f"Retry failed for notification {failed_notif.id}")
                return False

        except Exception as e:
            logger.error(f"Error retrying notification {failed_notif.id}: {str(e)}")
            failed_notif.retry_count += 1
            failed_notif.last_retry_at = datetime.utcnow()
            failed_notif.error_message = str(e)
            self.db.add(failed_notif)
            self.db.commit()
            return False

    async def process_failed_notifications(self, limit: int = 100) -> dict:
        """Process all failed notifications ready for retry."""
        failed = self.get_failed_notifications(limit)
        logger.info(f"Processing {len(failed)} failed notifications")

        results = {
            "total": len(failed),
            "resolved": 0,
            "retried": 0,
            "failed": 0,
        }

        for notif in failed:
            if notif.retry_count >= self.max_retries:
                notif.status = "abandoned"
                self.db.add(notif)
                results["failed"] += 1
                logger.warning(f"Abandoned notification {notif.id} after max retries")
                continue

            if await self.retry_notification(notif):
                results["resolved"] += 1
            else:
                results["retried"] += 1

        self.db.commit()
        logger.info(f"Failed notification processing complete: {results}")
        return results

    def get_stats(self) -> dict:
        """Get failed notification statistics."""
        total_failed = self.db.query(FailedNotification).filter(
            FailedNotification.status == "failed"
        ).count()

        total_resolved = self.db.query(FailedNotification).filter(
            FailedNotification.status == "resolved"
        ).count()

        total_abandoned = self.db.query(FailedNotification).filter(
            FailedNotification.status == "abandoned"
        ).count()

        return {
            "failed": total_failed,
            "resolved": total_resolved,
            "abandoned": total_abandoned,
            "total": total_failed + total_resolved + total_abandoned,
        }
