import pytest


class TestReferenceDataEndpoints:
    def test_get_dosage_forms(self, client):
        """Test getting dosage forms."""
        response = client.get("/api/v1/reference/dosage-forms")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_units(self, client):
        """Test getting units."""
        response = client.get("/api/v1/reference/units")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_administration_methods(self, client):
        """Test getting administration methods."""
        response = client.get("/api/v1/reference/administration-methods")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_frequency_presets(self, client):
        """Test getting frequency presets."""
        response = client.get("/api/v1/reference/frequency-presets")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
