import pytest
from datetime import datetime


class TestMedicationLogEndpoints:
    def test_create_log(self, client, sample_course_item):
        """Test creating a medication log."""
        response = client.post(
            f"/api/v1/course-items/{sample_course_item.id}/logs",
            json={
                "scheduled_time": datetime.utcnow().isoformat(),
                "status": "taken",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "taken"

    def test_list_logs(self, client, sample_course_item, sample_medication_log):
        """Test listing medication logs."""
        response = client.get(f"/api/v1/course-items/{sample_course_item.id}/logs")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data

    def test_filter_logs_by_status(self, client, sample_course_item, sample_medication_log):
        """Test filtering logs by status."""
        response = client.get(f"/api/v1/course-items/{sample_course_item.id}/logs?status=taken")
        assert response.status_code == 200
        data = response.json()
        if len(data["data"]) > 0:
            assert all(log["status"] == "taken" for log in data["data"])

    def test_get_log(self, client, sample_medication_log):
        """Test getting a specific log."""
        response = client.get(f"/api/v1/logs/{sample_medication_log.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_medication_log.id

    def test_update_log(self, client, sample_medication_log):
        """Test updating a log."""
        response = client.put(
            f"/api/v1/logs/{sample_medication_log.id}",
            json={"status": "skipped"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "skipped"

    def test_delete_log(self, client, sample_medication_log):
        """Test deleting a log."""
        response = client.delete(f"/api/v1/logs/{sample_medication_log.id}")
        assert response.status_code == 204

    def test_log_pagination(self, client, sample_course_item):
        """Test log pagination."""
        response = client.get(
            f"/api/v1/course-items/{sample_course_item.id}/logs?skip=0&limit=10"
        )
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "skip" in data
        assert "limit" in data
