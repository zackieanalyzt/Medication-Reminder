from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from models.patient import GenderEnum


class PatientBase(BaseModel):
    full_name_th: str = Field(..., min_length=1)
    age: Optional[int] = Field(default=None, ge=0)
    gender: Optional[GenderEnum] = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    full_name_th: Optional[str] = Field(default=None, min_length=1)
    age: Optional[int] = Field(default=None, ge=0)
    gender: Optional[GenderEnum] = None


class PatientResponse(PatientBase):
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
