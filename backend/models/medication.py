from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin, TimestampMixin, BIGINT_PRIMARY_KEY, qualified_table_name, table_args_with_schema


class DosageForm(Base, TimestampMixin):
    __tablename__ = "dosage_forms"
    __table_args__ = table_args_with_schema()

    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    name_th = Column(String, nullable=False)

    medications = relationship("Medication", back_populates="dosage_form_rel")

    def __repr__(self):
        return f"<DosageForm(code={self.code}, name_th={self.name_th})>"


class Unit(Base, TimestampMixin):
    __tablename__ = "units"
    __table_args__ = table_args_with_schema()

    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    name_th = Column(String, nullable=False)

    medications = relationship("Medication", back_populates="unit_rel")

    def __repr__(self):
        return f"<Unit(code={self.code}, name_th={self.name_th})>"


class Medication(Base, AuditMixin):
    __tablename__ = "medications"
    __table_args__ = table_args_with_schema()

    id = Column(BIGINT_PRIMARY_KEY, primary_key=True)
    name_th = Column(String, nullable=False)
    dosage_form = Column(String, nullable=True)
    unit = Column(String, nullable=True)
    strength = Column(String, nullable=True)
    route = Column(String, nullable=True)
    image_url = Column(String(500), nullable=True)
    blister_front_url = Column(String(500), nullable=True)
    blister_back_url = Column(String(500), nullable=True)
    note_th = Column(String, nullable=True)
    dosage_form_id = Column(Integer, ForeignKey(qualified_table_name("dosage_forms.id")), nullable=True)
    unit_id = Column(Integer, ForeignKey(qualified_table_name("units.id")), nullable=True)

    dosage_form_rel = relationship("DosageForm", back_populates="medications", foreign_keys=[dosage_form_id])
    unit_rel = relationship("Unit", back_populates="medications", foreign_keys=[unit_id])
    course_items = relationship("CourseItem", back_populates="medication")

    def __repr__(self):
        return f"<Medication(id={self.id}, name_th={self.name_th})>"
