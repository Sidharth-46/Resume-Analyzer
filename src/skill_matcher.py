"""
Skill matching engine for the Resume Analyzer ATS.

Provides robust, case-insensitive skill comparison with alias resolution
and special-character handling (C++, C#, .NET, etc.).
"""

from typing import Optional

from config import SKILL_ALIASES
from src.logger import get_logger

logger = get_logger(__name__)


class SkillMatcher:
    """Match candidate skills against a set of required skills.

    The matcher normalizes both sides (required and candidate skills)
    through lowercasing, stripping, and alias resolution before
    performing exact-match comparison.
    """

    def __init__(self) -> None:
        """Initialize the SkillMatcher with the global alias map."""
        self.aliases: dict[str, str] = SKILL_ALIASES

    def match(
        self,
        required_skills: list[str],
        candidate_skills: list[str],
    ) -> dict:
        """
        Compare candidate skills against required skills.

        Args:
            required_skills: List of skills the company requires,
                             e.g. ``["c", "c++", "java", "python", ".net"]``.
            candidate_skills: Normalized list of candidate skills
                              (output of ``Preprocessor.normalize_skills``).

        Returns:
            Dictionary with keys:
                - ``matched_skills`` (list[str]): Skills the candidate has.
                - ``missing_skills`` (list[str]): Skills the candidate lacks.
                - ``match_percentage`` (float): 0–100 percentage.
        """
        if not required_skills:
            return {
                "matched_skills": [],
                "missing_skills": [],
                "match_percentage": 0.0,
            }

        norm_required = [self._normalize(s) for s in required_skills]
        norm_candidate_set = set(self._normalize(s) for s in candidate_skills)

        matched: list[str] = []
        missing: list[str] = []

        for original, normalized in zip(required_skills, norm_required):
            if self._skill_in_set(normalized, norm_candidate_set):
                matched.append(original.strip())
            else:
                missing.append(original.strip())

        total = len(norm_required)
        percentage = (len(matched) / total * 100) if total > 0 else 0.0

        return {
            "matched_skills": matched,
            "missing_skills": missing,
            "match_percentage": round(percentage, 2),
        }

    def _normalize(self, skill: str) -> str:
        """
        Normalize a single skill string.

        Steps: lowercase → strip → resolve alias.

        Args:
            skill: Raw skill name.

        Returns:
            Canonical, lowercase skill name.
        """
        if not skill or not isinstance(skill, str):
            return ""
        cleaned = skill.strip().lower()
        return self.aliases.get(cleaned, cleaned)

    def _skill_in_set(self, skill: str, candidate_set: set[str]) -> bool:
        """
        Check if a normalized skill exists in the candidate's skill set.

        Performs exact match first, then checks if the skill is a
        substring of any candidate skill (to handle cases like
        "machine learning" matching "machine learning engineering").

        Args:
            skill: Normalized skill name.
            candidate_set: Set of normalized candidate skills.

        Returns:
            ``True`` if the skill is found, ``False`` otherwise.
        """
        if not skill:
            return False

        # Exact match
        if skill in candidate_set:
            return True

        # Substring match — skill is contained in a candidate skill
        for candidate_skill in candidate_set:
            if skill in candidate_skill or candidate_skill in skill:
                # Guard against trivially short substrings like "c" matching "react"
                if len(skill) <= 2 or len(candidate_skill) <= 2:
                    # For very short skills (c, r, go), require exact match only
                    continue
                return True

        return False
