import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from utils.adherence import get_patient_adherence
from schemas.adherence import PatientAdherenceResponse

router = APIRouter(prefix="/api/v1", tags=["adherence"])
logger = logging.getLogger(__name__)


@router.get("/patients/{patient_id}/adherence", response_model=PatientAdherenceResponse)
async def get_patient_adherence_report(
    patient_id: int,
    db: Session = Depends(get_db),
    days: int = Query(7, ge=1, le=90),
):
    """Get medication adherence report for a patient."""
    from models import Patient

    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    adherence = get_patient_adherence(db, patient_id, days)
    return PatientAdherenceResponse(**adherence)
