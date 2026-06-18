"""
Tests for the Flask API endpoints.
"""

import io
import json

import pytest

from app import app


@pytest.fixture
def client():
    """Return a test client for the app."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    """Test the /health endpoint."""

    def test_health_returns_200(self, client) -> None:
        """Health check should return 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_json(self, client) -> None:
        """Health check should return JSON with healthy status."""
        response = client.get("/health")
        data = json.loads(response.data)
        assert data["status"] == "healthy"


class TestUploadEndpoint:
    """Test the /upload_resume endpoint."""

    def test_missing_file_part(self, client) -> None:
        """Should return 400 if 'resume' part is missing."""
        response = client.post("/upload_resume", data={})
        assert response.status_code == 400

    def test_empty_filename(self, client) -> None:
        """Should return 400 if filename is empty."""
        data = {"resume": (io.BytesIO(b""), "")}
        response = client.post("/upload_resume", data=data)
        assert response.status_code == 400

    def test_invalid_extension(self, client) -> None:
        """Should return 400 if not a PDF."""
        data = {"resume": (io.BytesIO(b"fake txt content"), "test.txt")}
        response = client.post("/upload_resume", data=data)
        assert response.status_code == 400

    def test_successful_upload(self, client) -> None:
        """Valid PDF upload should return 200 and save file."""
        data = {"resume": (io.BytesIO(b"fake pdf content"), "test_resume.pdf")}
        response = client.post("/upload_resume", data=data)
        assert response.status_code == 200
        assert json.loads(response.data)["success"] is True


class TestAnalyzeEndpoint:
    """Test the /analyze endpoint."""

    def test_missing_content_type(self, client) -> None:
        """Should return 400 if not JSON."""
        response = client.post("/analyze", data="not json")
        assert response.status_code == 400

    def test_missing_required_skills(self, client) -> None:
        """Should return 400 if required_skills missing."""
        response = client.post("/analyze", json={})
        assert response.status_code == 400

    def test_empty_required_skills(self, client) -> None:
        """Should return 400 if required_skills is empty."""
        response = client.post("/analyze", json={"required_skills": []})
        assert response.status_code == 400


class TestErrorHandling:
    """Test global error handlers."""

    def test_404_endpoint(self, client) -> None:
        """Should return JSON for 404."""
        response = client.get("/does-not-exist")
        assert response.status_code == 404
        assert json.loads(response.data)["success"] is False

    def test_method_not_allowed(self, client) -> None:
        """Should return JSON for 405."""
        response = client.post("/")
        assert response.status_code == 405

    def test_index_page(self, client) -> None:
        """Should serve the UI dashboard."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"Resume Analyzer" in response.data
