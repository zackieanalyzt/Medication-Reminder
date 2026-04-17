from sqlalchemy import Column, BigInteger, String, Integer, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
import enum


class GenderEnum(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class Patient(Base, AuditMixin):
    __tablename__ = "patients"
    __table_args__ = ({"schema": "medication_reminder"},)

    id = Column(BigInteger, primary_key=True)
    full_name_th = Column(String, nullable=False)
    age = Column(Integer, nullable=True)
    gender = Column(SQLEnum(GenderEnum), nullable=True)

    medications = relationship("PatientMedication", back_populates="patient", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Patient(id={self.id}, full_name_th={self.full_name_th})>"
