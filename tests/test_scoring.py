from app.services.scoring import score_job_match


def test_score_job_match_rewards_overlap():
    score = score_job_match(
        resume_text="Python Docker FastAPI SQL Qiskit benchmarking",
        resume_skills=["python", "docker", "fastapi", "sql", "qiskit"],
        job_text="Build a FastAPI and PostgreSQL service in Python with Docker.",
        job_skills=["python", "docker", "fastapi", "sql"],
        role_family_slug="backend-data",
        title="Backend Engineer",
    )
    assert score.score > 70
    assert "python" in score.matched_skills
    assert score.missing_skills == []


def test_score_job_match_exposes_missing_skills():
    score = score_job_match(
        resume_text="Python benchmarking quantum computing",
        resume_skills=["python", "benchmarking", "quantum-computing"],
        job_text="Need Python, Docker, SQL and FastAPI.",
        job_skills=["python", "docker", "sql", "fastapi"],
        role_family_slug="backend-data",
        title="Backend Engineer",
    )
    assert "docker" in score.missing_skills
    assert "sql" in score.missing_skills