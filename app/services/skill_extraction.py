from __future__ import annotations

import re
from dataclasses import dataclass

from app.services.skill_catalog import SKILL_CATALOG
from app.services.text_utils import normalize_text


@dataclass(frozen=True)
class ExtractedSkill:
    slug: str
    name: str
    category: str
    mentions: int
    evidence: str


def _compile_alias_pattern(alias: str) -> re.Pattern[str]:
    alias = alias.strip().lower()
    if alias.startswith(" ") and alias.endswith(" "):
        escaped = re.escape(alias.strip())
        return re.compile(rf"(?<![a-zA-Z0-9]){escaped}(?![a-zA-Z0-9])")
    escaped = re.escape(alias)
    return re.compile(rf"(?<![a-zA-Z0-9]){escaped}(?![a-zA-Z0-9])")


def extract_skills(text: str) -> list[ExtractedSkill]:
    normalized = normalize_text(text)
    results: list[ExtractedSkill] = []

    for slug, metadata in SKILL_CATALOG.items():
        aliases = metadata["aliases"]
        total_mentions = 0
        hit_alias = None

        for alias in aliases:
            pattern = _compile_alias_pattern(str(alias))
            matches = pattern.findall(normalized)
            if matches:
                total_mentions += len(matches)
                hit_alias = str(alias)

        if total_mentions:
            results.append(
                ExtractedSkill(
                    slug=slug,
                    name=slug.replace("-", " ").title(),
                    category=str(metadata["category"]),
                    mentions=total_mentions,
                    evidence=hit_alias or slug,
                )
            )

    return sorted(results, key=lambda item: (-item.mentions, item.slug))