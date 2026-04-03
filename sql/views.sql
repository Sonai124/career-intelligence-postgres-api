CREATE SCHEMA IF NOT EXISTS analytics;

CREATE OR REPLACE VIEW analytics.v_latest_job_matches AS
WITH latest_match_run AS (
    SELECT MAX(id) AS match_run_id
    FROM match_runs
)
SELECT
    jm.id AS job_match_id,
    mr.id AS match_run_id,
    rv.version_label,
    jp.id AS job_posting_id,
    jp.title,
    c.name AS company_name,
    rf.slug AS role_family_slug,
    jm.score,
    jm.matched_skill_count,
    jm.missing_skill_count,
    jm.keyword_overlap,
    jm.title_alignment,
    jm.domain_bonus,
    jp.location,
    jp.posted_at,
    jm.rationale_json
FROM job_matches jm
JOIN latest_match_run lmr ON lmr.match_run_id = jm.match_run_id
JOIN match_runs mr ON mr.id = jm.match_run_id
JOIN resume_versions rv ON rv.id = mr.resume_version_id
JOIN job_postings jp ON jp.id = jm.job_posting_id
JOIN companies c ON c.id = jp.company_id
JOIN role_families rf ON rf.id = jp.role_family_id;

CREATE OR REPLACE VIEW analytics.v_top_missing_skills AS
SELECT
    rf.slug AS role_family_slug,
    s.name AS skill_name,
    COUNT(*)::INT AS missing_count,
    ROUND(SUM(msg.weight), 2) AS total_missing_weight
FROM match_skill_gaps msg
JOIN job_matches jm ON jm.id = msg.job_match_id
JOIN job_postings jp ON jp.id = jm.job_posting_id
JOIN role_families rf ON rf.id = jp.role_family_id
JOIN skills s ON s.id = msg.skill_id
WHERE msg.gap_type = 'missing'
GROUP BY rf.slug, s.name;

CREATE MATERIALIZED VIEW IF NOT EXISTS analytics.mv_role_family_fit AS
SELECT
    rf.slug AS role_family_slug,
    ROUND(AVG(jm.score), 2) AS avg_score,
    COUNT(*)::INT AS jobs_evaluated,
    ROUND(AVG(jm.keyword_overlap), 2) AS avg_keyword_overlap,
    ROUND(AVG(jm.title_alignment), 2) AS avg_title_alignment
FROM job_matches jm
JOIN job_postings jp ON jp.id = jm.job_posting_id
JOIN role_families rf ON rf.id = jp.role_family_id
GROUP BY rf.slug;

CREATE INDEX IF NOT EXISTS ix_mv_role_family_fit_slug
    ON analytics.mv_role_family_fit (role_family_slug);