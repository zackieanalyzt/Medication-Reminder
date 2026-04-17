import logging
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import DosageForm, Unit, AdministrationMethod, FrequencyPreset

logger = logging.getLogger(__name__)


def seed_reference_data(db: Session):
    dosage_forms = [
        {"code": "tablet", "name_th": "ยาเม็ด"},
        {"code": "capsule", "name_th": "แคปซูล"},
        {"code": "syrup", "name_th": "ยาน้ำ"},
        {"code": "cream", "name_th": "ยาครีม"},
        {"code": "ointment", "name_th": "ยาขี้ผึ้ง"},
        {"code": "eye_drop", "name_th": "ยาหยอดตา"},
        {"code": "inhaler", "name_th": "ยาพ่น"},
    ]

    units = [
        {"code": "tablet", "name_th": "เม็ด"},
        {"code": "capsule", "name_th": "แคปซูล"},
        {"code": "ml", "name_th": "มิลลิลิตร"},
        {"code": "cc", "name_th": "ซีซี"},
        {"code": "tsp", "name_th": "ช้อนชา"},
        {"code": "tbsp", "name_th": "ช้อนโต๊ะ"},
        {"code": "drop", "name_th": "หยด"},
    ]

    methods = [
        {"code": "oral", "name_th": "รับประทาน"},
        {"code": "topical", "name_th": "ทา"},
        {"code": "ophthalmic", "name_th": "หยอดตา"},
        {"code": "inhalation", "name_th": "พ่น"},
        {"code": "nasal", "name_th": "พ่นจมูก"},
    ]

    presets = [
        {"times_per_day": 1, "description_th": "วันละ 1 ครั้ง"},
        {"times_per_day": 2, "description_th": "วันละ 2 ครั้ง"},
        {"times_per_day": 3, "description_th": "วันละ 3 ครั้ง"},
        {"times_per_day": 4, "description_th": "วันละ 4 ครั้ง"},
    ]

    for form in dosage_forms:
        if not db.query(DosageForm).filter_by(code=form["code"]).first():
            db.add(DosageForm(**form))
    db.commit()
    logger.info(f"Seeded {len(dosage_forms)} dosage forms")

    for unit in units:
        if not db.query(Unit).filter_by(code=unit["code"]).first():
            db.add(Unit(**unit))
    db.commit()
    logger.info(f"Seeded {len(units)} units")

    for method in methods:
        if not db.query(AdministrationMethod).filter_by(code=method["code"]).first():
            db.add(AdministrationMethod(**method))
    db.commit()
    logger.info(f"Seeded {len(methods)} administration methods")

    for preset in presets:
        if not db.query(FrequencyPreset).filter_by(times_per_day=preset["times_per_day"]).first():
            db.add(FrequencyPreset(**preset))
    db.commit()
    logger.info(f"Seeded {len(presets)} frequency presets")


def init_db():
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

    db = SessionLocal()
    try:
        seed_reference_data(db)
        logger.info("Database initialization complete")
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
