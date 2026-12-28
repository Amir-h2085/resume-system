import pytest

from models import (
    CandidateResume, EducationRecord, JobApplication, JobPosting,
    Skill, SkillLevel, WorkExperience,
)
from services import AtsScoringEngine


@pytest.fixture
def python_job():
    return JobPosting(title="Backend Engineer", required_skills=["Python", "SQL"],
                      min_experience_years=2.0)


@pytest.fixture
def qualified_candidate():
    return CandidateResume(
        candidate_name="Demo Applicant", email="demo@example.invalid",
        skills=[Skill("Python", SkillLevel.LEAD), Skill("SQL", SkillLevel.SENIOR)],
        experiences=[WorkExperience("Example Co.", 36)],
        education_records=[EducationRecord("Example University", "BSc", "Computing", 2023)],
    )


@pytest.fixture
def active_application(qualified_candidate, python_job):
    return JobApplication(
        resume_id=qualified_candidate.id, job_id=python_job.id,
        match_score=AtsScoringEngine.score_resume(qualified_candidate, python_job),
    )
