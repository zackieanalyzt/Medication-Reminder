from sqlalchemy import Column, Integer, Time, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, TimestampMixin, BIGINT_PRIMARY_KEY, qualified_table_name, table_args_with_schema
from models.course import MealTypeEnum


class DoseSchedule(Base, TimestampMixin):
    __tablename__ = "dose_schedules"
    __table_args__ = table_args_with_schema()

    id = Column(BIGINT_PRIMARY_KEY, primary_key=True)
    course_item_id = Column(BIGINT_PRIMARY_KEY, ForeignKey(qualified_table_name("course_items.id"), ondelete="CASCADE"), nullable=False)
    time_of_day = Column(Time, nullable=False)
    meal_type = Column(SQLEnum(MealTypeEnum), nullable=True)

    course_item = relationship("CourseItem", back_populates="dose_schedules")

    def __repr__(self):
        return f"<DoseSchedule(id={self.id}, time_of_day={self.time_of_day})>"


class FrequencyPreset(Base, TimestampMixin):
    __tablename__ = "frequency_presets"
    __table_args__ = table_args_with_schema()

    id = Column(Integer, primary_key=True)
    times_per_day = Column(Integer, nullable=False)
    description_th = Column(String, nullable=True)

    def __repr__(self):
        return f"<FrequencyPreset(times_per_day={self.times_per_day})>"
