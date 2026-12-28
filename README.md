# Resume & Job Application ATS Platform

A standalone software system for processing candidate CVs, matching required technical skills, and tracking applicant recruitment pipelines.

## Structure
* `models.py`: Candidate profiles, skills, job postings, and applications.
* `exceptions.py`: Recruitment pipeline domain errors.
* `services.py`: ATS keyword scoring engine and recruitment stage manager.
* `tests/`: Automated unit and state machine test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
