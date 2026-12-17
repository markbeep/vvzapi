import math
from array import array
from collections.abc import Collection, Iterable, Sequence
from typing import NamedTuple

from sqlalchemy import Float
from sqlalchemy.orm import aliased
from sqlite_vec import serialize_float32
from sqlmodel import col, func, select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel.sql.expression import Select

from api.catalog.models import CourseEmbedding, LearningUnit
from api.core.env import Settings
from api.search.embedding import EMBEDDING_DIM, EMBEDDING_MODEL_ID


class CourseVector(NamedTuple):
    number: str
    vector: bytes


def vector_distance(ce: type[CourseEmbedding], vector: bytes):
    return func.vec_distance_cosine(col(ce.vector), vector, type_=Float[float]())


def similar_courses(
    vector: bytes, *, exclude: Collection[str] = (), since: str | None = None
) -> Select[str, float]:
    """Course numbers closer than the similar cutoff to `vector`, closest first.

    Shared by the `similar:` filter, the similar-units endpoint and the scraper's
    unit-page table. Title-only courses are skipped: their vectors only encode a title.
    """
    ce = aliased(CourseEmbedding)
    distance = vector_distance(ce, vector)
    query = select(col(ce.number), distance.label("distance")).where(
        col(ce.model) == EMBEDDING_MODEL_ID,
        col(ce.title_only).is_(False),
        distance < Settings().similar_distance_cutoff,
        col(ce.number).not_in(exclude),
    )
    if since is not None:
        unit = aliased(LearningUnit)
        query = query.where(
            col(ce.number).in_(
                select(col(unit.number)).where(col(unit.semkez) >= since)
            )
        )
    return query.order_by(distance, col(ce.number))


async def resolve_similar(
    session: AsyncSession, refs: Iterable[str]
) -> dict[str, CourseVector]:
    """Map each ref (a unit id or a course number) to its course's stored vector.

    Raises ValueError for unknown refs, courses without a vector and title-only courses.
    """
    resolved: dict[str, CourseVector] = {}
    for ref in dict.fromkeys(r.strip() for r in refs):
        number: str | None = ref.upper()
        if ref.isdigit():
            unit_query = select(LearningUnit.number).where(LearningUnit.id == int(ref))
            number = (await session.exec(unit_query)).first()

        embedding_query = select(
            CourseEmbedding.vector, CourseEmbedding.title_only
        ).where(
            CourseEmbedding.number == number,
            CourseEmbedding.model == EMBEDDING_MODEL_ID,
        )
        row = (await session.exec(embedding_query)).first()
        if number is None or row is None:
            raise ValueError(f"similar: {ref} is not a known course with an embedding")
        vector, title_only = row
        if title_only:
            raise ValueError(f"similar: {ref} has no description to compare by")
        resolved[ref] = CourseVector(number, vector)
    return resolved


def mean_vector(vectors: Sequence[bytes]) -> bytes:
    """Normalized mean of the normalized vectors: one query for "courses like these"."""
    total = [0.0] * EMBEDDING_DIM
    for vector in vectors:
        values = array("f", vector)  # same native float32 layout as serialize_float32
        norm = math.hypot(*values) or 1.0
        total = [t + v / norm for t, v in zip(total, values, strict=True)]
    norm = math.hypot(*total) or 1.0
    return serialize_float32([t / norm for t in total])
