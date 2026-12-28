import pytest
from models import CandidateResume, Skill, SkillLevel, WorkExperience, JobPosting

@pytest.fixture
def python_job():
    return JobPosting(
        title="Backend Engineer",
        required_skills=["Python", "SQL"],
        min_experience_years=2.0
    )

@pytest.fixture
def qualified_candidate():
    resume = CandidateResume(candidate_name="Reza", email="reza@test.com")
    resume.skills = [
        Skill("Python", SkillLevel.SENIOR),
        Skill("SQL", SkillLevel.MID)
    ]
    resume.experiences = [WorkExperience("Company A", 36)]
    return resume
