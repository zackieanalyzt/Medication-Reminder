import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import get_db
from models import Patient
from schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from typing import List, Optional

router = APIRouter(prefix="/api/v1/patients", tags=["patients"])
logger = logging.getLogger(__name__)


@router.get("", response_model=dict)
async def list_patients(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(None, min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1),
    sort: Optional[str] = Query("-created_at", regex="^-?[a-z_]+$"),
):
    """List patients with pagination, search, and sorting."""
    limit = min(limit, 200)
    query = db.query(Patient).filter(Patient.deleted_at.is_(None))

    if search:
        query = query.filter(Patient.full_name_th.ilike(f"%{search}%"))

    sort_field = sort.lstrip("-")
    sort_desc = sort.startswith("-")

    if hasattr(Patient, sort_field):
        order_by = getattr(Patient, sort_field)
        if sort_desc:
            order_by = order_by.desc()
        query = query.order_by(order_by)

    total = query.count()
    patients = query.offset(skip).limit(limit).all()

    return {
        "data": [PatientResponse.model_validate(p) for p in patients],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.post("", response_model=PatientResponse, status_code=201)
async def create_patient(patient: PatientCreate, db: Session = Depends(get_db)):
    """Create a new patient."""
    db_patient = Patient(**patient.model_dump())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    logger.info(f"Created patient {db_patient.id}")
    return PatientResponse.model_validate(db_patient)


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(patient_id: int, db: Session = Depends(get_db)):
    """Get a specific patient."""
    patient = db.query(Patient).filter(
        and_(Patient.id == patient_id, Patient.deleted_at.is_(None))
    ).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return PatientResponse.model_validate(patient)


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: int, patient: PatientUpdate, db: Session = Depends(get_db)
):
    """Update a patient."""
    db_patient = db.query(Patient).filter(
        and_(Patient.id == patient_id, Patient.deleted_at.is_(None))
    ).first()

    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    update_data = patient.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_patient, field, value)

    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    logger.info(f"Updated patient {patient_id}")
    return PatientResponse.model_validate(db_patient)


@router.delete("/{patient_id}", status_code=204)
async def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    """Soft delete a patient."""
    db_patient = db.query(Patient).filter(
        and_(Patient.id == patient_id, Patient.deleted_at.is_(None))
    ).first()

    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    from datetime import datetime
    db_patient.deleted_at = datetime.utcnow()
    db.add(db_patient)
    db.commit()
    logger.info(f"Deleted patient {patient_id}")
