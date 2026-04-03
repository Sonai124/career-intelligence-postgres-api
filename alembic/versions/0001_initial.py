"""initial schema

Revision ID: 0001_initial
Revises: None
Create Date: 2026-04-01 00:00:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "candidate_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("email", sa.String(length=255)),
        sa.Column("headline", sa.String(length=255)),
        sa.Column("summary", sa.Text()),
    )

    op.create_table(
        "skills",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=120)),
        sa.UniqueConstraint("slug", name="uq_skills_slug"),
        sa.UniqueConstraint("name", name="uq_skills_name"),
    )

    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("website", sa.String(length=255)),
        sa.UniqueConstraint("name", name="uq_companies_name"),
    )

    op.create_table(
        "role_families",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text()),
        sa.UniqueConstraint("slug", name="uq_role_families_slug"),
        sa.UniqueConstraint("name", name="uq_role_families_name"),
    )

    op.create_table(
        "resume_versions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("candidate_id", sa.Integer(), sa.ForeignKey("candidate_profiles.id"), nullable=False),
        sa.Column("version_label", sa.String(length=120), nullable=False),
        sa.Column("source_path", sa.String(length=255)),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("parsed_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("candidate_id", "version_label", name="uq_resume_versions_candidate_label"),
    )
    op.create_index("ix_resume_versions_candidate_parsed_at", "resume_versions", ["candidate_id", "parsed_at"])

    op.create_table(
        "skill_aliases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("skill_id", sa.Integer(), sa.ForeignKey("skills.id"), nullable=False),
        sa.Column("alias", sa.String(length=120), nullable=False),
        sa.UniqueConstraint("alias", name="uq_skill_aliases_alias"),
    )

    op.create_table(
        "resume_skill_mentions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resume_version_id", sa.Integer(), sa.ForeignKey("resume_versions.id"), nullable=False),
        sa.Column("skill_id", sa.Integer(), sa.ForeignKey("skills.id"), nullable=False),
        sa.Column("evidence", sa.Text()),
        sa.Column("mention_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("confidence", sa.Numeric(4, 3), nullable=False, server_default="1.000"),
        sa.UniqueConstraint("resume_version_id", "skill_id", name="uq_resume_skill_mentions_resume_skill"),
    )
    op.create_index("ix_resume_skill_mentions_resume", "resume_skill_mentions", ["resume_version_id"])

    op.create_table(
        "job_postings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("role_family_id", sa.Integer(), sa.ForeignKey("role_families.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("location", sa.String(length=255)),
        sa.Column("employment_type", sa.String(length=120)),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("source", sa.String(length=120)),
        sa.Column("posted_at", sa.DateTime()),
        sa.Column("external_url", sa.String(length=255)),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )
    op.create_index("ix_job_postings_role_posted_at", "job_postings", ["role_family_id", "posted_at"])
    op.create_index("ix_job_postings_active", "job_postings", ["is_active"])

    op.create_table(
        "job_skill_requirements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("job_posting_id", sa.Integer(), sa.ForeignKey("job_postings.id"), nullable=False),
        sa.Column("skill_id", sa.Integer(), sa.ForeignKey("skills.id"), nullable=False),
        sa.Column("requirement_level", sa.String(length=50), nullable=False, server_default="preferred"),
        sa.Column("weight", sa.Numeric(5, 2), nullable=False, server_default="1.00"),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.UniqueConstraint("job_posting_id", "skill_id", name="uq_job_skill_requirements_job_skill"),
        sa.CheckConstraint("weight >= 0", name="ck_job_skill_requirements_weight_nonnegative"),
    )
    op.create_index("ix_job_skill_requirements_job", "job_skill_requirements", ["job_posting_id"])

    op.create_table(
        "match_runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resume_version_id", sa.Integer(), sa.ForeignKey("resume_versions.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("scoring_version", sa.String(length=50), nullable=False, server_default="v1"),
        sa.Column("notes", sa.Text()),
    )
    op.create_index("ix_match_runs_resume_created_at", "match_runs", ["resume_version_id", "created_at"])

    op.create_table(
        "job_matches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("match_run_id", sa.Integer(), sa.ForeignKey("match_runs.id"), nullable=False),
        sa.Column("job_posting_id", sa.Integer(), sa.ForeignKey("job_postings.id"), nullable=False),
        sa.Column("score", sa.Numeric(5, 2), nullable=False),
        sa.Column("matched_skill_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("missing_skill_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("keyword_overlap", sa.Numeric(5, 2), nullable=False, server_default="0.00"),
        sa.Column("title_alignment", sa.Numeric(5, 2), nullable=False, server_default="0.00"),
        sa.Column("domain_bonus", sa.Numeric(5, 2), nullable=False, server_default="0.00"),
        sa.Column("rationale_json", sa.Text()),
        sa.UniqueConstraint("match_run_id", "job_posting_id", name="uq_job_matches_run_job"),
    )
    op.create_index("ix_job_matches_score", "job_matches", ["score"])

    op.create_table(
        "match_skill_gaps",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("job_match_id", sa.Integer(), sa.ForeignKey("job_matches.id"), nullable=False),
        sa.Column("skill_id", sa.Integer(), sa.ForeignKey("skills.id"), nullable=False),
        sa.Column("gap_type", sa.String(length=20), nullable=False),
        sa.Column("weight", sa.Numeric(5, 2), nullable=False, server_default="1.00"),
        sa.CheckConstraint("gap_type in ('matched', 'missing')", name="ck_match_skill_gaps_gap_type"),
        sa.CheckConstraint("weight >= 0", name="ck_match_skill_gaps_weight_nonnegative"),
    )
    op.create_index("ix_match_skill_gaps_match_gap_type", "match_skill_gaps", ["job_match_id", "gap_type"])

    op.create_table(
        "application_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("candidate_id", sa.Integer(), sa.ForeignKey("candidate_profiles.id"), nullable=False),
        sa.Column("job_posting_id", sa.Integer(), sa.ForeignKey("job_postings.id"), nullable=False),
        sa.Column("event_type", sa.String(length=20), nullable=False),
        sa.Column("event_at", sa.DateTime(), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.CheckConstraint("event_type in ('saved', 'applied', 'interview', 'offer', 'rejected')", name="ck_application_events_event_type"),
    )
    op.create_index("ix_application_events_candidate_event_at", "application_events", ["candidate_id", "event_at"])


def downgrade() -> None:
    op.drop_index("ix_application_events_candidate_event_at", table_name="application_events")
    op.drop_table("application_events")
    op.drop_index("ix_match_skill_gaps_match_gap_type", table_name="match_skill_gaps")
    op.drop_table("match_skill_gaps")
    op.drop_index("ix_job_matches_score", table_name="job_matches")
    op.drop_table("job_matches")
    op.drop_index("ix_match_runs_resume_created_at", table_name="match_runs")
    op.drop_table("match_runs")
    op.drop_index("ix_job_skill_requirements_job", table_name="job_skill_requirements")
    op.drop_table("job_skill_requirements")
    op.drop_index("ix_job_postings_active", table_name="job_postings")
    op.drop_index("ix_job_postings_role_posted_at", table_name="job_postings")
    op.drop_table("job_postings")
    op.drop_index("ix_resume_skill_mentions_resume", table_name="resume_skill_mentions")
    op.drop_table("resume_skill_mentions")
    op.drop_table("skill_aliases")
    op.drop_index("ix_resume_versions_candidate_parsed_at", table_name="resume_versions")
    op.drop_table("resume_versions")
    op.drop_table("role_families")
    op.drop_table("companies")
    op.drop_table("skills")
    op.drop_table("candidate_profiles")