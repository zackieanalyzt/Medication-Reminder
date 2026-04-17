from sqlalchemy import Column, BigInteger, DateTime, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, TimestampMixin
import enum


class LogStatusEnum(str, enum.Enum):
    taken = "taken"
    skipped = "skipped"
    missed = "missed"


class MedicationLog(Base, TimestampMixin):
    __tablename__ = "medication_logs"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    patient_medication_id = Column(BigInteger, ForeignKey("medication_reminder.patient_medications.id", ondelete="CASCADE"), nullable=False)
    dose_time_id = Column(BigInteger, ForeignKey("medication_reminder.dose_times.id"), nullable=True)
    scheduled_time = Column(DateTime, nullable=True)
    taken_at = Column(DateTime, nullable=True)
    status = Column(SQLEnum(LogStatusEnum), nullable=True)
    note_th = Column(String, nullable=True)

    patient_medication = relationship("PatientMedication", back_populates="medication_logs")

    def __repr__(self):
        return f"<MedicationLog(id={self.id}, patient_medication_id={self.patient_medication_id}, status={self.status})>"
