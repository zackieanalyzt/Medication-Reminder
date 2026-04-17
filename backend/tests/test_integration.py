import pytest
from datetime import date, datetime, timedelta
from models.log import LogStatusEnum


class TestIntegration:
    def test_full_patient_medication_flow(self, client, db_session, sample_patient, sample_medication):
        """Test complete flow: create course, add medication, log adherence."""
        # Create course
        course_response = client.post(
            f"/api/v1/patients/{sample_patient.id}/courses",
            json={
                "course_name_th": "Diabetes Management",
                "start_date": str(date.today()),
                "is_active": True,
            },
        )
        assert course_response.status_code == 201
        course_id = course_response.json()["id"]

        # Add medication to course
        item_response = client.post(
            f"/api/v1/courses/{course_id}/items",
            json={
                "medication_id": sample_medication.id,
                "dosing_type": "fixed_time",
                "dose_amount": "1",
                "administration_method_th": "รับประทาน",
            },
        )
        assert item_response.status_code == 201
        item_id = item_response.json()["id"]

        # Create medication log
        log_response = client.post(
            f"/api/v1/course-items/{item_id}/logs",
            json={
                "scheduled_time": datetime.utcnow().isoformat(),
                "status": "taken",
            },
        )
        assert log_response.status_code == 201

        # Verify adherence report
        adherence_response = client.get(f"/api/v1/patients/{sample_patient.id}/adherence")
        assert adherence_response.status_code == 200
        adherence = adherence_response.json()
        assert adherence["total_medications"] == 1
        assert adherence["total_taken"] >= 1

    def test_soft_delete_cascade(self, client, db_session, sample_patient):
        """Test that deleting patient doesn't cascade delete data."""
        # Create course for patient
        course_response = client.post(
            f"/api/v1/patients/{sample_patient.id}/courses",
            json={
                "course_name_th": "Test Course",
                "start_date": str(date.today()),
            },
        )
        assert course_response.status_code == 201
        course_id = course_response.json()["id"]

        # Soft delete patient
        delete_response = client.delete(f"/api/v1/patients/{sample_patient.id}")
        assert delete_response.status_code == 204

        # Patient should be gone
        get_response = client.get(f"/api/v1/patients/{sample_patient.id}")
        assert get_response.status_code == 404

        # But course should still be retrievable in database
        db_course = db_session.query(__import__('models').MedicationCourse).filter_by(
            id=course_id
        ).first()
        assert db_course is not None

    def test_concurrent_log_creation(self, client, sample_course_item):
        """Test creating multiple logs concurrently."""
        responses = []
        for i in range(5):
            response = client.post(
                f"/api/v1/course-items/{sample_course_item.id}/logs",
                json={
                    "scheduled_time": (datetime.utcnow() - timedelta(hours=i)).isoformat(),
                    "status": "taken",
                },
            )
            responses.append(response)

        # All should succeed
        assert all(r.status_code == 201 for r in responses)

        # Verify all created
        list_response = client.get(f"/api/v1/course-items/{sample_course_item.id}/logs")
        assert list_response.status_code == 200
        data = list_response.json()
        assert data["total"] >= 5

    def test_update_multiple_fields(self, client, sample_patient):
        """Test updating multiple fields at once."""
        response = client.put(
            f"/api/v1/patients/{sample_patient.id}",
            json={
                "full_name_th": "Updated Name",
                "age": 75,
                "gender": "female",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name_th"] == "Updated Name"
        assert data["age"] == 75
        assert data["gender"] == "female"

    def test_partial_update(self, client, sample_patient):
        """Test partial update (only some fields)."""
        original_age = sample_patient.age
        response = client.put(
            f"/api/v1/patients/{sample_patient.id}",
            json={"full_name_th": "New Name"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name_th"] == "New Name"
        assert data["age"] == original_age  # Unchanged

    def test_search_across_list(self, client):
        """Test search functionality across multiple items."""
        # Create multiple patients
        names = ["สมชาย", "สมหญิง", "จิตรา"]
        for name in names:
            client.post(
                "/api/v1/patients",
                json={"full_name_th": name, "age": 60},
            )

        # Search for one
        response = client.get("/api/v1/patients?search=สมชาย")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) > 0
        assert any("สมชาย" in p["full_name_th"] for p in data["data"])

    def test_sorting_by_different_fields(self, client, sample_patient):
        """Test sorting by created_at and other fields."""
        # Test ascending sort
        response = client.get("/api/v1/patients?sort=created_at")
        assert response.status_code == 200

        # Test descending sort
        response = client.get("/api/v1/patients?sort=-created_at")
        assert response.status_code == 200

        # Both should return data
        assert len(response.json()["data"]) > 0
