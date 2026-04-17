import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import get_db
from models import MedicationLog, CourseItem
from schemas.log import MedicationLogCreate, MedicationLogUpdate, MedicationLogResponse
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["logs"])
logger = logging.getLogger(__name__)


@router.get("/course-items/{item_id}/logs", response_model=dict)
async def list_item_logs(
    item_id: int,
    db: Session = Depends(get_db),
    status: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    sort: Optional[str] = Query("-created_at", regex="^-?[a-z_]+$"),
):
    """List medication logs for a course item."""
    query = db.query(MedicationLog).filter(MedicationLog.course_item_id == item_id)

    if status:
        query = query.filter(MedicationLog.status == status)

    sort_field = sort.lstrip("-")
    sort_desc = sort.startswith("-")

    if hasattr(MedicationLog, sort_field):
        order_by = getattr(MedicationLog, sort_field)
        if sort_desc:
            order_by = order_by.desc()
        query = query.order_by(order_by)

    total = query.count()
    logs = query.offset(skip).limit(limit).all()

    return {
        "data": [MedicationLogResponse.model_validate(log) for log in logs],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.post("/course-items/{item_id}/logs", response_model=MedicationLogResponse, status_code=201)
async def create_log(
    item_id: int,
    log: MedicationLogCreate,
    db: Session = Depends(get_db),
):
    """Create a medication log."""
    item = db.query(CourseItem).filter(CourseItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Course item not found")

    db_log = MedicationLog(course_item_id=item_id, **log.model_dump())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    logger.info(f"Created log {db_log.id} for course item {item_id}")
    return MedicationLogResponse.model_validate(db_log)


@router.get("/logs/{log_id}", response_model=MedicationLogResponse)
async def get_log(log_id: int, db: Session = Depends(get_db)):
    """Get a specific medication log."""
    log = db.query(MedicationLog).filter(MedicationLog.id == log_id).first()

    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    return MedicationLogResponse.model_validate(log)


@router.put("/logs/{log_id}", response_model=MedicationLogResponse)
async def update_log(
    log_id: int,
    log: MedicationLogUpdate,
    db: Session = Depends(get_db),
):
    """Update a medication log."""
    db_log = db.query(MedicationLog).filter(MedicationLog.id == log_id).first()

    if not db_log:
        raise HTTPException(status_code=404, detail="Log not found")

    update_data = log.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_log, field, value)

    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    logger.info(f"Updated log {log_id}")
    return MedicationLogResponse.model_validate(db_log)


@router.delete("/logs/{log_id}", status_code=204)
async def delete_log(log_id: int, db: Session = Depends(get_db)):
    """Delete a medication log."""
    db_log = db.query(MedicationLog).filter(MedicationLog.id == log_id).first()

    if not db_log:
        raise HTTPException(status_code=404, detail="Log not found")

    db.delete(db_log)
    db.commit()
    logger.info(f"Deleted log {log_id}")
