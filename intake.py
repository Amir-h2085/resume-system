"""Receive one UTF-8 JSON resume and submit it to the sample job (in memory)."""
import argparse
import json
from pathlib import Path

from exceptions import ValidationError
from models import (
    ApplicationStage, CandidateResume, EducationRecord, JobApplication,
    JobPosting, Skill, SkillLevel, WorkExperience,
)
from services import AtsScoringEngine, RecruitmentPipeline


def _text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{key}: expected non-empty text")
    return value.strip()


def _rows(record, key):
    rows = record.get(key, [])
    if not isinstance(rows, list) or not all(isinstance(item, dict) for item in rows):
        raise ValidationError(f"{key}: expected a list of objects")
    return rows


def read_resume(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValidationError("resume: expected an object")
    resume = CandidateResume(candidate_name=_text(data, "candidate_name"), email=_text(data, "email"))
    for item in _rows(data, "skills"):
        level = _text(item, "level").upper()
        if level not in SkillLevel.__members__:
            raise ValidationError("level: choose JUNIOR, MID, SENIOR or LEAD")
        resume.skills.append(Skill(_text(item, "name"), SkillLevel[level]))
    for item in _rows(data, "experiences"):
        months = item.get("duration_months")
        if type(months) is not int or months < 0:
            raise ValidationError("duration_months: expected a non-negative integer")
        resume.experiences.append(WorkExperience(_text(item, "company"), months))
    for item in _rows(data, "education_records"):
        year = item.get("graduation_year")
        if year is not None and (type(year) is not int or year <= 0):
            raise ValidationError("graduation_year: expected a positive integer or null")
        resume.education_records.append(EducationRecord(
            _text(item, "institution"), _text(item, "degree"), _text(item, "field_of_study"), year
        ))
    return resume


def receive(resume, job):
    app = JobApplication(resume_id=resume.id, job_id=job.id,
                         match_score=AtsScoringEngine.score_resume(resume, job))
    RecruitmentPipeline.move_to_stage(app, ApplicationStage.SUBMITTED)
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resume", type=Path, help="Path to a UTF-8 JSON resume")
    args = parser.parse_args()
    try:
        resume = read_resume(args.resume)
    except (OSError, ValueError, ValidationError) as error:
        parser.exit(2, f"Invalid resume: {error}\n")
    job = JobPosting(title="Backend Engineer", required_skills=["Python", "SQL"], min_experience_years=2)
    app = receive(resume, job)
    print(json.dumps({
        "job": job.title, "application_id": app.id, "stage": app.stage.value,
        "education_records": len(resume.education_records), "match_score": app.match_score,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
