from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MedicationBase(BaseModel):
    name_th: str
    dosage_form: Optional[str] = None
    unit: Optional[str] = None
    strength: Optional[str] = None
    route: Optional[str] = None
    image_url: Optional[str] = None
    blister_front_url: Optional[str] = None
    blister_back_url: Optional[str] = None
    note_th: Optional[str] = None


class MedicationCreate(MedicationBase):
    pass


class MedicationUpdate(BaseModel):
    name_th: Optional[str] = None
    dosage_form: Optional[str] = None
    unit: Optional[str] = None
    strength: Optional[str] = None
    route: Optional[str] = None
    image_url: Optional[str] = None
    blister_front_url: Optional[str] = None
    blister_back_url: Optional[str] = None
    note_th: Optional[str] = None


class MedicationResponse(MedicationBase):
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
