"""
Tests for the ResumeParser module.

Since PDF extraction depends on external files, these tests use
a mocked `_extract_text` method to test the text parsing and
extraction logic (regexes, keywords, sections) reliably.
"""

import os
import sys
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.resume_parser import ResumeParser


@pytest.fixture
def parser():
    """Return a fresh ResumeParser instance."""
    return ResumeParser()


class TestSectionIdentification:
    """Test identifying resume sections from raw text."""

    def test_basic_sections(self, parser) -> None:
        """Should identify standard sections correctly."""
        text = (
            "John Doe\n"
            "Software Engineer\n\n"
            "SKILLS\n"
            "Python, Java, C++\n\n"
            "EXPERIENCE\n"
            "Google\n"
            "Software Engineer, 2020 - Present\n\n"
            "EDUCATION\n"
            "B.Tech in Computer Science"
        )
        sections = parser._identify_sections(text)
        assert "skills" in sections
        assert "Python, Java, C++" in sections["skills"]
        assert "experience" in sections
        assert "Google" in sections["experience"]
        assert "education" in sections
        assert "B.Tech" in sections["education"]


class TestNameExtraction:
    """Test extracting candidate name."""

    def test_extract_name_top_line(self, parser) -> None:
        """Name should be extracted from the first valid line."""
        text = "Jane Smith\n123 Main St\njane@example.com\nExperience\n..."
        name = parser._extract_name(text)
        assert name == "Jane Smith"

    def test_skip_resume_header(self, parser) -> None:
        """Should skip 'Resume' or 'Curriculum Vitae' lines."""
        text = "Curriculum Vitae\nJohn Doe\n123 Main St\n..."
        name = parser._extract_name(text)
        assert name == "John Doe"


class TestSkillExtraction:
    """Test extracting skills from text and sections."""

    def test_skills_from_section(self, parser) -> None:
        """Skills should be extracted from the skills section."""
        full_text = "John Doe\nSkills\nPython, Java, C++\n"
        skills_section = "Python, Java, C++"
        skills = parser._extract_skills(full_text, skills_section)
        assert "python" in skills
        assert "java" in skills
        assert "c++" in skills

    def test_skills_from_full_text(self, parser) -> None:
        """Skills mentioned outside the section should be caught."""
        full_text = "I used AWS and Docker in my last role."
        skills = parser._extract_skills(full_text, "")
        assert "aws" in skills
        assert "docker" in skills

    def test_skill_aliases(self, parser) -> None:
        """Skill aliases should be resolved."""
        full_text = "Proficient in JS and ReactJS"
        skills = parser._extract_skills(full_text, "")
        assert "javascript" in skills
        assert "react" in skills


class TestExperienceExtraction:
    """Test extracting years of experience."""

    def test_explicit_mention(self, parser) -> None:
        """Should extract explicit years of experience."""
        text = "I have 5 years of experience in software development."
        years = parser._extract_experience_years(text, "")
        assert years == 5.0

    def test_date_ranges(self, parser) -> None:
        """Should calculate years from date ranges."""
        text = "Software Engineer\nJan 2018 - Dec 2022"
        years = parser._extract_experience_years(text, text)
        assert years == 4.0

    def test_present_date_range(self, parser) -> None:
        """Should handle 'Present' as current year."""
        text = "Software Engineer\n2020 - Present"
        years = parser._extract_experience_years(text, text)
        assert years == 6.0  # 2026 - 2020


class TestEducationExtraction:
    """Test extracting education level."""

    def test_phd(self, parser) -> None:
        """Should extract PhD as highest level."""
        text = "Education\nPh.D in Computer Science\nB.Tech in CS"
        name, level = parser._extract_education(text, text)
        assert level == 4

    def test_bachelors(self, parser) -> None:
        """Should extract Bachelors level."""
        text = "Education\nB.Sc in Mathematics"
        name, level = parser._extract_education(text, text)
        assert level == 2


class TestProjectCountExtraction:
    """Test extracting number of projects."""

    def test_explicit_mention(self, parser) -> None:
        """Should extract explicit project count."""
        text = "Completed 12+ projects during my tenure."
        count = parser._extract_project_count(text, "")
        assert count == 12

    def test_section_bullets(self, parser) -> None:
        """Should count bullets in the projects section."""
        section = "• E-commerce App\n• Chatbot\n• Portfolio Website"
        count = parser._extract_project_count("", section)
        assert count == 3


class TestFullParseWorkflow:
    """Test the full parse() method with mocked PDF extraction."""

    @patch("src.resume_parser.ResumeParser._extract_text")
    @patch("os.path.exists")
    def test_parse_valid_resume(self, mock_exists, mock_extract, parser) -> None:
        """Should successfully parse a valid resume."""
        mock_exists.return_value = True
        mock_extract.return_value = (
            "Alice Engineer\n"
            "Software Developer\n\n"
            "SKILLS\n"
            "Python, AWS, React\n\n"
            "EXPERIENCE\n"
            "5 years of experience\n\n"
            "EDUCATION\n"
            "M.Tech in CS\n\n"
            "CERTIFICATIONS\n"
            "AWS Certified"
        )

        result = parser.parse("fake.pdf")

        assert result["name"] == "Alice Engineer"
        assert "python" in result["skills"]
        assert "aws" in result["skills"]
        assert result["experience_years"] == 5.0
        assert result["education_level"] == 3
        assert result["certification_count"] == 1
        assert "aws certified" in result["certifications"]
