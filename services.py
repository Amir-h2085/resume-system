from typing import Dict, Set
from exceptions import InvalidStatusTransitionError
from models import CandidateResume, JobPosting, JobApplication, ApplicationStage

class AtsScoringEngine:
    SKILL_WEIGHT = 0.80
    EXP_WEIGHT = 0.20

    @classmethod
    def score_resume(cls, resume: CandidateResume, job: JobPosting) -> float:
        required = {name.strip().casefold() for name in job.required_skills if name.strip()}
        if not required:
            return 100.0

        best_level: Dict[str, int] = {}
        for skill in resume.skills:
            key = skill.name.strip().casefold()
            if key:
                best_level[key] = max(best_level.get(key, 0), skill.level.value)

        skill_score = sum(best_level.get(key, 0) for key in required) / (4 * len(required))
        exp_score = 1.0
        if job.min_experience_years > 0:
            exp_score = min(1.0, max(0.0, resume.total_experience_years / job.min_experience_years))

        return round(100 * (skill_score * cls.SKILL_WEIGHT + exp_score * cls.EXP_WEIGHT), 1)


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
