from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.schemas import GenericRowsResponse, HealthResponse, JobIngestRequest, MatchResponse, MatchRunRequest, ResumeIngestRequest
from app.services.matching import run_match_for_resume
from scripts.ingest_jobs import ingest_jobs_csv
from scripts.ingest_resume import ingest_resume_file

app = FastAPI(title=settings.app_name, version="1.0.0")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", app=settings.app_name)


@app.post("/api/v1/resumes/ingest")
def ingest_resume(payload: ResumeIngestRequest, db: Session = Depends(get_db)):
    path = Path(payload.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Resume file not found: {payload.file_path}")

    resume_version = ingest_resume_file(db=db, file_path=path, version_label=payload.version_label)
    return {"resume_version_id": resume_version.id, "version_label": resume_version.version_label}


@app.post("/api/v1/jobs/ingest")
def ingest_jobs(payload: JobIngestRequest, db: Session = Depends(get_db)):
    path = Path(payload.csv_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"CSV not found: {payload.csv_path}")

    inserted = ingest_jobs_csv(db=db, csv_path=path)
    return {"jobs_loaded": inserted}


@app.post("/api/v1/match/run", response_model=MatchResponse)
def run_match(payload: MatchRunRequest, db: Session = Depends(get_db)) -> MatchResponse:
    try:
        match_run = run_match_for_resume(db, payload.resume_version_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    rows = db.execute(
        text("SELECT COUNT(*) AS cnt FROM job_matches WHERE match_run_id = :match_run_id"),
        {"match_run_id": match_run.id},
    ).mappings().one()

    return MatchResponse(match_run_id=match_run.id, jobs_scored=int(rows["cnt"]))


@app.get("/api/v1/reports/latest-matches", response_model=GenericRowsResponse)
def latest_matches(limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)) -> GenericRowsResponse:
    rows = db.execute(
        text(
            """
            SELECT *
            FROM analytics.v_latest_job_matches
            ORDER BY score DESC, posted_at DESC NULLS LAST
            LIMIT :limit
            """
        ),
        {"limit": limit},
    ).mappings().all()
    return GenericRowsResponse(rows=[dict(row) for row in rows], count=len(rows))


@app.get("/api/v1/reports/top-missing-skills", response_model=GenericRowsResponse)
def top_missing_skills(
    role_family: str = Query(...),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> GenericRowsResponse:
    rows = db.execute(
        text(
            """
            SELECT *
            FROM analytics.v_top_missing_skills
            WHERE role_family_slug = :role_family
            ORDER BY missing_count DESC, total_missing_weight DESC
            LIMIT :limit
            """
        ),
        {"role_family": role_family, "limit": limit},
    ).mappings().all()
    return GenericRowsResponse(rows=[dict(row) for row in rows], count=len(rows), role_family=role_family)


@app.get("/api/v1/reports/role-family-fit", response_model=GenericRowsResponse)
def role_family_fit(db: Session = Depends(get_db)) -> GenericRowsResponse:
    db.execute(text("REFRESH MATERIALIZED VIEW analytics.mv_role_family_fit"))
    rows = db.execute(
        text(
            """
            SELECT *
            FROM analytics.mv_role_family_fit
            ORDER BY avg_score DESC, jobs_evaluated DESC
            """
        )
    ).mappings().all()
    return GenericRowsResponse(rows=[dict(row) for row in rows], count=len(rows))