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
