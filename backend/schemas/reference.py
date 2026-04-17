from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DosageFormResponse(BaseModel):
    id: int
    code: str
    name_th: str
    created_at: datetime

    class Config:
        from_attributes = True


class UnitResponse(BaseModel):
    id: int
    code: str
    name_th: str
    created_at: datetime

    class Config:
        from_attributes = True


class AdministrationMethodResponse(BaseModel):
    id: int
    code: str
    name_th: str
    created_at: datetime

    class Config:
        from_attributes = True


class FrequencyPresetResponse(BaseModel):
    id: int
    times_per_day: int
    description_th: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
