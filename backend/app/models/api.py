from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class RunRequest(BaseModel):
    task: str = Field(min_length=3, max_length=5000)
    retrieval_mode: Literal["B0"] = "B0"


class RunSubmitted(BaseModel):
    run_id: str
    job_id: str
    status: str


class JobDetails(BaseModel):
    id: str
    run_id: str
    status: str
    error: str | None
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None


class RunDetails(BaseModel):
    id: str
    task: str
    retrieval_mode: str
    model_id: str
    status: str
    config_hash: str
    patch: dict | None
    created_at: datetime
    finished_at: datetime | None
