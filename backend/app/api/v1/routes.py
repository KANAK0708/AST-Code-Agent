import hashlib
import json
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.app.db.models import Job, Run
from backend.app.db.session import get_db
from backend.app.models.api import JobDetails, RunDetails, RunRequest, RunSubmitted
from backend.app.providers.mock_llm import MockLLMProvider


router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def ready(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="database unavailable") from exc
    return {"status": "ready"}


@router.post("/runs", response_model=RunSubmitted, status_code=status.HTTP_202_ACCEPTED)
def create_run(request: RunRequest, db: Session = Depends(get_db)) -> RunSubmitted:
    config = {"retrieval_mode": request.retrieval_mode, "model_id": MockLLMProvider.model_id, "provider": "mock"}
    canonical = json.dumps(config, sort_keys=True, separators=(",", ":"))
    run_id, job_id = str(uuid4()), str(uuid4())
    run = Run(
        id=run_id, task=request.task, retrieval_mode=request.retrieval_mode,
        model_id=MockLLMProvider.model_id, config_json=config,
        config_hash=hashlib.sha256(canonical.encode()).hexdigest(), status="queued",
    )
    job = Job(id=job_id, run_id=run_id, status="queued")
    db.add_all([run, job])
    db.commit()
    return RunSubmitted(run_id=run_id, job_id=job_id, status="queued")


@router.get("/jobs/{job_id}", response_model=JobDetails)
def get_job(job_id: str, db: Session = Depends(get_db)) -> JobDetails:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")
    return JobDetails.model_validate(job, from_attributes=True)


@router.get("/runs/{run_id}", response_model=RunDetails)
def get_run(run_id: str, db: Session = Depends(get_db)) -> RunDetails:
    run = db.get(Run, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    return RunDetails(
        id=run.id, task=run.task, retrieval_mode=run.retrieval_mode,
        model_id=run.model_id, status=run.status, config_hash=run.config_hash,
        patch=run.patch_json, created_at=run.created_at, finished_at=run.finished_at,
    )
