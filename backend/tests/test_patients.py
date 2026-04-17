import pytest
from models.patient import GenderEnum


class TestPatientEndpoints:
    def test_create_patient(self, client):
        """Test creating a patient."""
        response = client.post(
            "/api/v1/patients",
            json={
                "full_name_th": "จำนวน ใจดี",
                "age": 70,
                "gender": "female",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["full_name_th"] == "จำนวน ใจดี"
        assert data["age"] == 70

    def test_list_patients(self, client, sample_patient):
        """Test listing patients."""
        response = client.get("/api/v1/patients")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert len(data["data"]) >= 1

    def test_list_patients_with_search(self, client, sample_patient):
        """Test searching patients by name."""
        response = client.get(f"/api/v1/patients?search={sample_patient.full_name_th}")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) > 0
        assert data["data"][0]["full_name_th"] == sample_patient.full_name_th

    def test_list_patients_with_pagination(self, client, sample_patient):
        """Test patient pagination."""
        response = client.get("/api/v1/patients?skip=0&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "skip" in data
        assert "limit" in data

    def test_get_patient(self, client, sample_patient):
        """Test getting a specific patient."""
        response = client.get(f"/api/v1/patients/{sample_patient.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_patient.id
        assert data["full_name_th"] == sample_patient.full_name_th

    def test_get_nonexistent_patient(self, client):
        """Test getting a nonexistent patient."""
        response = client.get("/api/v1/patients/99999")
        assert response.status_code == 404

    def test_update_patient(self, client, sample_patient):
        """Test updating a patient."""
        response = client.put(
            f"/api/v1/patients/{sample_patient.id}",
            json={
                "full_name_th": "สมชาย ปรับปรุง",
                "age": 66,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name_th"] == "สมชาย ปรับปรุง"
        assert data["age"] == 66

    def test_delete_patient(self, client, sample_patient):
        """Test soft deleting a patient."""
        response = client.delete(f"/api/v1/patients/{sample_patient.id}")
        assert response.status_code == 204

        # Verify soft delete by checking deleted_at
        response = client.get(f"/api/v1/patients/{sample_patient.id}")
        assert response.status_code == 404

    def test_invalid_patient_data(self, client):
        """Test validation of patient data."""
        response = client.post(
            "/api/v1/patients",
            json={
                "full_name_th": "",  # Required field
                "age": -5,  # Invalid age
            },
        )
        assert response.status_code == 422
