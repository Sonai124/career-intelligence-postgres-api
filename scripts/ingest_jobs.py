from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Company, JobPosting, JobSkillRequirement, RoleFamily, Skill
from app.services.skill_extraction import extract_skills


ROLE_FAMILY_DESCRIPTIONS = {
    "quantum-software": "Quantum algorithm, simulation, and error-correction oriented engineering roles.",
    "quantum-networking": "Quantum networking, scheduling, simulation, and systems research roles.",
    "ml-platform": "Machine learning engineering or scientific ML platform roles.",
    "backend-data": "Backend, data, analytics, and platform engineering roles.",
    "nlp-recruiting": "NLP/recruiting intelligence product roles.",
}


def _get_or_create_company(db: Session, name: str) -> Company:
    company = db.execute(select(Company).where(Company.name == name)).scalar_one_or_none()
    if company:
        return company
    company = Company(name=name)
    db.add(company)
    db.flush()
    return company


def _get_or_create_role_family(db: Session, slug: str) -> RoleFamily:
    role_family = db.execute(select(RoleFamily).where(RoleFamily.slug == slug)).scalar_one_or_none()
    if role_family:
        return role_family
    role_family = RoleFamily(slug=slug, name=slug.replace("-", " ").title(), description=ROLE_FAMILY_DESCRIPTIONS.get(slug))
    db.add(role_family)
    db.flush()
    return role_family


def _get_or_create_skill(db: Session, slug: str, name: str, category: str) -> Skill:
    skill = db.execute(select(Skill).where(Skill.slug == slug)).scalar_one_or_none()
    if skill:
        return skill
    skill = Skill(slug=slug, name=name, category=category)
    db.add(skill)
    db.flush()
    return skill


def ingest_jobs_csv(db: Session, csv_path: Path) -> int:
    df = pd.read_csv(csv_path)
    inserted = 0

    for _, row in df.iterrows():
        company = _get_or_create_company(db, row["company"])
        role_family = _get_or_create_role_family(db, row["role_family"])

        job = JobPosting(
            company_id=company.id,
            role_family_id=role_family.id,
            title=row["title"],
            location=row.get("location"),
            employment_type=row.get("employment_type"),
            description=row["description"],
            source=row.get("source", "seed"),
            posted_at=datetime.fromisoformat(row["posted_at"]) if pd.notna(row["posted_at"]) else None,
            external_url=row.get("external_url") if pd.notna(row.get("external_url")) else None,
            is_active=bool(row.get("is_active", True)),
        )
        db.add(job)
        db.flush()
        inserted += 1

        extracted = extract_skills(str(row["description"]))
        for item in extracted:
            skill = _get_or_create_skill(db, item.slug, item.name, item.category)
            requirement_level = "required" if item.slug in {"python", "docker", "qiskit", "fastapi"} else "preferred"
            weight = Decimal("2.00") if requirement_level == "required" else Decimal("1.00")
            req = JobSkillRequirement(
                job_posting_id=job.id,
                skill_id=skill.id,
                requirement_level=requirement_level,
                is_required=requirement_level == "required",
                weight=weight,
            )
            db.add(req)

    db.commit()
    return inserted


if __name__ == "__main__":
    from app.db.session import SessionLocal

    session = SessionLocal()
    try:
        rows = ingest_jobs_csv(session, Path("data/sample_jobs.csv"))
        print({"jobs_loaded": rows})
    finally:
        session.close()