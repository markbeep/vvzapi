import hashlib
import logging
import time

from sqlmodel import Session, col, delete, select

from api.catalog.models import CourseEmbedding, LearningUnit
from api.search.embedding import (
    EMBEDDING_MODEL_ID,
    EmbeddingError,
    document_text,
    embed_documents,
)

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
    existing = {
        number: (model, text_hash)
        for number, model, text_hash in session.exec(
            select(
                CourseEmbedding.number, CourseEmbedding.model, CourseEmbedding.text_hash
            )
        )
    }
    orphans = [number for number in existing if number not in latest]
    if orphans:
        session.exec(
            delete(CourseEmbedding).where(col(CourseEmbedding.number).in_(orphans))
        )
    session.commit()

    # Hash every text first so the number of courses to embed is known for progress logs.
    ids = list(latest.values())
    stale: list[tuple[str, str, str, str]] = []  # number, title, text, hash
    for i in range(0, len(ids), 500):
        for unit in session.exec(
            select(LearningUnit).where(col(LearningUnit.id).in_(ids[i : i + 500]))
        ):
            assert unit.number is not None
            text = document_text(unit)
            h = hashlib.sha1(text.encode()).hexdigest()
            if existing.get(unit.number) != (EMBEDDING_MODEL_ID, h):
                title = unit.title_english or unit.title or ""
                stale.append((unit.number, title, text, h))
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
                    number=number, model=EMBEDDING_MODEL_ID, text_hash=h, vector=vec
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
