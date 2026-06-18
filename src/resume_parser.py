"""
PDF resume parsing module for the Resume Analyzer ATS.

Extracts structured information from uploaded PDF resumes:
    - Candidate name
    - Skills
    - Years of experience
    - Education level
    - Certifications
    - Project count

Uses pdfplumber as the primary PDF text extractor with PyPDF2 as fallback.
Supports resumes with different formatting styles through regex-based
section detection and keyword matching.
"""

import os
import re
from typing import Optional

import pdfplumber
from PyPDF2 import PdfReader

from config import (
    EDUCATION_LEVELS,
    KNOWN_CERTIFICATIONS,
    KNOWN_SKILLS,
    SKILL_ALIASES,
)
from src.logger import get_logger

logger = get_logger(__name__)


class ResumeParser:
    """Extract structured information from a PDF resume.

    The parser uses a multi-strategy approach:
        1. Section-based extraction: identifies resume sections by headers.
        2. Keyword matching: matches known skills, certifications, etc.
        3. Regex patterns: extracts experience years, education levels.

    Attributes:
        known_skills: Lowercase set of recognizable skill names.
        known_certifications: Lowercase list of certification patterns.
        education_levels: Mapping of education strings to ordinal values.
        skill_aliases: Alias mapping for skill normalization.
    """

    def __init__(self) -> None:
        """Initialize the ResumeParser with known skill and certification lists."""
        self.known_skills: set[str] = set(s.lower() for s in KNOWN_SKILLS)
        self.known_certifications: list[str] = [
            c.lower() for c in KNOWN_CERTIFICATIONS
        ]
        self.education_levels: dict[str, int] = EDUCATION_LEVELS
        self.skill_aliases: dict[str, str] = SKILL_ALIASES

        # Section header patterns (case-insensitive)
        self._section_patterns: list[tuple[str, re.Pattern]] = [
            ("skills", re.compile(
                r"^(?:technical\s+)?skills?(?:\s*(?:&|and)\s*(?:competencies|expertise|tools))?",
                re.IGNORECASE,
            )),
            ("experience", re.compile(
                r"^(?:work\s+|professional\s+)?experience|employment\s+history|work\s+history|internships?",
                re.IGNORECASE,
            )),
            ("education", re.compile(
                r"^education(?:al)?\s*(?:background|qualifications|details)?",
                re.IGNORECASE,
            )),
            ("certifications", re.compile(
                r"^certifications?|licenses?(?:\s*(?:&|and)\s*certifications?)?|credentials",
                re.IGNORECASE,
            )),
            ("projects", re.compile(
                r"^(?:personal\s+|academic\s+|notable\s+)?projects?",
                re.IGNORECASE,
            )),
        ]

    def parse(self, pdf_path: str) -> dict:
        """
        Parse a PDF resume and extract structured information.

        Args:
            pdf_path: Absolute path to the PDF file.

        Returns:
            Dictionary with keys:
                - ``name`` (str): Extracted candidate name.
                - ``skills`` (list[str]): Normalized skill list.
                - ``experience_years`` (float): Estimated years of experience.
                - ``education`` (str): Highest education level string.
                - ``education_level`` (int): Ordinal-encoded education (0–4).
                - ``certifications`` (list[str]): Certification names.
                - ``certification_count`` (int): Number of certifications.
                - ``project_count`` (int): Number of projects.
                - ``raw_text`` (str): Full extracted text.

        Raises:
            FileNotFoundError: If the PDF file does not exist.
            ValueError: If the PDF is empty or unreadable.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"Resume file not found: {pdf_path}")

        logger.info("Parsing resume: %s", pdf_path)

        # Extract text
        raw_text = self._extract_text(pdf_path)
        if not raw_text or not raw_text.strip():
            raise ValueError(
                "Could not extract any text from the PDF. "
                "The file may be image-based or corrupted."
            )

        logger.debug("Extracted %d characters from PDF", len(raw_text))

        # Identify sections
        sections = self._identify_sections(raw_text)

        # Extract fields
        name = self._extract_name(raw_text)
        skills = self._extract_skills(raw_text, sections.get("skills", ""))
        experience_years = self._extract_experience_years(
            raw_text, sections.get("experience", "")
        )
        education, education_level = self._extract_education(
            raw_text, sections.get("education", "")
        )
        certifications = self._extract_certifications(
            raw_text, sections.get("certifications", "")
        )
        project_count = self._extract_project_count(
            raw_text, sections.get("projects", "")
        )

        result = {
            "name": name,
            "skills": skills,
            "experience_years": experience_years,
            "education": education,
            "education_level": education_level,
            "certifications": certifications,
            "certification_count": len(certifications),
            "project_count": project_count,
            "raw_text": raw_text,
        }

        logger.info(
            "Resume parsed — name=%s, skills=%d, exp=%.1f yrs, edu=%s, "
            "certs=%d, projects=%d",
            name,
            len(skills),
            experience_years,
            education,
            len(certifications),
            project_count,
        )

        return result

    def _extract_text(self, pdf_path: str) -> str:
        """
        Extract text from a PDF file using pdfplumber with PyPDF2 fallback.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            Extracted text as a single string.
        """
        text = self._extract_with_pdfplumber(pdf_path)
        if text and text.strip():
            return text

        logger.debug("pdfplumber returned empty text, falling back to PyPDF2")
        return self._extract_with_pypdf2(pdf_path)

    def _extract_with_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber."""
        try:
            pages: list[str] = []
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        pages.append(page_text)
            return "\n".join(pages)
        except Exception as e:
            logger.warning("pdfplumber extraction failed: %s", str(e))
            return ""

    def _extract_with_pypdf2(self, pdf_path: str) -> str:
        """Extract text using PyPDF2 as fallback."""
        try:
            reader = PdfReader(pdf_path)
            pages: list[str] = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages.append(page_text)
            return "\n".join(pages)
        except Exception as e:
            logger.warning("PyPDF2 extraction failed: %s", str(e))
            return ""

    def _identify_sections(self, text: str) -> dict[str, str]:
        """
        Split resume text into named sections based on header patterns.

        Args:
            text: Full resume text.

        Returns:
            Dictionary mapping section name → section content.
        """
        lines = text.split("\n")
        sections: dict[str, str] = {}
        current_section: Optional[str] = None
        current_lines: list[str] = []

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if current_section:
                    current_lines.append("")
                continue

            # Check if this line is a section header
            matched_section = None
            for section_name, pattern in self._section_patterns:
                if pattern.match(stripped):
                    matched_section = section_name
                    break

            if matched_section:
                # Save previous section
                if current_section:
                    sections[current_section] = "\n".join(current_lines)
                current_section = matched_section
                current_lines = []
            else:
                if current_section:
                    current_lines.append(stripped)

        # Save the last section
        if current_section:
            sections[current_section] = "\n".join(current_lines)

        logger.debug("Identified sections: %s", list(sections.keys()))
        return sections

    def _extract_name(self, text: str) -> str:
        """
        Extract the candidate name from the resume text.

        Strategy: the name is typically the first non-empty line that
        looks like a proper name (2-4 words, title case, no special chars).

        Args:
            text: Full resume text.

        Returns:
            Candidate name, or "Unknown" if not identifiable.
        """
        lines = text.strip().split("\n")

        # Skip common header patterns
        skip_patterns = re.compile(
            r"^(curriculum\s+vitae|resume|cv|portfolio|page\s+\d)",
            re.IGNORECASE,
        )

        for line in lines[:10]:  # Check first 10 lines
            stripped = line.strip()
            if not stripped:
                continue
            if skip_patterns.match(stripped):
                continue
            # Check if line looks like a name (2-5 words, mostly alphabetic)
            words = stripped.split()
            if 1 <= len(words) <= 5:
                # At least 60% of characters should be alphabetic
                alpha_ratio = sum(1 for c in stripped if c.isalpha()) / max(len(stripped), 1)
                if alpha_ratio >= 0.6:
                    # Doesn't look like a section header or email
                    if not any(p.match(stripped) for _, p in self._section_patterns):
                        if "@" not in stripped and "http" not in stripped.lower():
                            return stripped

        return "Unknown"

    def _extract_skills(self, full_text: str, skills_section: str) -> list[str]:
        """
        Extract skills from the resume text.

        Uses a dual strategy:
            1. Match against the known skills list across the full text.
            2. Parse the skills section if found for additional skills.

        Args:
            full_text: Full resume text.
            skills_section: Content of the identified skills section.

        Returns:
            Deduplicated list of normalized skill names.
        """
        found_skills: set[str] = set()
        search_text = full_text.lower()

        # Strategy 1: Match known skills in full text
        search_terms = self.known_skills.union(self.skill_aliases.keys())
        for skill in search_terms:
            # Build a word-boundary pattern for reliable matching
            escaped = re.escape(skill)
            # For short skills (c, r, go), require word boundaries
            if len(skill) <= 2:
                pattern = rf"(?<![a-zA-Z]){escaped}(?![a-zA-Z+#])"
            else:
                pattern = rf"(?<![a-zA-Z]){escaped}(?![a-zA-Z])"

            if re.search(pattern, search_text):
                # Apply alias resolution
                canonical = self.skill_aliases.get(skill, skill)
                found_skills.add(canonical)

        # Strategy 2: Parse skills section for comma/pipe/bullet-separated items
        if skills_section:
            section_skills = re.split(r"[,|•·\n]", skills_section)
            for raw_skill in section_skills:
                cleaned = raw_skill.strip().strip("-").strip("•").strip()
                if not cleaned:
                    continue
                normalized = cleaned.lower()
                canonical = self.skill_aliases.get(normalized, normalized)
                if canonical in self.known_skills or normalized in self.known_skills:
                    found_skills.add(canonical)

        result = sorted(found_skills)
        logger.debug("Extracted %d skills: %s", len(result), result)
        return result

    def _extract_experience_years(
        self, full_text: str, experience_section: str
    ) -> float:
        """
        Extract years of experience from the resume text.

        Strategies:
            1. Direct mention: "X years of experience", "X+ years", etc.
            2. Date range calculation from the experience section.

        Args:
            full_text: Full resume text.
            experience_section: Content of the experience section.

        Returns:
            Estimated years of experience (float).
        """
        # Strategy 1: Look for explicit mentions
        year_patterns = [
            r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)",
            r"(?:experience|exp)\s*(?::|–|-)\s*(\d+)\+?\s*(?:years?|yrs?)",
            r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:in\s+(?:the\s+)?(?:industry|field|software|it))",
            r"over\s+(\d+)\s*(?:years?|yrs?)",
        ]

        max_years: float = 0.0
        search_text = full_text.lower()

        for pattern in year_patterns:
            matches = re.findall(pattern, search_text)
            for match in matches:
                try:
                    years = float(match)
                    if 0 < years <= 50:  # Sanity check
                        max_years = max(max_years, years)
                except (ValueError, TypeError):
                    continue

        if max_years > 0:
            logger.debug("Experience years from explicit mention: %.1f", max_years)
            return max_years

        # Strategy 2: Calculate from date ranges (ONLY in experience section)
        if experience_section:
            date_pattern = re.compile(
                r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(\d{4})"
                r"\s*(?:–|-|to)\s*"
                r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(\d{4})|present|current|now)",
                re.IGNORECASE,
            )

            total_years: float = 0.0
            for match in date_pattern.finditer(experience_section):
                try:
                    start_year = int(match.group(1))
                    end_str = match.group(2)
                    end_year = int(end_str) if end_str else 2026
                    diff = end_year - start_year
                    if 0 < diff <= 40:
                        total_years += diff
                except (ValueError, TypeError):
                    continue

            # Also try simple year–year patterns
            simple_date = re.compile(r"(\d{4})\s*(?:–|-|to)\s*(\d{4}|present|current|now)", re.IGNORECASE)
            if total_years == 0:
                for match in simple_date.finditer(experience_section):
                    try:
                        start_year = int(match.group(1))
                        end_str = match.group(2)
                        if end_str.lower() in ("present", "current", "now"):
                            end_year = 2026
                        else:
                            end_year = int(end_str)
                        diff = end_year - start_year
                        if 0 < diff <= 40:
                            total_years += diff
                    except (ValueError, TypeError):
                        continue

            logger.debug("Experience years from date ranges: %.1f", total_years)
            return total_years
            
        return 0.0

    def _extract_education(
        self, full_text: str, education_section: str
    ) -> tuple[str, int]:
        """
        Extract the highest education level from the resume.

        Args:
            full_text: Full resume text.
            education_section: Content of the education section.

        Returns:
            Tuple of (education_string, ordinal_level).
        """
        search_text = (education_section + " " + full_text).lower()

        # Degree patterns ordered from highest to lowest
        degree_patterns: list[tuple[str, int, re.Pattern]] = [
            ("PhD", 4, re.compile(r"ph\.?d\.?|doctorate|doctor\s+of\s+philosophy", re.IGNORECASE)),
            ("Masters", 3, re.compile(r"m\.?tech|m\.?sc|m\.?s\.?\b|mba|m\.?c\.?a|master(?:'?s)?", re.IGNORECASE)),
            ("Bachelors", 2, re.compile(r"b\.?tech|b\.?sc|b\.?s\.?\b|b\.?e\.?\b|bca|bachelor(?:'?s)?|b\.?eng", re.IGNORECASE)),
            ("Associate", 1, re.compile(r"associate(?:'?s)?\s+degree|diploma|a\.?s\.?\b", re.IGNORECASE)),
            ("High School", 0, re.compile(r"high\s+school|secondary|12th|hsc|ged", re.IGNORECASE)),
        ]

        highest_level: int = -1
        highest_name: str = "Unknown"

        for name, level, pattern in degree_patterns:
            if pattern.search(search_text):
                if level > highest_level:
                    highest_level = level
                    highest_name = name

        if highest_level < 0:
            highest_level = 1  # Default to associate
            highest_name = "Unknown"

        logger.debug("Education: %s (level %d)", highest_name, highest_level)
        return highest_name, highest_level

    def _extract_certifications(
        self, full_text: str, certifications_section: str
    ) -> list[str]:
        """
        Extract certifications from the resume text.

        Args:
            full_text: Full resume text.
            certifications_section: Content of the certifications section.

        Returns:
            List of certification names found.
        """
        found_certs: list[str] = []
        search_text = (certifications_section + " " + full_text).lower()

        for cert in self.known_certifications:
            if cert in search_text and cert not in found_certs:
                found_certs.append(cert)

        # Also add comma/bullet separated items from the certifications section
        if certifications_section:
            items = re.split(r'[,|•\n]', certifications_section)
            for item in items:
                cleaned = item.strip().strip("-").strip("•").strip()
                if len(cleaned) > 5:
                    # check if it's already in the list to avoid duplicates
                    if not any(cleaned.lower() in c.lower() for c in found_certs):
                        found_certs.append(cleaned)
                        
            found_certs = found_certs[:20]  # Cap at 20

        logger.debug("Extracted %d certifications: %s", len(found_certs), found_certs)
        return found_certs

    def _extract_project_count(
        self, full_text: str, projects_section: str
    ) -> int:
        """
        Extract the number of projects from the resume.

        Strategies:
            1. Count distinct project entries in the projects section.
            2. Look for explicit project count mentions.

        Args:
            full_text: Full resume text.
            projects_section: Content of the projects section.

        Returns:
            Estimated number of projects.
        """
        # Strategy 1: Count bullet points or line groupings in the projects section
        if projects_section:
            bullets = [line for line in projects_section.split("\n") if line.strip().startswith("•") or line.strip().startswith("-")]
            if len(bullets) >= 1:
                return min(len(bullets), 30)
            
            lines = [line.strip() for line in projects_section.split("\n") if line.strip()]
            if lines:
                count = max(1, len(lines) // 4)
                logger.debug("Project count from line division: %d", count)
                return min(count, 30)

        # Strategy 2: Look for explicit mentions
        count_pattern = re.compile(
            r"(\d+)\s*(?:\+\s*)?projects?",
            re.IGNORECASE,
        )
        match = count_pattern.search(full_text)
        if match:
            try:
                count = int(match.group(1))
                if 0 < count <= 50:
                    logger.debug("Project count from explicit mention: %d", count)
                    return count
            except (ValueError, TypeError):
                pass

        return 0
