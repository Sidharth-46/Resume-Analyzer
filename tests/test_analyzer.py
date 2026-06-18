"""
Tests for the Analyzer module.
"""

import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analyzer import Analyzer


@pytest.fixture
def analyzer():
    """Return a fresh Analyzer instance."""
    return Analyzer()


class TestAnalysisFlow:
    """Test the full analysis pipeline."""

    @patch("src.resume_parser.ResumeParser.parse")
    @patch("os.path.exists")
    def test_analyze_from_pdf(
        self, mock_exists, mock_parse, analyzer
    ) -> None:
        """Should return a complete analysis report."""
        # Setup mocks
        mock_exists.return_value = True
        
        # Mock parsed resume
        mock_parse.return_value = {
            "name": "Jane Doe",
            "skills": ["python", "java", "aws"],
            "experience_years": 4.0,
            "education": "B.Tech",
            "education_level": 2,
            "certifications": ["aws certified"],
            "certification_count": 1,
            "project_count": 5,
            "raw_text": "...",
        }
        
        # Run analysis (2 out of 3 match -> 66.67%)
        report = analyzer.analyze_pdf("fake.pdf", ["python", "java", "sql"])

        # Verify output
        assert report["candidate_name"] == "Jane Doe"
        assert report["skill_match_percentage"] == 66.67
        assert "python" in report["matched_skills"]
        assert "java" in report["matched_skills"]
        assert "sql" in report["missing_skills"]
        assert "explanation" in report
        assert "Jane Doe" not in report["explanation"]
        assert report["resume_details"]["experience_years"] == 4.0

    @patch("os.path.exists")
    def test_predict_empty_skills(self, mock_exists, analyzer) -> None:
        """Should raise ValueError if required skills are empty."""
        mock_exists.return_value = True
        with pytest.raises(ValueError):
            analyzer.analyze_pdf("fake.pdf", [])

    @patch("os.path.exists")
    def test_predict_whitespace_skills(self, mock_exists, analyzer) -> None:
        """Should raise ValueError if required skills are only whitespace."""
        mock_exists.return_value = True
        with pytest.raises(ValueError):
            analyzer.analyze_pdf("fake.pdf", ["  ", ""])
