from pydantic import BaseModel, Field
from datetime import datetime, date, time
from typing import Optional, List
from models.course import DosingTypeEnum, MealTypeEnum


class DoseScheduleBase(BaseModel):
    time_of_day: time
    meal_type: Optional[MealTypeEnum] = None


class DoseScheduleCreate(DoseScheduleBase):
    pass


class DoseScheduleResponse(DoseScheduleBase):
    id: int
    course_item_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CourseItemBase(BaseModel):
    medication_id: int
    dosing_type: DosingTypeEnum
    dose_amount: Optional[str] = None
    interval_hours: Optional[int] = None
    prn_condition_th: Optional[str] = None
    quantity_dispensed: Optional[str] = None
    administration_method_th: str
    instruction_th: Optional[str] = None
    administration_method_id: Optional[int] = None


class CourseItemCreate(CourseItemBase):
    dose_schedules: Optional[List[DoseScheduleCreate]] = []


class CourseItemUpdate(BaseModel):
    medication_id: Optional[int] = None
    dosing_type: Optional[DosingTypeEnum] = None
    dose_amount: Optional[str] = None
    interval_hours: Optional[int] = None
    prn_condition_th: Optional[str] = None
    quantity_dispensed: Optional[str] = None
    administration_method_th: Optional[str] = None
    instruction_th: Optional[str] = None
    administration_method_id: Optional[int] = None


class CourseItemResponse(CourseItemBase):
    id: int
    course_id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    deleted_at: Optional[datetime] = None
    dose_schedules: List[DoseScheduleResponse] = []

    class Config:
        from_attributes = True


class MedicationCourseBase(BaseModel):
    course_name_th: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    stop_condition_th: Optional[str] = None
    is_active: bool = True


class MedicationCourseCreate(MedicationCourseBase):
    patient_id: int
    course_items: Optional[List[CourseItemCreate]] = []


class MedicationCourseUpdate(BaseModel):
    course_name_th: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    stop_condition_th: Optional[str] = None
    is_active: Optional[bool] = None


class MedicationCourseResponse(MedicationCourseBase):
    id: int
    patient_id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    deleted_at: Optional[datetime] = None
    course_items: List[CourseItemResponse] = []

    class Config:
        from_attributes = True
