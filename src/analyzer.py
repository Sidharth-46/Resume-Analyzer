"""
Resume Analyzer module.
Replaces the old ML Predictor by calculating deterministic skill match percentages.
"""

import logging
import os

from src.explanation_engine import ExplanationEngine
from src.resume_parser import ResumeParser
from src.skill_matcher import SkillMatcher

logger = logging.getLogger(__name__)


class Analyzer:
    """
    Orchestrates the analysis of a single PDF resume.
    Calculates a deterministic skill match percentage instead of an ML prediction.
    """

    def __init__(self) -> None:
        self.parser = ResumeParser()
        self.skill_matcher = SkillMatcher()
        self.explanation_engine = ExplanationEngine()

    def analyze_pdf(self, pdf_path: str, required_skills: list[str]) -> dict:
        """
        Run the full analysis pipeline on an uploaded PDF resume.

        Steps:
            1. Parse the PDF resume to extract structured data.
            2. Compare candidate skills with required skills.
            3. Calculate Skill Match Percentage.
            4. Generate natural language explanation.

        Args:
            pdf_path: Absolute path to the uploaded PDF resume.
            required_skills: List of skills the company requires.

        Returns:
            Dictionary with the full analysis report.

        Raises:
            FileNotFoundError: If the PDF is missing.
            ValueError: If ``required_skills`` is empty.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        if not required_skills:
            raise ValueError("required_skills cannot be empty.")

        # Normalize input skills
        required_skills = [s.strip().lower() for s in required_skills if s and s.strip()]
        if not required_skills:
            raise ValueError("required_skills contains only empty strings.")

        logger.info("Analysis requested for %s against skills: %s", pdf_path, required_skills)

        # 1. Parse PDF resume
        parsed_resume = self.parser.parse(pdf_path)

        # 2. Match skills
        candidate_skills = parsed_resume.get("skills", [])
        match_result = self.skill_matcher.match(required_skills, candidate_skills)
        
        # 3. Calculate deterministic skill match percentage
        total_required = len(required_skills)
        matched_count = len(match_result["matched_skills"])
        skill_match_percentage = round((matched_count / total_required) * 100, 2)

        # 4. Generate explanation
        explanation = self.explanation_engine.generate(
            match_result=match_result,
            experience=parsed_resume["experience_years"],
            projects=parsed_resume["project_count"],
            certifications=parsed_resume["certification_count"],
            skill_match_percentage=skill_match_percentage,
            required_skills=required_skills,
        )

        return {
            "candidate_name": parsed_resume.get("name", "Unknown"),
            "skill_match_percentage": skill_match_percentage,
            "matched_skills": match_result["matched_skills"],
            "missing_skills": match_result["missing_skills"],
            "explanation": explanation,
            "resume_details": {
                "extracted_skills": parsed_resume.get("skills", []),
                "experience_years": parsed_resume.get("experience_years", 0.0),
                "project_count": parsed_resume.get("project_count", 0),
                "certifications": parsed_resume.get("certifications", []),
            },
        }
