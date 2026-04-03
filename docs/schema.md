# Schema

## Tables

### `candidate_profiles`
One row per candidate.

### `resume_versions`
Stores raw resume text and version labels so score history can be compared over time.

### `skills`
Canonical skills table.

### `skill_aliases`
Alias normalization for surface forms such as:
- `postgresql` -> `sql`
- `sklearn` -> `scikit-learn`

### `resume_skill_mentions`
Feature table linking resume versions to canonical skills.

### `companies`
Normalized company dimension.

### `role_families`
Examples:
- `quantum-software`
- `quantum-networking`
- `ml-platform`
- `backend-data`
- `nlp-recruiting`

### `job_postings`
Stores job metadata and descriptions.

### `job_skill_requirements`
Normalized required / preferred skill rows with weights.

### `match_runs`
A versioned scoring run for a given resume version.

### `job_matches`
Stores the scored outcome for each job during a run.

### `match_skill_gaps`
Normalized matched / missing skill rows used for analytics.

### `application_events`
Optional table for saved/applied/interview/offer history.

## Why this schema is stronger than a simple resume tool

- keeps **history**
- supports **reporting**
- allows **weighted requirements**
- makes **top missing skills** queryable in SQL
- separates **raw text**, **features**, and **results**

## Indexing choices

- resume version time history
- job posting recency by role family
- job match score lookups
- application event timeline
- materialized view index on role family

## Analytics layer

### `analytics.v_latest_job_matches`
Latest match run flattened for dashboard/API use.

### `analytics.v_top_missing_skills`
Aggregates missing skills by role family.

### `analytics.mv_role_family_fit`
Average fit by role family; useful for dashboard cards and trend snapshots.