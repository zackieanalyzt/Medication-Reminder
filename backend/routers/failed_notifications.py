import logging
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import FailedNotification
from failed_notifications_handler import FailedNotificationProcessor

router = APIRouter(prefix="/api/v1/notifications", tags=["notifications"])
logger = logging.getLogger(__name__)


@router.get("/failed", response_model=dict)
async def list_failed_notifications(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """List failed notifications in dead letter queue."""
    query = db.query(FailedNotification).filter(
        FailedNotification.status == "failed"
    )

    total = query.count()
    notifications = query.offset(skip).limit(limit).all()

    return {
        "data": [
            {
                "id": n.id,
                "medication_log_id": n.medication_log_id,
                "status": n.status,
                "error_message": n.error_message,
                "retry_count": n.retry_count,
                "last_retry_at": n.last_retry_at,
                "created_at": n.created_at,
            }
            for n in notifications
        ],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.get("/failed/stats")
async def get_failed_notification_stats(db: Session = Depends(get_db)):
    """Get statistics on failed notifications."""
    processor = FailedNotificationProcessor(db)
    stats = processor.get_stats()
    return {
        "statistics": stats,
        "max_retries_per_notification": processor.max_retries,
        "retry_delay_minutes": processor.retry_delay_minutes,
    }


@router.post("/failed/retry")
async def retry_failed_notifications(
    db: Session = Depends(get_db),
    limit: int = Query(100, ge=1, le=1000),
):
    """Manually trigger retry of failed notifications."""
    processor = FailedNotificationProcessor(db)
    results = await processor.process_failed_notifications(limit)
    logger.info(f"Manual retry triggered: {results}")
    return {
        "message": "Retry processing complete",
        "results": results,
    }
