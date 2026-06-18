"""
Human-readable explanation generator for the Resume Analyzer ATS.

Takes the parsed resume details, matched skills, and eligibility score,
and generates a natural-language explanation of why the candidate
received their score.
"""

from config import EDUCATION_LEVELS
from src.logger import get_logger

logger = get_logger(__name__)


class ExplanationEngine:
    """Generate human-readable explanations for a single analyzed resume."""

    def generate(
        self,
        match_result: dict,
        experience: float,
        projects: int,
        certifications: int,
        skill_match_percentage: float,
        required_skills: list[str],
    ) -> str:
        """
        Generate a human-readable explanation of the analysis.

        Args:
            match_result: Dictionary with 'matched', 'missing', and 'ratio'
            experience: Extracted years of experience
            projects: Extracted number of projects
            certifications: Extracted number of certifications
            skill_match_percentage: Deterministic skill match percentage
            required_skills: Original list of requested skills

        Returns:
            A string containing the generated explanation.
        """
        matched_count = len(match_result["matched_skills"])
        total_required = len(required_skills)
        match_pct = skill_match_percentage

        # Build explanation parts
        parts: list[str] = []

        # Skill coverage
        if total_required == 0:
            parts.append("No specific skills were required for this analysis.")
        elif match_pct == 100:
            parts.append(
                f"Candidate satisfies all {total_required} of {total_required} "
                f"required skills."
            )
        elif match_pct >= 75:
            parts.append(
                f"Candidate satisfies {matched_count} of {total_required} "
                f"required skills ({match_pct:.0f}% match)."
            )
        elif match_pct >= 50:
            parts.append(
                f"Candidate partially matches the requirements with "
                f"{matched_count} of {total_required} skills "
                f"({match_pct:.0f}% match)."
            )
        else:
            parts.append(
                f"Candidate matches only {matched_count} of {total_required} "
                f"required skills ({match_pct:.0f}% match)."
            )

        # Experience
        if experience >= 5:
            parts.append(
                f"Has {experience:.0f} years of substantial professional experience."
            )
        elif experience >= 2:
            parts.append(
                f"Has {experience:.0f} years of relevant experience."
            )
        elif experience > 0:
            parts.append(
                f"Has {experience:.1f} year(s) of experience."
            )
        else:
            parts.append("No prior work experience extracted.")

        # Projects
        if projects >= 5:
            parts.append(f"Completed {projects} projects, demonstrating strong practical skills.")
        elif projects >= 2:
            parts.append(f"Completed {projects} projects.")
        elif projects == 1:
            parts.append("Completed 1 project.")

        # Certifications
        if certifications >= 3:
            parts.append(f"Holds {certifications} industry certifications.")
        elif certifications >= 1:
            parts.append(f"Holds {certifications} certification(s).")

        # Missing skills callout
        if match_result["missing_skills"]:
            missing_str = ", ".join(match_result["missing_skills"])
            parts.append(f"Missing skills: {missing_str}.")

        explanation = " ".join(parts)
        logger.debug("Generated explanation: %s", explanation)
        return explanation
