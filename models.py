from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional
import uuid

class SkillLevel(Enum):
    JUNIOR = 1
    MID = 2
    SENIOR = 3
    LEAD = 4

class ApplicationStage(Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    INTERVIEW = "interview"
    OFFERED = "offered"
    REJECTED = "rejected"

@dataclass
class Skill:
    name: str
    level: SkillLevel = SkillLevel.MID

@dataclass
class WorkExperience:
    company: str
    duration_months: int

@dataclass
class EducationRecord:
    institution: str
    degree: str
    field_of_study: str
    graduation_year: Optional[int] = None

@dataclass
class CandidateResume:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    candidate_name: str = ""
    email: str = ""
    skills: List[Skill] = field(default_factory=list)
    experiences: List[WorkExperience] = field(default_factory=list)
    education_records: List[EducationRecord] = field(default_factory=list)

    @property
    def total_experience_years(self) -> float:
        return round(sum(e.duration_months for e in self.experiences) / 12.0, 1)

@dataclass
class JobPosting:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    required_skills: List[str] = field(default_factory=list)
    min_experience_years: float = 2.0

@dataclass
class JobApplication:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    resume_id: str = ""
    job_id: str = ""
    match_score: float = 0.0
    stage: ApplicationStage = ApplicationStage.DRAFT
