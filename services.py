from typing import Dict, Set
from exceptions import InvalidStatusTransitionError
from models import CandidateResume, JobPosting, JobApplication, ApplicationStage

class AtsScoringEngine:
    SKILL_WEIGHT = 0.80
    EXP_WEIGHT = 0.20

    @classmethod
    def score_resume(cls, resume: CandidateResume, job: JobPosting) -> float:
        if not job.required_skills:
            return 100.0

        resume_skills: Dict[str, int] = {
            s.name.strip().lower(): s.level.value for s in resume.skills
        }
        
        matched_points = sum(
            resume_skills[r.strip().lower()] / 4.0
            for r in job.required_skills if r.strip().lower() in resume_skills
        )
        
        skill_score = min(1.0, matched_points / len(job.required_skills))
        exp_score = 1.0 if job.min_experience_years <= 0 else min(1.0, resume.total_experience_years / job.min_experience_years)

        total = (skill_score * cls.SKILL_WEIGHT) + (exp_score * cls.EXP_WEIGHT)
        return round(total * 100.0, 1)


class RecruitmentPipeline:
    PROGRESSIONS: Dict[ApplicationStage, Set[ApplicationStage]] = {
        ApplicationStage.DRAFT: {ApplicationStage.SUBMITTED},
        ApplicationStage.SUBMITTED: {ApplicationStage.INTERVIEW, ApplicationStage.REJECTED},
        ApplicationStage.INTERVIEW: {ApplicationStage.OFFERED, ApplicationStage.REJECTED},
        ApplicationStage.OFFERED: set(),
        ApplicationStage.REJECTED: set(),
    }

    @classmethod
    def move_to_stage(cls, app: JobApplication, next_stage: ApplicationStage) -> None:
        allowed = cls.PROGRESSIONS.get(app.stage, set())
        if next_stage not in allowed:
            raise InvalidStatusTransitionError(
                f"Cannot transition application from {app.stage.value} to {next_stage.value}."
            )
        app.stage = next_stage
