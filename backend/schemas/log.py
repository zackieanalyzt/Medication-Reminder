from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from models.log import LogStatusEnum


class MedicationLogBase(BaseModel):
    scheduled_time: Optional[datetime] = None
    taken_at: Optional[datetime] = None
    status: Optional[LogStatusEnum] = None
    note_th: Optional[str] = None


class MedicationLogCreate(MedicationLogBase):
    pass


class MedicationLogUpdate(BaseModel):
    scheduled_time: Optional[datetime] = None
    taken_at: Optional[datetime] = None
    status: Optional[LogStatusEnum] = None
    note_th: Optional[str] = None


class MedicationLogResponse(MedicationLogBase):
    id: int
    course_item_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
