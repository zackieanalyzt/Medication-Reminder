import pytest
from datetime import date, time


class TestCourseEndpoints:
    def test_create_course(self, client, sample_patient):
        """Test creating a medication course."""
        response = client.post(
            f"/api/v1/patients/{sample_patient.id}/courses",
            json={
                "course_name_th": "หลักสูตรยา 2",
                "start_date": str(date.today()),
                "is_active": True,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["course_name_th"] == "หลักสูตรยา 2"

    def test_list_patient_courses(self, client, sample_course, sample_patient):
        """Test listing courses for a patient."""
        response = client.get(f"/api/v1/patients/{sample_patient.id}/courses")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) > 0

    def test_get_course(self, client, sample_course):
        """Test getting a specific course."""
        response = client.get(f"/api/v1/courses/{sample_course.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_course.id

    def test_update_course(self, client, sample_course):
        """Test updating a course."""
        response = client.put(
            f"/api/v1/courses/{sample_course.id}",
            json={"is_active": False},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is False

    def test_delete_course(self, client, sample_course):
        """Test soft deleting a course."""
        response = client.delete(f"/api/v1/courses/{sample_course.id}")
        assert response.status_code == 204

    def test_create_course_item(self, client, sample_course, sample_medication):
        """Test adding medication to course."""
        response = client.post(
            f"/api/v1/courses/{sample_course.id}/items",
            json={
                "medication_id": sample_medication.id,
                "dosing_type": "fixed_time",
                "dose_amount": "1",
                "administration_method_th": "รับประทาน",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["medication_id"] == sample_medication.id

    def test_get_course_item(self, client, sample_course_item):
        """Test getting a course item."""
        response = client.get(f"/api/v1/course-items/{sample_course_item.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_course_item.id

    def test_update_course_item(self, client, sample_course_item):
        """Test updating a course item."""
        response = client.put(
            f"/api/v1/course-items/{sample_course_item.id}",
            json={"dose_amount": "2"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["dose_amount"] == "2"

    def test_delete_course_item(self, client, sample_course_item):
        """Test soft deleting a course item."""
        response = client.delete(f"/api/v1/course-items/{sample_course_item.id}")
        assert response.status_code == 204
