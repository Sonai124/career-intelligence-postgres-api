from __future__ import annotations

import logging
import os
from functools import lru_cache
from typing import Optional

logger = logging.getLogger(__name__)


def _env_flag(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


class SentenceTransformerEmbedder:
    """Lazy sentence-transformer wrapper with a safe heuristic fallback path."""

    def __init__(self, model_name: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        self.model_name = model_name or os.getenv(
            "CAREER_INTEL_EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        )
        self.is_enabled = enabled if enabled is not None else _env_flag("CAREER_INTEL_SEMANTIC_MATCHING_ENABLED", True)
        self._model = None
        self._load_error: Optional[str] = None

    @property
    def load_error(self) -> Optional[str]:
        return self._load_error

    def _get_model(self):
        if not self.is_enabled:
            return None
        if self._model is not None:
            return self._model
        if self._load_error is not None:
            return None

        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        except Exception as exc:  # pragma: no cover - depends on optional runtime dependency/network
            self._load_error = str(exc)
            logger.warning("Semantic matching unavailable, falling back to heuristic scorer: %s", exc)
            return None

        return self._model

    @property
    def is_available(self) -> bool:
        return self._get_model() is not None

    @lru_cache(maxsize=512)
    def _encode(self, text: str) -> Optional[tuple[float, ...]]:
        model = self._get_model()
        if model is None:
            return None

        vector = model.encode(text, normalize_embeddings=True)
        return tuple(float(value) for value in vector)

    def similarity(self, left: str, right: str) -> Optional[float]:
        left_text = left.strip()
        right_text = right.strip()
        if not left_text or not right_text:
            return None

        left_embedding = self._encode(left_text)
        right_embedding = self._encode(right_text)
        if left_embedding is None or right_embedding is None:
            return None

        similarity = sum(a * b for a, b in zip(left_embedding, right_embedding))
        return round(similarity, 6)
