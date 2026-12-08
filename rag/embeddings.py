from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING, Iterable

from config import EMBEDDING_MODEL

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL)


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]


def embed_texts(texts: Iterable[str]) -> list[list[float]]:
    text_list = list(texts)
    if not text_list:
        return []

    embeddings = _get_model().encode(
        text_list,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return embeddings.tolist()
