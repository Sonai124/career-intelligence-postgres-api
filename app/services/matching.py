from __future__ import annotations

import json
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import JobMatch, JobPosting, JobSkillRequirement, MatchRun, MatchSkillGap, ResumeVersion, ResumeSkillMention, Skill
from app.services.embeddings import SentenceTransformerEmbedder
from app.services.scoring import score_job_match


def run_match_for_resume(db: Session, resume_version_id: int) -> MatchRun:
    resume = db.get(ResumeVersion, resume_version_id)
    if resume is None:
        raise ValueError(f"Resume version {resume_version_id} not found")

    resume_skill_rows = db.execute(
        select(Skill.slug).join(ResumeSkillMention, ResumeSkillMention.skill_id == Skill.id).where(
            ResumeSkillMention.resume_version_id == resume_version_id
        )
    ).scalars().all()
    resume_skills = list(resume_skill_rows)

    semantic_embedder = SentenceTransformerEmbedder()
    scoring_version = "v2-semantic" if semantic_embedder.is_available else "v1-heuristic"
    notes = "API-triggered run"
    if semantic_embedder.is_enabled:
        if semantic_embedder.is_available:
            notes += f"; semantic model={semantic_embedder.model_name}"
        elif semantic_embedder.load_error:
            notes += f"; semantic fallback reason={semantic_embedder.load_error}"

    match_run = MatchRun(resume_version_id=resume_version_id, scoring_version=scoring_version, notes=notes)
    db.add(match_run)
    db.flush()

    jobs = db.execute(select(JobPosting).where(JobPosting.is_active.is_(True))).scalars().all()

    for job in jobs:
        job_skill_rows = db.execute(
            select(Skill.id, Skill.slug, JobSkillRequirement.weight)
            .join(JobSkillRequirement, JobSkillRequirement.skill_id == Skill.id)
            .where(JobSkillRequirement.job_posting_id == job.id)
        ).all()
        job_skills = [row.slug for row in job_skill_rows]

        semantic_similarity = semantic_embedder.similarity(
            resume.raw_text,
            f"{job.title}\n{job.description}",
        )

        score = score_job_match(
            resume_text=resume.raw_text,
            resume_skills=resume_skills,
            job_text=job.description,
            job_skills=job_skills,
            role_family_slug=job.role_family.slug,
            title=job.title,
            semantic_similarity=semantic_similarity,
        )

        match = JobMatch(
            match_run_id=match_run.id,
            job_posting_id=job.id,
            score=Decimal(str(score.score)),
            matched_skill_count=len(score.matched_skills),
            missing_skill_count=len(score.missing_skills),
            keyword_overlap=Decimal(str(score.keyword_overlap)),
            title_alignment=Decimal(str(score.title_alignment)),
            domain_bonus=Decimal(str(score.domain_bonus)),
            rationale_json=json.dumps(
                {
                    "matched_skills": score.matched_skills,
                    "missing_skills": score.missing_skills,
                    "semantic_similarity": score.semantic_similarity,
                    "semantic_model": semantic_embedder.model_name if semantic_similarity is not None else None,
                    "explanation": score.explanation,
                }
            ),
        )
        db.add(match)
        db.flush()

        weight_by_slug = {row.slug: Decimal(str(row.weight)) for row in job_skill_rows}
        for slug in score.matched_skills:
            skill_id = next(row.id for row in job_skill_rows if row.slug == slug)
            db.add(MatchSkillGap(job_match_id=match.id, skill_id=skill_id, gap_type="matched", weight=weight_by_slug[slug]))
        for slug in score.missing_skills:
            skill_id = next(row.id for row in job_skill_rows if row.slug == slug)
            db.add(MatchSkillGap(job_match_id=match.id, skill_id=skill_id, gap_type="missing", weight=weight_by_slug[slug]))

    db.commit()
    db.refresh(match_run)
    return match_run
