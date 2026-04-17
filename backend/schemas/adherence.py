from pydantic import BaseModel
from typing import List, Optional


class AdherenceData(BaseModel):
    course_item_id: int
    total_scheduled: int
    taken: int
    skipped: int
    missed: int
    adherence_rate: float
    days: int


class PatientAdherenceResponse(BaseModel):
    patient_id: int
    total_medications: int
    total_scheduled: int
    total_taken: int
    overall_adherence_rate: float
    medications: List[AdherenceData]
    days: int
