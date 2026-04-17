import pytest


class TestPagination:
    def test_pagination_default_limit(self, client, sample_patient):
        """Test pagination with default limit."""
        response = client.get("/api/v1/patients")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 50  # default

    def test_pagination_custom_limit(self, client, sample_patient):
        """Test pagination with custom limit."""
        response = client.get("/api/v1/patients?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 10

    def test_pagination_max_limit(self, client, sample_patient):
        """Test pagination max limit enforcement."""
        response = client.get("/api/v1/patients?limit=500")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 200  # max

    def test_pagination_skip(self, client, sample_patient):
        """Test pagination skip parameter."""
        response = client.get("/api/v1/patients?skip=10&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert data["skip"] == 10

    def test_sorting_ascending(self, client, sample_patient):
        """Test sorting ascending."""
        response = client.get("/api/v1/patients?sort=created_at")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) > 0

    def test_sorting_descending(self, client, sample_patient):
        """Test sorting descending."""
        response = client.get("/api/v1/patients?sort=-created_at")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) > 0
