import pytest

from exceptions import InvalidStatusTransitionError
from models import ApplicationStage, CandidateResume, EducationRecord
from services import AtsScoringEngine, RecruitmentPipeline


def test_education_records_belong_to_one_resume():
    first, second = CandidateResume(), CandidateResume()
    record = EducationRecord("Example University", "BSc", "Computing")
    first.education_records.append(record)
    assert first.education_records == [record]
    assert record.graduation_year is None
    assert second.education_records == []


def test_application_links_to_candidate_and_job(active_application, qualified_candidate, python_job):
    assert active_application.resume_id == qualified_candidate.id
    assert active_application.job_id == python_job.id
    assert active_application.match_score == AtsScoringEngine.score_resume(qualified_candidate, python_job)


def test_valid_stage_progression(active_application):
    assert active_application.stage is ApplicationStage.DRAFT
    for stage in (ApplicationStage.SUBMITTED, ApplicationStage.INTERVIEW, ApplicationStage.OFFERED):
        RecruitmentPipeline.move_to_stage(active_application, stage)
        assert active_application.stage is stage


def test_invalid_stage_progression_raises(active_application):
    with pytest.raises(InvalidStatusTransitionError) as caught:
        RecruitmentPipeline.move_to_stage(active_application, ApplicationStage.OFFERED)
    assert str(caught.value) == "Cannot transition application from draft to offered."
    assert active_application.stage is ApplicationStage.DRAFT


@pytest.mark.parametrize("after_interview", [False, True], ids=["submitted", "interview"])
def test_rejected_is_terminal(active_application, after_interview):
    RecruitmentPipeline.move_to_stage(active_application, ApplicationStage.SUBMITTED)
    if after_interview:
        RecruitmentPipeline.move_to_stage(active_application, ApplicationStage.INTERVIEW)
    RecruitmentPipeline.move_to_stage(active_application, ApplicationStage.REJECTED)
    with pytest.raises(InvalidStatusTransitionError):
        RecruitmentPipeline.move_to_stage(active_application, ApplicationStage.SUBMITTED)
    assert active_application.stage is ApplicationStage.REJECTED


def test_ats_score_high_match(qualified_candidate, python_job):
    assert AtsScoringEngine.score_resume(qualified_candidate, python_job) >= 80.0


def test_ats_score_no_skills_match(qualified_candidate, python_job):
    python_job.required_skills = ["Java", "Spring"]
    assert AtsScoringEngine.score_resume(qualified_candidate, python_job) == pytest.approx(
        100 * AtsScoringEngine.EXP_WEIGHT
    )
