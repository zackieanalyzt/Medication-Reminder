from sqlalchemy import Column, BigInteger, Integer, String, ForeignKey, Time, Enum as SQLEnum, Numeric, LargeBinary
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
import enum


class MealTypeEnum(str, enum.Enum):
    before_meal = "before_meal"
    after_meal = "after_meal"
    bedtime = "bedtime"
    custom = "custom"


class DoseTime(Base):
    __tablename__ = "dose_times"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    patient_medication_id = Column(BigInteger, ForeignKey("medication_reminder.patient_medications.id", ondelete="CASCADE"), nullable=False)
    time_of_day = Column(Time, nullable=False)
    meal_type = Column(SQLEnum(MealTypeEnum), nullable=True)

    patient_medication = relationship("PatientMedication", back_populates="dose_times")

    def __repr__(self):
        return f"<DoseTime(time={self.time_of_day}, meal={self.meal_type})>"


class PatientMedication(Base, AuditMixin):
    __tablename__ = "patient_medications"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    patient_id = Column(BigInteger, ForeignKey("medication_reminder.patients.id", ondelete="CASCADE"), nullable=False)
    medication_name_th = Column(String, nullable=False)
    strength = Column(String, nullable=True)
    dosage_form = Column(String, nullable=True)
    dose_amount = Column(String, nullable=True)
    quantity_received = Column(Numeric(10, 2), nullable=True)
    frequency_per_day = Column(Integer, nullable=True)
    instruction_th = Column(String, nullable=True)
    start_date = Column(String, nullable=True)

    patient = relationship("Patient", back_populates="medications")
    dose_times = relationship("DoseTime", back_populates="patient_medication", cascade="all, delete-orphan")
    medication_images = relationship("MedicationImage", back_populates="patient_medication", cascade="all, delete-orphan")
    medication_logs = relationship("MedicationLog", back_populates="patient_medication", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PatientMedication(id={self.id}, medication_name_th={self.medication_name_th})>"


class MedicationImage(Base):
    __tablename__ = "medication_images"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    patient_medication_id = Column(BigInteger, ForeignKey("medication_reminder.patient_medications.id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String(500), nullable=True)
    image_data = Column(LargeBinary, nullable=True)

    patient_medication = relationship("PatientMedication", back_populates="medication_images")

    def __repr__(self):
        return f"<MedicationImage(id={self.id})>"
