import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import get_db
from models import PatientMedication, DoseTime
from schemas.patient_medication import (
    PatientMedicationCreate,
    PatientMedicationUpdate,
    PatientMedicationResponse,
)
from typing import Optional
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/patients", tags=["patient-medications"])
logger = logging.getLogger(__name__)


@router.get("/{patient_id}/medications", response_model=dict)
async def list_patient_medications(
    patient_id: int,
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """List medications for a patient."""
    query = db.query(PatientMedication).filter(
        and_(
            PatientMedication.patient_id == patient_id,
            PatientMedication.deleted_at.is_(None),
        )
    )

    total = query.count()
    medications = query.offset(skip).limit(limit).all()

    return {
        "data": [PatientMedicationResponse.model_validate(m) for m in medications],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.post("/{patient_id}/medications", response_model=PatientMedicationResponse, status_code=201)
async def create_patient_medication(
    patient_id: int,
    med: PatientMedicationCreate,
    db: Session = Depends(get_db),
):
    """Create a medication for a patient."""
    db_med = PatientMedication(
        patient_id=patient_id,
        **med.model_dump(exclude={"dose_times"})
    )
    db.add(db_med)
    db.flush()

    for dose_time_data in med.dose_times or []:
        db_dose_time = DoseTime(
            patient_medication_id=db_med.id,
            **dose_time_data.model_dump()
        )
        db.add(db_dose_time)

    db.commit()
    db.refresh(db_med)
    logger.info(f"Created medication {db_med.id} for patient {patient_id}")
    return PatientMedicationResponse.model_validate(db_med)


@router.get("/{patient_id}/medications/{medication_id}", response_model=PatientMedicationResponse)
async def get_medication(
    patient_id: int,
    medication_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific medication for a patient."""
    med = db.query(PatientMedication).filter(
        and_(
            PatientMedication.id == medication_id,
            PatientMedication.patient_id == patient_id,
            PatientMedication.deleted_at.is_(None)
        )
    ).first()

    if not med:
        raise HTTPException(status_code=404, detail="Medication not found")

    return PatientMedicationResponse.model_validate(med)


@router.put("/{patient_id}/medications/{medication_id}", response_model=PatientMedicationResponse)
async def update_medication(
    patient_id: int,
    medication_id: int,
    med: PatientMedicationUpdate,
    db: Session = Depends(get_db),
):
    """Update a medication."""
    db_med = db.query(PatientMedication).filter(
        and_(
            PatientMedication.id == medication_id,
            PatientMedication.patient_id == patient_id,
            PatientMedication.deleted_at.is_(None)
        )
    ).first()

    if not db_med:
        raise HTTPException(status_code=404, detail="Medication not found")

    for key, value in med.model_dump(exclude_unset=True).items():
        setattr(db_med, key, value)

    db.commit()
    db.refresh(db_med)
    return PatientMedicationResponse.model_validate(db_med)


@router.delete("/{patient_id}/medications/{medication_id}", status_code=204)
async def delete_medication(
    patient_id: int,
    medication_id: int,
    db: Session = Depends(get_db)
):
    """Soft delete a medication."""
    db_med = db.query(PatientMedication).filter(
        and_(
            PatientMedication.id == medication_id,
            PatientMedication.patient_id == patient_id,
            PatientMedication.deleted_at.is_(None)
        )
    ).first()

    if not db_med:
        raise HTTPException(status_code=404, detail="Medication not found")

    db_med.deleted_at = datetime.utcnow()
    db.commit()
    logger.info(f"Deleted medication {medication_id}")
