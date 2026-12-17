import asyncio
import logging
import struct
from collections import OrderedDict
from collections.abc import Sequence
from typing import Final, cast

import httpx
from sqlite_vec import serialize_float32

from api.analytics.prometheus import SEMANTIC_FALLBACKS
from api.catalog.models import LearningUnit
from api.core.env import Settings

logger = logging.getLogger(__name__)

EMBEDDING_MODEL_ID: Final = "embeddinggemma-300m@768"
EMBEDDING_DIM: Final = 768
MAX_TEXT_CHARS: Final = 2000
QUERY_PROMPT: Final = "task: search result | query: "
CACHE_SIZE: Final = 1024

_cache: OrderedDict[str, bytes] = OrderedDict()
_client: httpx.AsyncClient | None = None
_warned_disabled = False


def get_query_client() -> httpx.AsyncClient:
    """One shared client, so queries reuse the connection to the embedding server."""
    global _client
    if _client is None:
        _client = httpx.AsyncClient()
    return _client


class EmbeddingError(Exception):
    pass


def has_description(unit: LearningUnit) -> bool:
    """Whether the unit has any of the description fields `document_text` embeds."""
    return any(
        (
            unit.abstract,
            unit.abstract_english,
            unit.objective,
            unit.objective_english,
            unit.content,
            unit.content_english,
        )
    )


def document_text(unit: LearningUnit) -> str:
    parts = [
        unit.abstract_english or unit.abstract,
        unit.objective_english or unit.objective,
        unit.content_english or unit.content,
    ]
    text = "\n\n".join(p for p in parts if p)[:MAX_TEXT_CHARS]
    return f"title: {unit.title_english or unit.title} | text: {text}"


def _parse(response: httpx.Response, n: int) -> list[bytes]:
    data = cast(dict[str, list[list[float]]], response.json())
    embeddings = data["embeddings"]
    if len(embeddings) != n or any(len(v) != EMBEDDING_DIM for v in embeddings):
        raise ValueError("unexpected embeddings payload")
    return [serialize_float32(v) for v in embeddings]


def embed_documents(texts: list[str]) -> list[bytes]:
    settings = Settings()
    if not settings.embedding_url:
        raise EmbeddingError("embedding_url is not set")
    try:
        with httpx.Client() as c:
            r = c.post(
                f"{settings.embedding_url.rstrip('/')}/api/embed",
                json={"model": settings.embedding_model, "input": texts},
                timeout=httpx.Timeout(120.0),
            )
        r.raise_for_status()
        return _parse(r, len(texts))
    except (
        httpx.HTTPError,
        httpx.InvalidURL,
        ValueError,
        TypeError,
        KeyError,
        struct.error,
    ) as e:
        raise EmbeddingError(str(e)) from e


async def embed_queries(phrases: Sequence[str]) -> dict[str, bytes]:
    settings = Settings()
    if not settings.embedding_url:
        SEMANTIC_FALLBACKS.labels("disabled").inc()
        global _warned_disabled
        if not _warned_disabled:
            _warned_disabled = True
            logger.warning(
                "EMBEDDING_URL is not set, semantic: falls back to title search"
            )
        return {}
    keys = list(dict.fromkeys(p.strip() for p in phrases))
    misses = [k for k in keys if k not in _cache]
    if misses:
        try:
            # One total deadline; httpx timeouts apply per connect/write/read phase.
            async with asyncio.timeout(settings.embedding_timeout_ms / 1000):
                r = await get_query_client().post(
                    f"{settings.embedding_url.rstrip('/')}/api/embed",
                    json={
                        "model": settings.embedding_model,
                        "input": [QUERY_PROMPT + k[:MAX_TEXT_CHARS] for k in misses],
                    },
                )
            r.raise_for_status()
            vecs = _parse(r, len(misses))
        except TimeoutError, httpx.TimeoutException:
            logger.warning("query embedding timed out, using title fallback")
            SEMANTIC_FALLBACKS.labels("timeout").inc()
        except (
            httpx.HTTPError,
            httpx.InvalidURL,
            ValueError,
            TypeError,
            KeyError,
            struct.error,
            RuntimeError,
        ) as e:
            if isinstance(e, RuntimeError):
                global _client
                _client = None  # bound to a dead event loop; recreate next call
            logger.warning("query embedding failed, using title fallback: %r", e)
            SEMANTIC_FALLBACKS.labels("error").inc()
        else:
            for k, v in zip(misses, vecs):
                _cache[k] = v
                if len(_cache) > CACHE_SIZE:
                    _cache.popitem(last=False)
    out: dict[str, bytes] = {}
    for k in keys:
        if k in _cache:
            _cache.move_to_end(k)
            out[k] = _cache[k]
    return out
