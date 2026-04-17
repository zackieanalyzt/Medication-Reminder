import logging
import asyncio
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from database import SessionLocal
from services.scheduler import scheduler_service
from config import settings

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def medication_reminder_job():
    """Scheduled job for sending medication reminders."""
    db = SessionLocal()
    try:
        logger.info("Running medication reminder job")

        pending = scheduler_service.get_pending_medications(db)
        logger.info(f"Found {len(pending)} pending medications")

        for log in pending:
            asyncio.run(scheduler_service.send_medication_reminder(db, log, chat_id=0))

        missed = scheduler_service.get_missed_medications(db)
        logger.info(f"Found {len(missed)} missed medications")

        for log in missed:
            scheduler_service.mark_missed(db, log)

        scheduler_service.update_heartbeat(db)
        logger.info("Medication reminder job completed")

    except Exception as e:
        logger.error(f"Error in medication reminder job: {str(e)}")
    finally:
        db.close()


def start_scheduler():
    """Start background scheduler."""
    if settings.app_env != "test":
        logger.info("Starting background scheduler")
        scheduler.add_job(
            medication_reminder_job,
            trigger=IntervalTrigger(minutes=1),
            id="medication_reminder",
            name="Medication Reminder Job",
            replace_existing=True,
            misfire_grace_time=60,
            coalesce=True,
        )
        scheduler.start()
        logger.info("Background scheduler started")


def stop_scheduler():
    """Stop background scheduler."""
    logger.info("Stopping background scheduler")
    if scheduler.running:
        scheduler.shutdown(wait=True)
    logger.info("Background scheduler stopped")
