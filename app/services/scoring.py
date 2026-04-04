from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

from app.services.text_utils import token_counts, tokenize


@dataclass(frozen=True)
class JobScore:
    score: float
    matched_skills: list[str]
    missing_skills: list[str]
    keyword_overlap: float
    title_alignment: float
    domain_bonus: float
    semantic_similarity: float
    explanation: str


ROLE_KEYWORDS = {
    "quantum-software": {"quantum", "qiskit", "error", "correction", "optimization", "simulator"},
    "quantum-networking": {"network", "scheduler", "entanglement", "qkd", "simulation"},
    "ml-platform": {"machine", "learning", "pytorch", "tensorflow", "benchmarking", "python"},
    "backend-data": {"api", "backend", "fastapi", "docker", "sql", "postgresql", "pipeline"},
    "nlp-recruiting": {"resume", "nlp", "tf-idf", "similarity", "fastapi", "python"},
}


def _overlap_ratio(left: Iterable[str], right: Iterable[str]) -> float:
    left_set = set(left)
    right_set = set(right)
    if not right_set:
        return 0.0
    return len(left_set & right_set) / len(right_set)


def _clamp_probability(value: Optional[float]) -> float:
    if value is None:
        return 0.0
    return max(0.0, min(value, 1.0))


def score_job_match(
    *,
    resume_text: str,
    resume_skills: list[str],
    job_text: str,
    job_skills: list[str],
    role_family_slug: str,
    title: str,
    semantic_similarity: Optional[float] = None,
) -> JobScore:
    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))

    skill_component = (len(matched) / len(set(job_skills))) if job_skills else 0.0
    keyword_component = _overlap_ratio(tokenize(resume_text), tokenize(job_text))

    title_tokens = tokenize(title)
    resume_counts = token_counts(resume_text)
    title_alignment = sum(1 for token in title_tokens if token in resume_counts) / max(len(title_tokens), 1)

    domain_targets = ROLE_KEYWORDS.get(role_family_slug, set())
    domain_bonus = _overlap_ratio(tokenize(resume_text), domain_targets)

    evidence_bonus = 1.0 if {"docker", "python"} & set(resume_skills) else 0.0
    semantic_component = _clamp_probability(semantic_similarity)

    if semantic_similarity is None:
        final_score = (
            skill_component * 55
            + keyword_component * 20
            + title_alignment * 10
            + domain_bonus * 10
            + evidence_bonus * 5
        )
    else:
        final_score = (
            skill_component * 40
            + keyword_component * 15
            + title_alignment * 10
            + domain_bonus * 10
            + evidence_bonus * 5
            + semantic_component * 20
        )

    final_score = round(min(final_score, 100.0), 2)

    explanation_parts = [
        f"Matched {len(matched)} of {len(set(job_skills)) or 0} job skills",
        f"keyword overlap={keyword_component:.2f}",
        f"title alignment={title_alignment:.2f}",
        f"domain bonus={domain_bonus:.2f}",
    ]
    if semantic_similarity is not None:
        explanation_parts.append(f"semantic similarity={semantic_component:.2f}")

    explanation = "; ".join(explanation_parts) + "."

    return JobScore(
        score=final_score,
        matched_skills=matched,
        missing_skills=missing,
        keyword_overlap=round(keyword_component * 100, 2),
        title_alignment=round(title_alignment * 100, 2),
        domain_bonus=round(domain_bonus * 100, 2),
        semantic_similarity=round(semantic_component * 100, 2),
        explanation=explanation,
    )
