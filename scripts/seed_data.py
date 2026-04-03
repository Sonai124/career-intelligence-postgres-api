from __future__ import annotations

from pathlib import Path

from sqlalchemy import select

from app.db.session import SessionLocal
from app.db.models import Skill
from app.services.skill_catalog import SKILL_CATALOG
from scripts.ingest_jobs import ingest_jobs_csv
from scripts.ingest_resume import ingest_resume_file
from app.services.matching import run_match_for_resume


def seed_skill_catalog(session):
    existing = {skill.slug for skill in session.execute(select(Skill)).scalars().all()}
    for slug, metadata in SKILL_CATALOG.items():
        if slug not in existing:
            session.add(
                Skill(
                    slug=slug,
                    name=slug.replace("-", " ").title(),
                    category=str(metadata["category"]),
                )
            )
    session.commit()


def main() -> None:
    session = SessionLocal()
    try:
        seed_skill_catalog(session)
        ingest_jobs_csv(session, Path("data/sample_jobs.csv"))
        resume = ingest_resume_file(session, Path("data/sample_resume.md"), "industry-v1")
        match_run = run_match_for_resume(session, resume.id)
        print(
            {
                "status": "seeded",
                "resume_version_id": resume.id,
                "match_run_id": match_run.id,
            }
        )
    finally:
        session.close()


if __name__ == "__main__":
    main()