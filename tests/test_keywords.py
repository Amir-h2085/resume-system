from models import CandidateResume, JobPosting, Skill, SkillLevel
from services import AtsScoringEngine


def test_keyword_case_whitespace_and_best_duplicate_level():
    job = JobPosting(required_skills=["  PYTHON", "sQl  "], min_experience_years=0)
    resume = CandidateResume(skills=[Skill(" Python ", SkillLevel.LEAD),
                                     Skill("python", SkillLevel.JUNIOR), Skill("SQL", SkillLevel.LEAD)])
    assert AtsScoringEngine.score_resume(resume, job) == 100.0


def test_duplicate_or_blank_requirements_do_not_change_partial_score(python_job):
    resume = CandidateResume(skills=[Skill("SQL", SkillLevel.LEAD)])
    original = AtsScoringEngine.score_resume(resume, python_job)
    python_job.required_skills.extend([" sql", "", "  "])
    assert AtsScoringEngine.score_resume(resume, python_job) == original
