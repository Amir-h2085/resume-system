import json
from pathlib import Path

import pytest

from exceptions import ValidationError
from intake import read_resume, receive
from models import ApplicationStage


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "resume.json"


def test_receive_json_resume(python_job):
    resume = read_resume(EXAMPLE)
    app = receive(resume, python_job)
    assert (app.resume_id, app.job_id) == (resume.id, python_job.id)
    assert app.stage is ApplicationStage.SUBMITTED
    assert app.match_score == 68.8
    assert resume.education_records[0].graduation_year == 2023


@pytest.mark.parametrize("key,value,error", [
    ("candidate_name", "  ", "candidate_name"),
    ("skills", {}, "skills"),
    ("skills", [{"name": "Python", "level": "unknown"}], "level"),
    ("experiences", [{"company": "Example", "duration_months": -1}], "duration_months"),
    ("education_records", [{"graduation_year": True}], "graduation_year"),
])
def test_invalid_resume_fields(tmp_path, key, value, error):
    data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    data[key] = value
    path = tmp_path / "resume.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValidationError, match=error):
        read_resume(path)
