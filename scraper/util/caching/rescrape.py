"""
Cache layout

All pages are cached in an sqlite DB with DBHTTPCache.

If enable_rescrape is enabled:
- At most rescrape_amount unit
pages of the last two semesters are rescraped.
- seit=0 pages are rescraped if older than an hour
"""

from time import time

from sqlmodel import col, func, not_, or_, select

from api.catalog.models import HTTPCache
from api.core.db import get_meta_session
from scraper.env import Settings

settings = Settings()
enable_rescrape = Settings().enable_rescrape
rescrape_amount = Settings().rescrape_amount


def get_last_semesters(n: int) -> list[str]:
    with next(get_meta_session()) as session:
        semkez_expr = func.substr(
            HTTPCache.url, func.instr(HTTPCache.url, "semkez=") + 7, 5
        )
        semkezs = session.exec(
            select(semkez_expr)
            .distinct()
            .where(col(HTTPCache.url).contains("semkez="))
            .order_by(semkez_expr.desc())
            .limit(n)
        ).all()
    return list(semkezs)


RESCRAPE_SEMKEZS = get_last_semesters(4) if enable_rescrape else None

# gets the outdated urls and any seite=0 urls
clauses = []
oldest_urls = set[str]()
flagged = set[str]()
if RESCRAPE_SEMKEZS:  # empty when the cache holds no semesters yet
    clauses = or_(
        *[
            col(HTTPCache.url).contains(f"semkez={semkez}")
            for semkez in RESCRAPE_SEMKEZS
        ]
    )
    with next(get_meta_session()) as session:
        # we don't explicitly track german unit pages but they
        # might be leftover from accidental scrapes
        oldest_urls = set(
            session.exec(
                select(HTTPCache.url)
                .where(clauses, not_(col(HTTPCache.url).contains("lang=de")))
                .order_by(col(HTTPCache.scraped_at))
                .limit(rescrape_amount)
            ).all()
        )

        # seite=0 pages
        seite0_urls = session.exec(
            select(HTTPCache.url)
            .where(
                clauses,
                col(HTTPCache.url).contains("seite=0"),
                col(HTTPCache.scraped_at) < int(time()) - 3600,  # older than an hour
            )
            .order_by(col(HTTPCache.scraped_at))
            .limit(50)
        ).all()
        oldest_urls.update(seite0_urls)


def should_rescrape(url: str):
    return enable_rescrape and url in oldest_urls
