import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import get_db
from models import MedicationCourse, CourseItem, DoseSchedule
from schemas.course import (
    MedicationCourseCreate,
    MedicationCourseUpdate,
    MedicationCourseResponse,
    CourseItemCreate,
    CourseItemUpdate,
    CourseItemResponse,
)
from typing import Optional

router = APIRouter(prefix="/api/v1", tags=["courses"])
logger = logging.getLogger(__name__)


@router.get("/patients/{patient_id}/courses", response_model=dict)
async def list_patient_courses(
    patient_id: int,
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    sort: Optional[str] = Query("-created_at", regex="^-?[a-z_]+$"),
):
    """List medication courses for a patient."""
    query = db.query(MedicationCourse).filter(
        and_(
            MedicationCourse.patient_id == patient_id,
            MedicationCourse.deleted_at.is_(None),
        )
    )

    sort_field = sort.lstrip("-")
    sort_desc = sort.startswith("-")

    if hasattr(MedicationCourse, sort_field):
        order_by = getattr(MedicationCourse, sort_field)
        if sort_desc:
            order_by = order_by.desc()
        query = query.order_by(order_by)

    total = query.count()
    courses = query.offset(skip).limit(limit).all()

    return {
        "data": [MedicationCourseResponse.model_validate(c) for c in courses],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.post("/patients/{patient_id}/courses", response_model=MedicationCourseResponse, status_code=201)
async def create_course(
    patient_id: int,
    course: MedicationCourseCreate,
    db: Session = Depends(get_db),
):
    """Create a medication course for a patient."""
    db_course = MedicationCourse(patient_id=patient_id, **course.model_dump(exclude={"course_items"}))
    db.add(db_course)
    db.flush()

    for item_data in course.course_items or []:
        db_item = CourseItem(course_id=db_course.id, **item_data.model_dump(exclude={"dose_schedules"}))
        db.add(db_item)
        db.flush()

        for schedule_data in item_data.dose_schedules or []:
            db_schedule = DoseSchedule(course_item_id=db_item.id, **schedule_data.model_dump())
            db.add(db_schedule)

    db.commit()
    db.refresh(db_course)
    logger.info(f"Created course {db_course.id} for patient {patient_id}")
    return MedicationCourseResponse.model_validate(db_course)


@router.get("/courses/{course_id}", response_model=MedicationCourseResponse)
async def get_course(course_id: int, db: Session = Depends(get_db)):
    """Get a specific medication course."""
    course = db.query(MedicationCourse).filter(
        and_(MedicationCourse.id == course_id, MedicationCourse.deleted_at.is_(None))
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    return MedicationCourseResponse.model_validate(course)


@router.put("/courses/{course_id}", response_model=MedicationCourseResponse)
async def update_course(
    course_id: int,
    course: MedicationCourseUpdate,
    db: Session = Depends(get_db),
):
    """Update a medication course."""
    db_course = db.query(MedicationCourse).filter(
        and_(MedicationCourse.id == course_id, MedicationCourse.deleted_at.is_(None))
    ).first()

    if not db_course:
        raise HTTPException(status_code=404, detail="Course not found")

    update_data = course.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_course, field, value)

    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    logger.info(f"Updated course {course_id}")
    return MedicationCourseResponse.model_validate(db_course)


@router.delete("/courses/{course_id}", status_code=204)
async def delete_course(course_id: int, db: Session = Depends(get_db)):
    """Soft delete a medication course."""
    db_course = db.query(MedicationCourse).filter(
        and_(MedicationCourse.id == course_id, MedicationCourse.deleted_at.is_(None))
    ).first()

    if not db_course:
        raise HTTPException(status_code=404, detail="Course not found")

    from datetime import datetime
    db_course.deleted_at = datetime.utcnow()
    db.add(db_course)
    db.commit()
    logger.info(f"Deleted course {course_id}")


@router.post("/courses/{course_id}/items", response_model=CourseItemResponse, status_code=201)
async def create_course_item(
    course_id: int,
    item: CourseItemCreate,
    db: Session = Depends(get_db),
):
    """Create a course item (medication in a course)."""
    course = db.query(MedicationCourse).filter(MedicationCourse.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    db_item = CourseItem(course_id=course_id, **item.model_dump(exclude={"dose_schedules"}))
    db.add(db_item)
    db.flush()

    for schedule_data in item.dose_schedules or []:
        db_schedule = DoseSchedule(course_item_id=db_item.id, **schedule_data.model_dump())
        db.add(db_schedule)

    db.commit()
    db.refresh(db_item)
    logger.info(f"Created course item {db_item.id} in course {course_id}")
    return CourseItemResponse.model_validate(db_item)


@router.get("/course-items/{item_id}", response_model=CourseItemResponse)
async def get_course_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific course item."""
    item = db.query(CourseItem).filter(
        and_(CourseItem.id == item_id, CourseItem.deleted_at.is_(None))
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Course item not found")

    return CourseItemResponse.model_validate(item)


@router.put("/course-items/{item_id}", response_model=CourseItemResponse)
async def update_course_item(
    item_id: int,
    item: CourseItemUpdate,
    db: Session = Depends(get_db),
):
    """Update a course item."""
    db_item = db.query(CourseItem).filter(
        and_(CourseItem.id == item_id, CourseItem.deleted_at.is_(None))
    ).first()

    if not db_item:
        raise HTTPException(status_code=404, detail="Course item not found")

    update_data = item.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)

    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    logger.info(f"Updated course item {item_id}")
    return CourseItemResponse.model_validate(db_item)


@router.delete("/course-items/{item_id}", status_code=204)
async def delete_course_item(item_id: int, db: Session = Depends(get_db)):
    """Soft delete a course item."""
    db_item = db.query(CourseItem).filter(
        and_(CourseItem.id == item_id, CourseItem.deleted_at.is_(None))
    ).first()

    if not db_item:
        raise HTTPException(status_code=404, detail="Course item not found")

    from datetime import datetime
    db_item.deleted_at = datetime.utcnow()
    db.add(db_item)
    db.commit()
    logger.info(f"Deleted course item {item_id}")
