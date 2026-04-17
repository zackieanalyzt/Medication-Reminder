import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models import MedicationLog, CourseItem
from models.log import LogStatusEnum

logger = logging.getLogger(__name__)


def calculate_adherence(
    db: Session,
    course_item_id: int,
    days: int = 7,
) -> dict:
    """Calculate medication adherence for a course item."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)

    logs = db.query(MedicationLog).filter(
        and_(
            MedicationLog.course_item_id == course_item_id,
            MedicationLog.created_at >= cutoff_date,
        )
    ).all()

    if not logs:
        return {
            "course_item_id": course_item_id,
            "total_scheduled": 0,
            "taken": 0,
            "skipped": 0,
            "missed": 0,
            "adherence_rate": 0.0,
            "days": days,
        }

    taken = sum(1 for log in logs if log.status == LogStatusEnum.taken)
    skipped = sum(1 for log in logs if log.status == LogStatusEnum.skipped)
    missed = sum(1 for log in logs if log.status == LogStatusEnum.missed)
    total = len(logs)

    adherence_rate = (taken / total * 100) if total > 0 else 0

    return {
        "course_item_id": course_item_id,
        "total_scheduled": total,
        "taken": taken,
        "skipped": skipped,
        "missed": missed,
        "adherence_rate": round(adherence_rate, 2),
        "days": days,
    }


def get_patient_adherence(db: Session, patient_id: int, days: int = 7) -> dict:
    """Calculate overall adherence for a patient."""
    from models import MedicationCourse

    courses = db.query(MedicationCourse).filter(
        MedicationCourse.patient_id == patient_id
    ).all()

    adherence_data = []
    for course in courses:
        for item in course.course_items:
            adherence = calculate_adherence(db, item.id, days)
            adherence_data.append(adherence)

    if not adherence_data:
        return {
            "patient_id": patient_id,
            "total_medications": 0,
            "overall_adherence_rate": 0.0,
            "days": days,
        }

    total_taken = sum(ad["taken"] for ad in adherence_data)
    total_scheduled = sum(ad["total_scheduled"] for ad in adherence_data)

    overall_adherence = (total_taken / total_scheduled * 100) if total_scheduled > 0 else 0

    return {
        "patient_id": patient_id,
        "total_medications": len(adherence_data),
        "total_scheduled": total_scheduled,
        "total_taken": total_taken,
        "overall_adherence_rate": round(overall_adherence, 2),
        "medications": adherence_data,
        "days": days,
    }
