from sqlalchemy import Column, Integer, BigInteger, Time, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, TimestampMixin
from models.course import MealTypeEnum


class DoseSchedule(Base, TimestampMixin):
    __tablename__ = "dose_schedules"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    course_item_id = Column(BigInteger, ForeignKey("medication_reminder.course_items.id", ondelete="CASCADE"), nullable=False)
    time_of_day = Column(Time, nullable=False)
    meal_type = Column(SQLEnum(MealTypeEnum), nullable=True)

    course_item = relationship("CourseItem", back_populates="dose_schedules")

    def __repr__(self):
        return f"<DoseSchedule(id={self.id}, time_of_day={self.time_of_day})>"


class FrequencyPreset(Base, TimestampMixin):
    __tablename__ = "frequency_presets"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(Integer, primary_key=True)
    times_per_day = Column(Integer, nullable=False)
    description_th = Column(String, nullable=True)

    def __repr__(self):
        return f"<FrequencyPreset(times_per_day={self.times_per_day})>"
