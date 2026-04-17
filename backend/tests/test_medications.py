import pytest


class TestMedicationEndpoints:
    def test_create_medication(self, client):
        """Test creating a medication."""
        response = client.post(
            "/api/v1/medications",
            json={
                "name_th": "แอสไพรין",
                "dosage_form": "ยาเม็ด",
                "strength": "100mg",
                "route": "oral",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name_th"] == "แอสไพรין"

    def test_list_medications(self, client, sample_medication):
        """Test listing medications."""
        response = client.get("/api/v1/medications")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data

    def test_search_medications(self, client, sample_medication):
        """Test searching medications."""
        response = client.get(f"/api/v1/medications?search=พาราเซตามอล")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) > 0

    def test_get_medication(self, client, sample_medication):
        """Test getting a specific medication."""
        response = client.get(f"/api/v1/medications/{sample_medication.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_medication.id

    def test_update_medication(self, client, sample_medication):
        """Test updating a medication."""
        response = client.put(
            f"/api/v1/medications/{sample_medication.id}",
            json={"strength": "1000mg"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["strength"] == "1000mg"

    def test_delete_medication(self, client, sample_medication):
        """Test soft deleting a medication."""
        response = client.delete(f"/api/v1/medications/{sample_medication.id}")
        assert response.status_code == 204

    def test_medication_not_found(self, client):
        """Test medication not found."""
        response = client.get("/api/v1/medications/99999")
        assert response.status_code == 404
