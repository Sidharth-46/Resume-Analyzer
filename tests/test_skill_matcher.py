"""
Tests for the SkillMatcher module.

Covers exact matching, case insensitivity, special characters (C++, .NET, C#),
alias resolution, empty inputs, and edge cases.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.skill_matcher import SkillMatcher


@pytest.fixture
def matcher() -> SkillMatcher:
    """Create a fresh SkillMatcher instance."""
    return SkillMatcher()


class TestExactMatching:
    """Test basic exact skill matching."""

    def test_all_skills_matched(self, matcher: SkillMatcher) -> None:
        """All required skills present → 100% match."""
        result = matcher.match(
            required_skills=["python", "java"],
            candidate_skills=["python", "java", "sql"],
        )
        assert result["match_percentage"] == 100.0
        assert set(result["matched_skills"]) == {"python", "java"}
        assert result["missing_skills"] == []

    def test_no_skills_matched(self, matcher: SkillMatcher) -> None:
        """No required skills present → 0% match."""
        result = matcher.match(
            required_skills=["python", "java"],
            candidate_skills=["ruby", "go"],
        )
        assert result["match_percentage"] == 0.0
        assert result["matched_skills"] == []
        assert set(result["missing_skills"]) == {"python", "java"}

    def test_partial_match(self, matcher: SkillMatcher) -> None:
        """Some skills matched → correct percentage."""
        result = matcher.match(
            required_skills=["python", "java", "sql"],
            candidate_skills=["python", "ruby"],
        )
        assert len(result["matched_skills"]) == 1
        assert "python" in result["matched_skills"]
        assert len(result["missing_skills"]) == 2
        assert result["match_percentage"] == pytest.approx(33.33, abs=0.01)


class TestCaseInsensitivity:
    """Test that matching is case-insensitive."""

    def test_mixed_case_required(self, matcher: SkillMatcher) -> None:
        """Required skills in mixed case should still match."""
        result = matcher.match(
            required_skills=["Python", "JAVA", "Sql"],
            candidate_skills=["python", "java", "sql"],
        )
        assert result["match_percentage"] == 100.0

    def test_mixed_case_candidate(self, matcher: SkillMatcher) -> None:
        """Candidate skills in mixed case should still match."""
        result = matcher.match(
            required_skills=["python", "java"],
            candidate_skills=["PYTHON", "Java"],
        )
        assert result["match_percentage"] == 100.0


class TestSpecialCharacters:
    """Test matching for skills with special characters."""

    def test_cpp_matching(self, matcher: SkillMatcher) -> None:
        """C++ should match correctly."""
        result = matcher.match(
            required_skills=["c++"],
            candidate_skills=["c++", "python"],
        )
        assert "c++" in result["matched_skills"]
        assert result["match_percentage"] == 100.0

    def test_dotnet_matching(self, matcher: SkillMatcher) -> None:
        """.NET should match correctly."""
        result = matcher.match(
            required_skills=[".net"],
            candidate_skills=[".net", "java"],
        )
        assert ".net" in result["matched_skills"]
        assert result["match_percentage"] == 100.0

    def test_csharp_matching(self, matcher: SkillMatcher) -> None:
        """C# should match correctly."""
        result = matcher.match(
            required_skills=["c#"],
            candidate_skills=["c#", "python"],
        )
        assert "c#" in result["matched_skills"]

    def test_c_exact_match_not_substring(self, matcher: SkillMatcher) -> None:
        """'c' should match 'c' exactly, not 'c++' or 'react' via substring."""
        result = matcher.match(
            required_skills=["c"],
            candidate_skills=["c", "c++", "react"],
        )
        assert "c" in result["matched_skills"]
        assert result["match_percentage"] == 100.0

    def test_c_no_false_positive(self, matcher: SkillMatcher) -> None:
        """'c' should NOT match when only 'c++' is present (no exact 'c')."""
        result = matcher.match(
            required_skills=["c"],
            candidate_skills=["c++", "react"],
        )
        assert "c" in result["missing_skills"]


class TestAliasResolution:
    """Test that skill aliases are resolved before matching."""

    def test_dotnet_alias(self, matcher: SkillMatcher) -> None:
        """'dotnet' in candidate should match '.net' requirement."""
        result = matcher.match(
            required_skills=[".net"],
            candidate_skills=["dotnet", "python"],
        )
        assert ".net" in result["matched_skills"]

    def test_cpp_alias(self, matcher: SkillMatcher) -> None:
        """'cpp' in candidate should match 'c++' requirement."""
        result = matcher.match(
            required_skills=["c++"],
            candidate_skills=["cpp", "java"],
        )
        assert "c++" in result["matched_skills"]

    def test_csharp_alias(self, matcher: SkillMatcher) -> None:
        """'csharp' in candidate should match 'c#' requirement."""
        result = matcher.match(
            required_skills=["c#"],
            candidate_skills=["csharp", "python"],
        )
        assert "c#" in result["matched_skills"]

    def test_js_alias(self, matcher: SkillMatcher) -> None:
        """'js' should resolve to 'javascript'."""
        result = matcher.match(
            required_skills=["javascript"],
            candidate_skills=["js", "python"],
        )
        assert "javascript" in result["matched_skills"]


class TestEdgeCases:
    """Test edge cases and empty inputs."""

    def test_empty_required_skills(self, matcher: SkillMatcher) -> None:
        """Empty required skills → all zeros."""
        result = matcher.match(
            required_skills=[],
            candidate_skills=["python", "java"],
        )
        assert result["matched_skills"] == []
        assert result["missing_skills"] == []
        assert result["match_percentage"] == 0.0

    def test_empty_candidate_skills(self, matcher: SkillMatcher) -> None:
        """Empty candidate skills → 0% match."""
        result = matcher.match(
            required_skills=["python", "java"],
            candidate_skills=[],
        )
        assert result["match_percentage"] == 0.0
        assert len(result["missing_skills"]) == 2

    def test_both_empty(self, matcher: SkillMatcher) -> None:
        """Both empty → safe return."""
        result = matcher.match(required_skills=[], candidate_skills=[])
        assert result["match_percentage"] == 0.0

    def test_whitespace_handling(self, matcher: SkillMatcher) -> None:
        """Skills with extra whitespace should be handled."""
        result = matcher.match(
            required_skills=["  python  ", " java "],
            candidate_skills=["python", "java"],
        )
        assert result["match_percentage"] == 100.0

    def test_duplicate_required_skills(self, matcher: SkillMatcher) -> None:
        """Duplicate required skills should each be evaluated."""
        result = matcher.match(
            required_skills=["python", "python"],
            candidate_skills=["python"],
        )
        # Both duplicates should match
        assert result["match_percentage"] == 100.0

    def test_full_company_example(self, matcher: SkillMatcher) -> None:
        """Test the exact example from the project spec."""
        result = matcher.match(
            required_skills=["c", "c++", "java", "python", ".net"],
            candidate_skills=["python", "java", "c++", "sql", "html"],
        )
        assert "python" in result["matched_skills"]
        assert "java" in result["matched_skills"]
        assert "c++" in result["matched_skills"]
        assert "c" in result["missing_skills"]
        assert ".net" in result["missing_skills"]
        assert result["match_percentage"] == 60.0
