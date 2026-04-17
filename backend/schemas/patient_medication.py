from pydantic import BaseModel
from datetime import datetime, time
from typing import Optional, List
from models.patient_medication import MealTypeEnum


class DoseTimeBase(BaseModel):
    time_of_day: time
    meal_type: Optional[MealTypeEnum] = None


class DoseTimeCreate(DoseTimeBase):
    pass


class DoseTimeResponse(DoseTimeBase):
    id: int

    class Config:
        from_attributes = True


class PatientMedicationBase(BaseModel):
    medication_name_th: str
    strength: Optional[str] = None
    dosage_form: Optional[str] = None
    dose_amount: Optional[str] = None
    quantity_received: Optional[float] = None
    frequency_per_day: Optional[int] = None
    instruction_th: Optional[str] = None
    start_date: Optional[str] = None


class PatientMedicationCreate(PatientMedicationBase):
    dose_times: Optional[List[DoseTimeCreate]] = []


class PatientMedicationUpdate(BaseModel):
    medication_name_th: Optional[str] = None
    strength: Optional[str] = None
    dosage_form: Optional[str] = None
    dose_amount: Optional[str] = None
    quantity_received: Optional[float] = None
    frequency_per_day: Optional[int] = None
    instruction_th: Optional[str] = None
    start_date: Optional[str] = None


class PatientMedicationResponse(PatientMedicationBase):
    id: int
    patient_id: int
    created_at: datetime
    updated_at: datetime
    dose_times: List[DoseTimeResponse] = []

    class Config:
        from_attributes = True
