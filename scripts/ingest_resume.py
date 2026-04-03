from __future__ import annotations

from pathlib import Path
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import CandidateProfile, ResumeSkillMention, ResumeVersion, Skill
from app.services.skill_extraction import extract_skills


def _get_or_create_default_candidate(db: Session) -> CandidateProfile:
    candidate = db.execute(select(CandidateProfile).where(CandidateProfile.email == "sonai.bsws124@gmail.com")).scalar_one_or_none()
    if candidate:
        return candidate

    candidate = CandidateProfile(
        full_name="Sonai Biswas",
        email="sonai.bsws124@gmail.com",
        headline="Quantum computing researcher transitioning into backend/data product roles",
        summary="Background in quantum networking, experiment automation, scientific benchmarking, ML, and Dockerized tooling.",
    )
    db.add(candidate)
    db.flush()
    return candidate


def ingest_resume_file(db: Session, file_path: Path, version_label: str) -> ResumeVersion:
    candidate = _get_or_create_default_candidate(db)
    raw_text = file_path.read_text(encoding="utf-8")

    resume = ResumeVersion(
        candidate_id=candidate.id,
        version_label=version_label,
        source_path=str(file_path),
        raw_text=raw_text,
    )
    db.add(resume)
    db.flush()

    extracted = extract_skills(raw_text)
    skills_by_slug = {skill.slug: skill for skill in db.execute(select(Skill)).scalars().all()}

    for item in extracted:
        skill = skills_by_slug.get(item.slug)
        if not skill:
            skill = Skill(slug=item.slug, name=item.name, category=item.category)
            db.add(skill)
            db.flush()
            skills_by_slug[item.slug] = skill

        mention = ResumeSkillMention(
            resume_version_id=resume.id,
            skill_id=skill.id,
            evidence=item.evidence,
            mention_count=item.mentions,
            confidence=Decimal("0.950"),
        )
        db.add(mention)

    db.commit()
    db.refresh(resume)
    return resume


if __name__ == "__main__":
    from app.db.session import SessionLocal

    session = SessionLocal()
    try:
        resume = ingest_resume_file(session, Path("data/sample_resume.md"), "industry-v1")
        print({"resume_version_id": resume.id, "version_label": resume.version_label})
    finally:
        session.close()