import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from datetime import datetime, date

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from database import Base, get_db
from main import app
from models import (
    Patient,
    Medication,
    MedicationCourse,
    CourseItem,
    DoseSchedule,
    MedicationLog,
    DosageForm,
    Unit,
    AdministrationMethod,
    FrequencyPreset,
)
from models.patient import GenderEnum
from models.course import DosingTypeEnum, MealTypeEnum
from models.log import LogStatusEnum


@pytest.fixture(scope="session")
def db_engine():
    """Create test database engine."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def db_session(db_engine):
    """Create test database session."""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(autocommit=False, autoflush=False, bind=connection)()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """Create test client with test database."""
    def override_get_db():
        return db_session

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


@pytest.fixture
def sample_dosage_form(db_session):
    """Create sample dosage form."""
    form = DosageForm(code="tablet", name_th="ยาเม็ด")
    db_session.add(form)
    db_session.commit()
    return form


@pytest.fixture
def sample_unit(db_session):
    """Create sample unit."""
    unit = Unit(code="tablet", name_th="เม็ด")
    db_session.add(unit)
    db_session.commit()
    return unit


@pytest.fixture
def sample_administration_method(db_session):
    """Create sample administration method."""
    method = AdministrationMethod(code="oral", name_th="รับประทาน")
    db_session.add(method)
    db_session.commit()
    return method


@pytest.fixture
def sample_patient(db_session):
    """Create sample patient."""
    patient = Patient(
        full_name_th="สมชาย โชคดี",
        age=65,
        gender=GenderEnum.male,
    )
    db_session.add(patient)
    db_session.commit()
    return patient


@pytest.fixture
def sample_medication(db_session, sample_dosage_form, sample_unit):
    """Create sample medication."""
    med = Medication(
        name_th="พาราเซตามอล",
        dosage_form="ยาเม็ด",
        unit="เม็ด",
        strength="500mg",
        route="oral",
        dosage_form_id=sample_dosage_form.id,
        unit_id=sample_unit.id,
    )
    db_session.add(med)
    db_session.commit()
    return med


@pytest.fixture
def sample_course(db_session, sample_patient):
    """Create sample medication course."""
    course = MedicationCourse(
        patient_id=sample_patient.id,
        course_name_th="หลักสูตรยา 1",
        start_date=date.today(),
        is_active=True,
    )
    db_session.add(course)
    db_session.commit()
    return course


@pytest.fixture
def sample_course_item(db_session, sample_course, sample_medication, sample_administration_method):
    """Create sample course item."""
    item = CourseItem(
        course_id=sample_course.id,
        medication_id=sample_medication.id,
        dosing_type=DosingTypeEnum.fixed_time,
        dose_amount="1",
        administration_method_th="รับประทาน",
        administration_method_id=sample_administration_method.id,
    )
    db_session.add(item)
    db_session.commit()
    return item


@pytest.fixture
def sample_dose_schedule(db_session, sample_course_item):
    """Create sample dose schedule."""
    from datetime import time
    schedule = DoseSchedule(
        course_item_id=sample_course_item.id,
        time_of_day=time(8, 0),
        meal_type=MealTypeEnum.after_meal,
    )
    db_session.add(schedule)
    db_session.commit()
    return schedule


@pytest.fixture
def sample_medication_log(db_session, sample_course_item):
    """Create sample medication log."""
    log = MedicationLog(
        course_item_id=sample_course_item.id,
        scheduled_time=datetime.utcnow(),
        status=LogStatusEnum.taken,
    )
    db_session.add(log)
    db_session.commit()
    return log
