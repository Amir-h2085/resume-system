import pytest

from models import CandidateResume, Skill, SkillLevel, WorkExperience
from services import AtsScoringEngine


@pytest.mark.parametrize(
    "names, months, expected",
    [
        pytest.param(["Java"], 0, 0.0, id="no-match-no-experience"),
        pytest.param(["Python"], 12, 50.0, id="half-match-half-experience"),
        pytest.param(["Python", "SQL"], 36, 100.0, id="full-match-capped-experience"),
    ],
)
def test_skill_match_and_experience(python_job, names, months, expected):
    resume = CandidateResume(
        skills=[Skill(name, SkillLevel.LEAD) for name in names],
        experiences=[WorkExperience("Example Co.", months)],
    )
    assert AtsScoringEngine.score_resume(resume, python_job) == expected


def test_empty_requirements_give_full_score_even_without_experience(python_job):
    python_job.required_skills = []
    assert AtsScoringEngine.score_resume(CandidateResume(), python_job) == 100.0


@pytest.mark.parametrize(
    "skill_weight, exp_weight, expected",
    [
        pytest.param(0.80, 0.20, 60.0, id="80-20"),
        pytest.param(0.65, 0.35, 67.5, id="65-35"),
        pytest.param(0.75, 0.25, 62.5, id="75-25"),
    ],
)
def test_one_skill_with_full_experience(python_job, monkeypatch, skill_weight, exp_weight, expected):
    monkeypatch.setattr(AtsScoringEngine, "SKILL_WEIGHT", skill_weight)
    monkeypatch.setattr(AtsScoringEngine, "EXP_WEIGHT", exp_weight)
    resume = CandidateResume(
        skills=[Skill("Python", SkillLevel.LEAD)],
        experiences=[WorkExperience("Example Co.", 24)],
    )
    assert AtsScoringEngine.score_resume(resume, python_job) == expected
