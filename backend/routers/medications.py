import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import get_db
from models import Medication
from schemas.medication import MedicationCreate, MedicationUpdate, MedicationResponse
from typing import Optional

router = APIRouter(prefix="/api/v1/medications", tags=["medications"])
logger = logging.getLogger(__name__)


@router.get("", response_model=dict)
async def list_medications(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(None, min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    sort: Optional[str] = Query("-created_at", regex="^-?[a-z_]+$"),
):
    """List medications with pagination, search, and sorting."""
    query = db.query(Medication).filter(Medication.deleted_at.is_(None))

    if search:
        query = query.filter(Medication.name_th.ilike(f"%{search}%"))

    sort_field = sort.lstrip("-")
    sort_desc = sort.startswith("-")

    if hasattr(Medication, sort_field):
        order_by = getattr(Medication, sort_field)
        if sort_desc:
            order_by = order_by.desc()
        query = query.order_by(order_by)

    total = query.count()
    medications = query.offset(skip).limit(limit).all()

    return {
        "data": [MedicationResponse.model_validate(m) for m in medications],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.post("", response_model=MedicationResponse, status_code=201)
async def create_medication(
    medication: MedicationCreate, db: Session = Depends(get_db)
):
    """Create a new medication."""
    db_medication = Medication(**medication.model_dump())
    db.add(db_medication)
    db.commit()
    db.refresh(db_medication)
    logger.info(f"Created medication {db_medication.id}")
    return MedicationResponse.model_validate(db_medication)


@router.get("/{medication_id}", response_model=MedicationResponse)
async def get_medication(medication_id: int, db: Session = Depends(get_db)):
    """Get a specific medication."""
    medication = db.query(Medication).filter(
        and_(Medication.id == medication_id, Medication.deleted_at.is_(None))
    ).first()

    if not medication:
        raise HTTPException(status_code=404, detail="Medication not found")

    return MedicationResponse.model_validate(medication)


@router.put("/{medication_id}", response_model=MedicationResponse)
async def update_medication(
    medication_id: int,
    medication: MedicationUpdate,
    db: Session = Depends(get_db),
):
    """Update a medication."""
    db_medication = db.query(Medication).filter(
        and_(Medication.id == medication_id, Medication.deleted_at.is_(None))
    ).first()

    if not db_medication:
        raise HTTPException(status_code=404, detail="Medication not found")

    update_data = medication.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_medication, field, value)

    db.add(db_medication)
    db.commit()
    db.refresh(db_medication)
    logger.info(f"Updated medication {medication_id}")
    return MedicationResponse.model_validate(db_medication)


@router.delete("/{medication_id}", status_code=204)
async def delete_medication(medication_id: int, db: Session = Depends(get_db)):
    """Soft delete a medication."""
    db_medication = db.query(Medication).filter(
        and_(Medication.id == medication_id, Medication.deleted_at.is_(None))
    ).first()

    if not db_medication:
        raise HTTPException(status_code=404, detail="Medication not found")

    from datetime import datetime
    db_medication.deleted_at = datetime.utcnow()
    db.add(db_medication)
    db.commit()
    logger.info(f"Deleted medication {medication_id}")
