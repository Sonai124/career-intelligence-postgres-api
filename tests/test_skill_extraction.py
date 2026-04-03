from app.services.skill_extraction import extract_skills


def test_extract_skills_finds_quantum_and_platform_terms():
    text = "Python Docker Qiskit quantum error correction FastAPI benchmarking"
    slugs = [item.slug for item in extract_skills(text)]
    assert "python" in slugs
    assert "docker" in slugs
    assert "qiskit" in slugs
    assert "quantum-error-correction" in slugs
    assert "fastapi" in slugs