from unittest.mock import MagicMock

import pytest
from scrapy import Request
from scrapy.utils.project import get_project_settings

from api.catalog.models import HTTPCache
from scraper.util.caching import db_httpcache
from scraper.util.caching.db_httpcache import DBHTTPCache


@pytest.fixture
def spider() -> MagicMock:
    return MagicMock()


@pytest.fixture
def cache(spider: MagicMock) -> DBHTTPCache:
    cache = DBHTTPCache(None)
    cache.open_spider(spider)
    return cache


@pytest.mark.parametrize(
    "url",
    [
        "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/",
        "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/sucheLehrangebotPre.view",
        "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/sucheLehrangebotPre.view;applSessionid=x?lang=de",
    ],
)
def test_semester_dropdown_bypasses_cache(
    cache: DBHTTPCache, spider: MagicMock, url: str
):
    assert cache.retrieve_response(spider, Request(url)) is None
    # must hit the no-cache bypass, not just miss the cache
    assert "no-cache" in spider.logger.info.call_args.args[0]


def test_5xx_responses_are_not_stored():
    codes = get_project_settings().getlist("HTTPCACHE_IGNORE_HTTP_CODES")
    assert {500, 502, 503, 504} <= {int(c) for c in codes}


def test_cached_5xx_is_not_replayed(
    cache: DBHTTPCache, spider: MagicMock, monkeypatch: pytest.MonkeyPatch
):
    session = MagicMock()
    session.__enter__.return_value.get.return_value = HTTPCache(
        url="https://www.vvz.ethz.ch/x", status_code=502, headers={}, body=b""
    )
    monkeypatch.setattr(db_httpcache, "Session", MagicMock(return_value=session))
    # no real DB: CI has no data/ directory
    monkeypatch.setattr(db_httpcache, "meta_engine", MagicMock())

    url = (
        "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/lerneinheit.view?lerneinheitId=1"
    )
    assert cache.retrieve_response(spider, Request(url)) is None
