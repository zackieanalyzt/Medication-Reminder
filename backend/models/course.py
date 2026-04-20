from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin, TimestampMixin, BIGINT_PRIMARY_KEY, qualified_table_name, table_args_with_schema
import enum


class DosingTypeEnum(str, enum.Enum):
    fixed_per_day = "fixed_per_day"
    interval_hours = "interval_hours"
    fixed_time = "fixed_time"
    prn = "prn"


class MealTypeEnum(str, enum.Enum):
    before_meal = "before_meal"
    after_meal = "after_meal"
    bedtime = "bedtime"
    custom = "custom"


class AdministrationMethod(Base, TimestampMixin):
    __tablename__ = "administration_methods"
    __table_args__ = table_args_with_schema()

    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    name_th = Column(String, nullable=False)

    course_items = relationship("CourseItem", back_populates="administration_method")

    def __repr__(self):
        return f"<AdministrationMethod(code={self.code}, name_th={self.name_th})>"


class MedicationCourse(Base, AuditMixin):
    __tablename__ = "medication_courses"
    __table_args__ = table_args_with_schema()

    id = Column(BIGINT_PRIMARY_KEY, primary_key=True)
    patient_id = Column(BIGINT_PRIMARY_KEY, ForeignKey(qualified_table_name("patients.id"), ondelete="CASCADE"), nullable=False)
    course_name_th = Column(String, nullable=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    stop_condition_th = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

    patient = relationship("Patient")
    course_items = relationship("CourseItem", back_populates="course", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<MedicationCourse(id={self.id}, patient_id={self.patient_id})>"


class CourseItem(Base, AuditMixin):
    __tablename__ = "course_items"
    __table_args__ = table_args_with_schema()

    id = Column(BIGINT_PRIMARY_KEY, primary_key=True)
    course_id = Column(BIGINT_PRIMARY_KEY, ForeignKey(qualified_table_name("medication_courses.id"), ondelete="CASCADE"), nullable=False)
    medication_id = Column(BIGINT_PRIMARY_KEY, ForeignKey(qualified_table_name("medications.id")), nullable=False)
    dosing_type = Column(SQLEnum(DosingTypeEnum), nullable=False)
    dose_amount = Column(String, nullable=True)
    interval_hours = Column(Integer, nullable=True)
    prn_condition_th = Column(String, nullable=True)
    quantity_dispensed = Column(String, nullable=True)
    administration_method_th = Column(String, nullable=False)
    instruction_th = Column(String, nullable=True)
    administration_method_id = Column(Integer, ForeignKey(qualified_table_name("administration_methods.id")), nullable=True)

    course = relationship("MedicationCourse", back_populates="course_items")
    medication = relationship("Medication", back_populates="course_items")
    administration_method = relationship("AdministrationMethod", back_populates="course_items")
    dose_schedules = relationship("DoseSchedule", back_populates="course_item", cascade="all, delete-orphan")
    medication_logs = relationship("MedicationLog", back_populates="course_item", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CourseItem(id={self.id}, course_id={self.course_id})>"
