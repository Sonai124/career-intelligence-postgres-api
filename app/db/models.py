from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(255))
    headline: Mapped[Optional[str]] = mapped_column(String(255))
    summary: Mapped[Optional[str]] = mapped_column(Text)

    resume_versions: Mapped[list["ResumeVersion"]] = relationship(back_populates="candidate")
    application_events: Mapped[list["ApplicationEvent"]] = relationship(back_populates="candidate")


class ResumeVersion(Base):
    __tablename__ = "resume_versions"
    __table_args__ = (
        UniqueConstraint("candidate_id", "version_label", name="uq_resume_versions_candidate_label"),
        Index("ix_resume_versions_candidate_parsed_at", "candidate_id", "parsed_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidate_profiles.id"), nullable=False)
    version_label: Mapped[str] = mapped_column(String(120), nullable=False)
    source_path: Mapped[Optional[str]] = mapped_column(String(255))
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    parsed_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, nullable=False)

    candidate: Mapped["CandidateProfile"] = relationship(back_populates="resume_versions")
    skill_mentions: Mapped[list["ResumeSkillMention"]] = relationship(back_populates="resume_version")
    match_runs: Mapped[list["MatchRun"]] = relationship(back_populates="resume_version")


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_skills_slug"),
        UniqueConstraint("name", name="uq_skills_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(120))

    aliases: Mapped[list["SkillAlias"]] = relationship(back_populates="skill")
    resume_mentions: Mapped[list["ResumeSkillMention"]] = relationship(back_populates="skill")
    job_requirements: Mapped[list["JobSkillRequirement"]] = relationship(back_populates="skill")
    gaps: Mapped[list["MatchSkillGap"]] = relationship(back_populates="skill")


class SkillAlias(Base):
    __tablename__ = "skill_aliases"
    __table_args__ = (
        UniqueConstraint("alias", name="uq_skill_aliases_alias"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"), nullable=False)
    alias: Mapped[str] = mapped_column(String(120), nullable=False)

    skill: Mapped["Skill"] = relationship(back_populates="aliases")


class ResumeSkillMention(Base):
    __tablename__ = "resume_skill_mentions"
    __table_args__ = (
        UniqueConstraint("resume_version_id", "skill_id", name="uq_resume_skill_mentions_resume_skill"),
        Index("ix_resume_skill_mentions_resume", "resume_version_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    resume_version_id: Mapped[int] = mapped_column(ForeignKey("resume_versions.id"), nullable=False)
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"), nullable=False)
    evidence: Mapped[Optional[str]] = mapped_column(Text)
    mention_count: Mapped[int] = mapped_column(default=1, nullable=False)
    confidence: Mapped[Decimal] = mapped_column(Numeric(4, 3), default=Decimal("1.000"), nullable=False)

    resume_version: Mapped["ResumeVersion"] = relationship(back_populates="skill_mentions")
    skill: Mapped["Skill"] = relationship(back_populates="resume_mentions")


class Company(Base):
    __tablename__ = "companies"
    __table_args__ = (
        UniqueConstraint("name", name="uq_companies_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    website: Mapped[Optional[str]] = mapped_column(String(255))

    jobs: Mapped[list["JobPosting"]] = relationship(back_populates="company")


class RoleFamily(Base):
    __tablename__ = "role_families"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_role_families_slug"),
        UniqueConstraint("name", name="uq_role_families_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    jobs: Mapped[list["JobPosting"]] = relationship(back_populates="role_family")


class JobPosting(Base):
    __tablename__ = "job_postings"
    __table_args__ = (
        Index("ix_job_postings_role_posted_at", "role_family_id", "posted_at"),
        Index("ix_job_postings_active", "is_active"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    role_family_id: Mapped[int] = mapped_column(ForeignKey("role_families.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(255))
    employment_type: Mapped[Optional[str]] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[Optional[str]] = mapped_column(String(120))
    posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=False))
    external_url: Mapped[Optional[str]] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    company: Mapped["Company"] = relationship(back_populates="jobs")
    role_family: Mapped["RoleFamily"] = relationship(back_populates="jobs")
    requirements: Mapped[list["JobSkillRequirement"]] = relationship(back_populates="job_posting")
    job_matches: Mapped[list["JobMatch"]] = relationship(back_populates="job_posting")
    application_events: Mapped[list["ApplicationEvent"]] = relationship(back_populates="job_posting")


class JobSkillRequirement(Base):
    __tablename__ = "job_skill_requirements"
    __table_args__ = (
        UniqueConstraint("job_posting_id", "skill_id", name="uq_job_skill_requirements_job_skill"),
        Index("ix_job_skill_requirements_job", "job_posting_id"),
        CheckConstraint("weight >= 0", name="ck_job_skill_requirements_weight_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    job_posting_id: Mapped[int] = mapped_column(ForeignKey("job_postings.id"), nullable=False)
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"), nullable=False)
    requirement_level: Mapped[str] = mapped_column(String(50), default="preferred", nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("1.00"), nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    job_posting: Mapped["JobPosting"] = relationship(back_populates="requirements")
    skill: Mapped["Skill"] = relationship(back_populates="job_requirements")


class MatchRun(Base):
    __tablename__ = "match_runs"
    __table_args__ = (
        Index("ix_match_runs_resume_created_at", "resume_version_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    resume_version_id: Mapped[int] = mapped_column(ForeignKey("resume_versions.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, nullable=False)
    scoring_version: Mapped[str] = mapped_column(String(50), default="v1", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    resume_version: Mapped["ResumeVersion"] = relationship(back_populates="match_runs")
    matches: Mapped[list["JobMatch"]] = relationship(back_populates="match_run")


class JobMatch(Base):
    __tablename__ = "job_matches"
    __table_args__ = (
        UniqueConstraint("match_run_id", "job_posting_id", name="uq_job_matches_run_job"),
        Index("ix_job_matches_score", "score"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    match_run_id: Mapped[int] = mapped_column(ForeignKey("match_runs.id"), nullable=False)
    job_posting_id: Mapped[int] = mapped_column(ForeignKey("job_postings.id"), nullable=False)
    score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    matched_skill_count: Mapped[int] = mapped_column(default=0, nullable=False)
    missing_skill_count: Mapped[int] = mapped_column(default=0, nullable=False)
    keyword_overlap: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"), nullable=False)
    title_alignment: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"), nullable=False)
    domain_bonus: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"), nullable=False)
    rationale_json: Mapped[Optional[str]] = mapped_column(Text)

    match_run: Mapped["MatchRun"] = relationship(back_populates="matches")
    job_posting: Mapped["JobPosting"] = relationship(back_populates="job_matches")
    gaps: Mapped[list["MatchSkillGap"]] = relationship(back_populates="job_match")


class MatchSkillGap(Base):
    __tablename__ = "match_skill_gaps"
    __table_args__ = (
        Index("ix_match_skill_gaps_match_gap_type", "job_match_id", "gap_type"),
        CheckConstraint("gap_type in ('matched', 'missing')", name="ck_match_skill_gaps_gap_type"),
        CheckConstraint("weight >= 0", name="ck_match_skill_gaps_weight_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    job_match_id: Mapped[int] = mapped_column(ForeignKey("job_matches.id"), nullable=False)
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"), nullable=False)
    gap_type: Mapped[str] = mapped_column(String(20), nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("1.00"), nullable=False)

    job_match: Mapped["JobMatch"] = relationship(back_populates="gaps")
    skill: Mapped["Skill"] = relationship(back_populates="gaps")


class ApplicationEvent(Base):
    __tablename__ = "application_events"
    __table_args__ = (
        Index("ix_application_events_candidate_event_at", "candidate_id", "event_at"),
        CheckConstraint(
            "event_type in ('saved', 'applied', 'interview', 'offer', 'rejected')",
            name="ck_application_events_event_type",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidate_profiles.id"), nullable=False)
    job_posting_id: Mapped[int] = mapped_column(ForeignKey("job_postings.id"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(20), nullable=False)
    event_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    candidate: Mapped["CandidateProfile"] = relationship(back_populates="application_events")
    job_posting: Mapped["JobPosting"] = relationship(back_populates="application_events")