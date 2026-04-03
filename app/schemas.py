from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app: str


class ResumeIngestRequest(BaseModel):
    file_path: str = Field(..., examples=["data/sample_resume.md"])
    version_label: str = Field(..., examples=["industry-v2"])


class JobIngestRequest(BaseModel):
    csv_path: str = Field(..., examples=["data/sample_jobs.csv"])


class MatchRunRequest(BaseModel):
    resume_version_id: int


class MatchResponse(BaseModel):
    match_run_id: int
    jobs_scored: int


class GenericRowsResponse(BaseModel):
    rows: list[dict[str, Any]]
    count: int
    role_family: Optional[str] = None