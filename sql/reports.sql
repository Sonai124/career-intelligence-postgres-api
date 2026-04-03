-- 1) Best matches for latest resume version
SELECT *
FROM analytics.v_latest_job_matches
ORDER BY score DESC, posted_at DESC NULLS LAST
LIMIT 10;

-- 2) Top missing skills by role family
SELECT role_family_slug, skill_name, missing_count, total_missing_weight
FROM analytics.v_top_missing_skills
WHERE role_family_slug = 'quantum-software'
ORDER BY missing_count DESC, total_missing_weight DESC
LIMIT 10;

-- 3) Role-family fit summary
REFRESH MATERIALIZED VIEW analytics.mv_role_family_fit;

SELECT *
FROM analytics.mv_role_family_fit
ORDER BY avg_score DESC, jobs_evaluated DESC;

-- 4) Jobs with highest missing skill count
SELECT
    title,
    company_name,
    role_family_slug,
    missing_skill_count,
    score
FROM analytics.v_latest_job_matches
ORDER BY missing_skill_count DESC, score DESC
LIMIT 10;