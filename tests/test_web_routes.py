import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from starlette.requests import Request

from api.catalog.models import LearningUnit
from api.catalog.section_filters import SectionFilterData
from api.core.db import aget_meta_session, aget_session
from api.main import app
from api.search.schemas import GroupedLearningUnits, SearchResponse
from api.web import routes, search_context
from api.web.routes import new_search_redirect, root


@pytest.mark.parametrize(
    ("query", "location"),
    [
        pytest.param("q=ml&level=MSC", "/?q=ml&level=MSC", id="keeps-params"),
        pytest.param("", "/?q=", id="bare-opens-filter-page"),
    ],
)
@pytest.mark.anyio
async def test_new_redirects_to_root(query: str, location: str):
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/new",
        "query_string": query.encode(),
        "headers": [],
    }
    response = await new_search_redirect(Request(scope))
    assert response.status_code == 301
    assert response.headers["location"] == location


def _request(query: str, headers: list[tuple[bytes, bytes]] | None = None) -> Request:
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "query_string": query.encode(),
        "headers": headers or [],
    }
    return Request(scope)


@pytest.fixture
def fake_search(monkeypatch: pytest.MonkeyPatch) -> dict[str, int]:
    """Stub the catalogue; set fake["total"] for the hit count, -1 for a parse error."""
    fake = {"total": 45}

    async def no_sections(*_: object) -> SectionFilterData:
        return SectionFilterData(None, (), (), None, None)

    async def run_search(query: str, **_: object) -> SearchResponse:
        if fake["total"] < 0:
            raise HTTPException(status_code=400, detail="bad query")
        unit = LearningUnit(id=7, number="252-0027-00L", semkez="2026W")
        results = (
            {unit.number: GroupedLearningUnits(number=unit.number, units=[unit])}
            if fake["total"] == 1
            else {}
        )
        return SearchResponse(
            total=fake["total"], results=results, parsed_query=query, exec_time_ms=0
        )

    monkeypatch.setattr(search_context, "get_section_filter_data", no_sections)
    monkeypatch.setattr(routes, "run_search", run_search)
    return fake


async def _root(query: str):
    params = dict(pair.split("=") for pair in query.split("&"))
    return await root(
        _request(query),
        q=params.get("q"),
        limit=int(params.get("limit", 20)),
        page=int(params.get("page", 1)),
    )


@pytest.mark.parametrize(
    ("total", "query", "location"),
    [
        pytest.param(45, "q=x&limit=10&page=5", "/?q=x&limit=10&page=3", id="past-end"),
        pytest.param(0, "q=x&page=4", "/?q=x&page=1", id="no-results"),
        pytest.param(1, "q=x&page=2", "/?q=x&page=1", id="single-hit"),
    ],
)
@pytest.mark.anyio
async def test_root_redirects_out_of_range_page(
    fake_search: dict[str, int], total: int, query: str, location: str
):
    fake_search["total"] = total
    response = await _root(query)
    assert response.status_code == 303
    assert response.headers["location"] == location
    assert response.headers["vary"] == "FX-Request"


@pytest.mark.anyio
async def test_root_single_hit_after_clamp_opens_unit(fake_search: dict[str, int]):
    fake_search["total"] = 1
    response = await _root("q=x&page=1")
    assert response.status_code == 303
    assert response.headers["location"] == "/unit/7#q=x"


@pytest.mark.parametrize(
    ("total", "query", "status"),
    [
        pytest.param(45, "q=x&limit=10&page=3", 200, id="last-page"),
        pytest.param(-1, "q=x&page=5", 400, id="parse-error"),
        pytest.param(0, "q=&page=5", 200, id="no-query"),
    ],
)
@pytest.mark.anyio
async def test_root_keeps_page_without_redirect(
    fake_search: dict[str, int], total: int, query: str, status: int
):
    fake_search["total"] = total
    response = await _root(query)
    assert response.status_code == status


@pytest.mark.anyio
async def test_stale_classic_fixi_request_gets_escaped_redirect_fragment():
    hostile = (
        "q=%27%22%3E%3Cscript%3Ealert(1)%3C/script%3E;url=javascript:alert(1)&page=2"
    )
    response = await root(_request(hostile, [(b"fx-request", b"true")]))
    body = bytes(response.body).decode()
    url = "/?q=%27%22%3E%3Cscript%3Ealert%281%29%3C%2Fscript%3E%3Burl%3Djavascript%3Aalert%281%29&amp;page=2"
    assert body == (
        f'<meta http-equiv="refresh" content="0;url={url}">'
        + f'<a href="{url}">This page was updated — continue</a>'
    )
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["clear-site-data"] == '"cache"'
    assert response.headers["vary"] == "FX-Request"


@pytest.mark.anyio
async def test_landing_page_varies_on_fixi_header():
    response = await root(_request(""))
    assert response.headers["vary"] == "FX-Request"


class _EmptySession:
    async def get(self, *_: object) -> None:
        return None


@pytest.fixture
def client():
    app.dependency_overrides[aget_session] = _EmptySession
    app.dependency_overrides[aget_meta_session] = _EmptySession
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.mark.parametrize(
    "path", ["/nope", "/nope/deeper", "/unit/abc", "/unit/999999999"]
)
def test_missing_page_shows_not_found_page(client: TestClient, path: str):
    response = client.get(path)
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/html")
    assert "Page not found" in response.text


def test_flagging_missing_unit_shows_not_found_page(client: TestClient):
    response = client.post("/unit/999999999/flag")
    assert response.status_code == 404
    assert "Page not found" in response.text


@pytest.mark.parametrize(
    "path", ["/api/v1/nope", "/api/v1/units/999999999", "/static/nope.js"]
)
def test_missing_api_and_file_paths_keep_json(client: TestClient, path: str):
    response = client.get(path)
    assert response.status_code == 404
    assert "detail" in response.json()


@pytest.fixture
def anyio_backend():
    return "asyncio"
