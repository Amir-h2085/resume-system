import pytest
from exceptions import InvalidStatusTransitionError
from models import JobApplication, ApplicationStage
from services import AtsScoringEngine, RecruitmentPipeline

def test_ats_score_high_match(qualified_candidate, python_job):
    score = AtsScoringEngine.score_resume(qualified_candidate, python_job)
    assert score >= 80.0

def test_ats_score_no_skills_match(qualified_candidate, python_job):
    python_job.required_skills = ["Java", "Spring"]
    score = AtsScoringEngine.score_resume(qualified_candidate, python_job)
    assert score <= 30.0

def test_valid_stage_progression():
    app = JobApplication()
    assert app.stage == ApplicationStage.DRAFT
    
    RecruitmentPipeline.move_to_stage(app, ApplicationStage.SUBMITTED)
    assert app.stage == ApplicationStage.SUBMITTED

def test_invalid_stage_progression_raises():
    app = JobApplication()
    with pytest.raises(InvalidStatusTransitionError):
        RecruitmentPipeline.move_to_stage(app, ApplicationStage.OFFERED)
