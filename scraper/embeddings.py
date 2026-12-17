import hashlib
import logging
import time
from datetime import date

from sqlmodel import Session, col, delete, select, update

from api.catalog.models import CourseEmbedding, LearningUnit, SimilarCourse
from api.catalog.semkez import current_semkez, previous_semkez
from api.search.embedding import (
    EMBEDDING_MODEL_ID,
    EmbeddingError,
    document_text,
    embed_documents,
    has_description,
)
from api.search.similar import similar_courses

SIMILAR_PER_COURSE = 8

logger = logging.getLogger(__name__)


def update_course_embeddings(session: Session, batch_size: int = 32) -> int:
    """Embed each number's latest unit if new or changed; returns rows (re)embedded."""
    latest: dict[str, int] = {}  # number -> unit id of the max semkez
    best: dict[str, str] = {}
    for id, number, semkez in session.exec(
        select(LearningUnit.id, LearningUnit.number, LearningUnit.semkez)
    ):
        if number is not None and semkez >= best.get(number, ""):
            best[number] = semkez
            latest[number] = id

    # Only the hash and model are compared; loading all vectors would cost ~40 MB.
    existing: dict[str, tuple[str, str]] = {}
    existing_title_only: dict[str, bool] = {}
    for number, model, text_hash, stored_title_only in session.exec(
        select(
            CourseEmbedding.number,
            CourseEmbedding.model,
            CourseEmbedding.text_hash,
            CourseEmbedding.title_only,
        )
    ):
        existing[number] = (model, text_hash)
        existing_title_only[number] = stored_title_only
    orphans = [number for number in existing if number not in latest]
    if orphans:
        session.exec(
            delete(CourseEmbedding).where(col(CourseEmbedding.number).in_(orphans))
        )
    session.commit()

    # Hash every text first so the number of courses to embed is known for progress logs.
    ids = list(latest.values())
    stale: list[tuple[str, str, str, str]] = []  # number, title, text, hash
    title_only: dict[str, bool] = {}
    for i in range(0, len(ids), 500):
        for unit in session.exec(
            select(LearningUnit).where(col(LearningUnit.id).in_(ids[i : i + 500]))
        ):
            assert unit.number is not None
            title_only[unit.number] = not has_description(unit)
            text = document_text(unit)
            h = hashlib.sha1(text.encode()).hexdigest()
            if existing.get(unit.number) != (EMBEDDING_MODEL_ID, h):
                title = unit.title_english or unit.title or ""
                stale.append((unit.number, title, text, h))
    # Flags change without the text hash changing (e.g. a migrated DB), so sync them all,
    # except stale rows: their flag must describe the stored vector until it's re-embedded.
    stale_numbers = {number for number, _, _, _ in stale}
    for flag in (True, False):
        changed = [
            number
            for number, old in existing_title_only.items()
            if old != flag
            and title_only.get(number) == flag
            and number not in stale_numbers
        ]
        for i in range(0, len(changed), 500):
            session.exec(
                update(CourseEmbedding)
                .where(col(CourseEmbedding.number).in_(changed[i : i + 500]))
                .values(title_only=flag)
            )
    session.commit()
    logger.info(
        "%d course numbers, %d stored embeddings, %d orphans deleted, %d to embed",
        len(latest),
        len(existing),
        len(orphans),
        len(stale),
    )

    started = last_progress = time.monotonic()
    done = 0
    for i in range(0, len(stale), batch_size):
        batch = stale[i : i + batch_size]
        try:
            vectors = embed_documents([text for _, _, text, _ in batch])
        except EmbeddingError:
            logger.exception("Embedding failed, stopping after %d rows", done)
            return done
        for (number, title, text, h), vec in zip(batch, vectors, strict=True):
            session.merge(
                CourseEmbedding(
                    number=number,
                    model=EMBEDDING_MODEL_ID,
                    text_hash=h,
                    vector=vec,
                    title_only=title_only[number],
                )
            )
            logger.debug("Embedded %s %s (%d chars)", number, title, len(text))
        session.commit()
        done += len(batch)
        now = time.monotonic()
        if now - last_progress >= 10 or done == len(stale):
            last_progress = now
            rate = done / max(now - started, 1e-9)
            logger.info(
                "Embedded %d/%d (%.1f%%), %.1f courses/s, ETA %.0fs",
                done,
                len(stale),
                100 * done / len(stale),
                rate,
                (len(stale) - done) / rate,
            )
    if done:
        logger.info(
            "Embedding finished: %d embedded in %.1fs, %d unchanged",
            done,
            time.monotonic() - started,
            len(latest) - done,
        )
    return done


def update_similar_courses(session: Session) -> int:
    """Rebuild the unit-page similar courses of recent courses; returns rows written."""
    started = time.monotonic()
    since = previous_semkez(current_semkez(date.today()))
    recent_numbers = select(LearningUnit.number).where(LearningUnit.semkez >= since)
    sources_query = select(CourseEmbedding.number, CourseEmbedding.vector).where(
        CourseEmbedding.model == EMBEDDING_MODEL_ID,
        col(CourseEmbedding.title_only).is_(False),
        col(CourseEmbedding.number).in_(recent_numbers),
    )
    sources = session.exec(sources_query).all()

    rows: list[SimilarCourse] = []
    for number, vector in sources:
        neighbours_query = similar_courses(vector, exclude={number}, since=since)
        neighbours = session.exec(neighbours_query.limit(SIMILAR_PER_COURSE))
        for rank, (similar, distance) in enumerate(neighbours, start=1):
            rows.append(
                SimilarCourse(
                    number=number, similar_number=similar, rank=rank, distance=distance
                )
            )
    # Computed before touching the table, so a failure above keeps the old rows.
    session.exec(delete(SimilarCourse))
    session.add_all(rows)
    session.commit()
    logger.info(
        "Similar courses: %d rows for %d courses since %s in %.1fs",
        len(rows),
        len(sources),
        since,
        time.monotonic() - started,
    )
    return len(rows)
