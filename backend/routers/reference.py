import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import DosageForm, Unit, AdministrationMethod, FrequencyPreset
from schemas.reference import (
    DosageFormResponse,
    UnitResponse,
    AdministrationMethodResponse,
    FrequencyPresetResponse,
)
from typing import List

router = APIRouter(prefix="/api/v1/reference", tags=["reference"])
logger = logging.getLogger(__name__)


@router.get("/dosage-forms", response_model=List[DosageFormResponse])
async def get_dosage_forms(db: Session = Depends(get_db)):
    """Get all dosage forms."""
    forms = db.query(DosageForm).all()
    return [DosageFormResponse.model_validate(f) for f in forms]


@router.get("/units", response_model=List[UnitResponse])
async def get_units(db: Session = Depends(get_db)):
    """Get all units."""
    units = db.query(Unit).all()
    return [UnitResponse.model_validate(u) for u in units]


@router.get("/administration-methods", response_model=List[AdministrationMethodResponse])
async def get_administration_methods(db: Session = Depends(get_db)):
    """Get all administration methods."""
    methods = db.query(AdministrationMethod).all()
    return [AdministrationMethodResponse.model_validate(m) for m in methods]


@router.get("/frequency-presets", response_model=List[FrequencyPresetResponse])
async def get_frequency_presets(db: Session = Depends(get_db)):
    """Get all frequency presets."""
    presets = db.query(FrequencyPreset).all()
    return [FrequencyPresetResponse.model_validate(p) for p in presets]
