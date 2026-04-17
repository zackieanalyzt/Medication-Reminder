import pytest
from datetime import datetime, timedelta
from models.log import LogStatusEnum
from utils.adherence import calculate_adherence, get_patient_adherence


class TestAdherenceCalculation:
    def test_calculate_adherence_all_taken(self, db_session, sample_course_item):
        """Test adherence calculation when all taken."""
        now = datetime.utcnow()
        for i in range(7):
            log = __import__('models').MedicationLog(
                course_item_id=sample_course_item.id,
                scheduled_time=now - timedelta(days=i),
                status=LogStatusEnum.taken,
            )
            db_session.add(log)
        db_session.commit()

        adherence = calculate_adherence(db_session, sample_course_item.id, days=7)
        assert adherence["adherence_rate"] == 100.0
        assert adherence["taken"] == 7

    def test_calculate_adherence_mixed(self, db_session, sample_course_item):
        """Test adherence calculation with mixed status."""
        now = datetime.utcnow()
        for i in range(7):
            status = LogStatusEnum.taken if i < 5 else LogStatusEnum.skipped
            log = __import__('models').MedicationLog(
                course_item_id=sample_course_item.id,
                scheduled_time=now - timedelta(days=i),
                status=status,
            )
            db_session.add(log)
        db_session.commit()

        adherence = calculate_adherence(db_session, sample_course_item.id, days=7)
        assert adherence["taken"] == 5
        assert adherence["skipped"] == 2
        assert adherence["adherence_rate"] == pytest.approx(71.43, rel=0.1)

    def test_calculate_adherence_no_logs(self, db_session, sample_course_item):
        """Test adherence calculation with no logs."""
        adherence = calculate_adherence(db_session, sample_course_item.id, days=7)
        assert adherence["total_scheduled"] == 0
        assert adherence["adherence_rate"] == 0.0

    def test_get_patient_adherence(self, db_session, sample_patient, sample_course_item):
        """Test overall patient adherence."""
        now = datetime.utcnow()
        for i in range(7):
            log = __import__('models').MedicationLog(
                course_item_id=sample_course_item.id,
                scheduled_time=now - timedelta(days=i),
                status=LogStatusEnum.taken,
            )
            db_session.add(log)
        db_session.commit()

        adherence = get_patient_adherence(db_session, sample_patient.id, days=7)
        assert adherence["patient_id"] == sample_patient.id
        assert adherence["overall_adherence_rate"] == 100.0

    def test_get_patient_adherence_no_medications(self, db_session, sample_patient):
        """Test patient adherence with no medications."""
        adherence = get_patient_adherence(db_session, sample_patient.id, days=7)
        assert adherence["total_medications"] == 0
        assert adherence["overall_adherence_rate"] == 0.0
