import pytest

from api.catalog.section_filters import SectionFilterData, SectionOption
from api.search.query import AND, OR, build_search_operators
from api.web import search_context
from api.web.search_context import (
    NewSearchState,
    SortKey,
    build_new_search_state,
    compose_query,
    resolve_sort,
    snap_limit,
)


@pytest.mark.parametrize(
    ("sort", "order_by", "expected"),
    [
        pytest.param(None, None, "relevance", id="nothing"),
        pytest.param(None, "year", "latest", id="year"),
        pytest.param(None, "title", "title", id="title"),
        pytest.param(None, "title_english", "title", id="title-english"),
        pytest.param(None, "number", "number", id="number"),
        pytest.param(None, "credits", "credits", id="credits"),
        pytest.param(None, "coursereview", "coursereview", id="coursereview"),
        pytest.param(None, "lecturer", "relevance", id="no-equivalent"),
        pytest.param(None, "bogus", "relevance", id="unknown"),
        pytest.param("credits", "year", "credits", id="sort-wins"),
    ],
)
def test_resolve_sort(sort: SortKey | None, order_by: str | None, expected: SortKey):
    assert resolve_sort(sort, order_by) == expected


@pytest.mark.parametrize(
    ("limit", "expected"),
    [(1, 20), (10, 20), (20, 20), (21, 40), (50, 60), (80, 80), (99, 100), (100, 100)],
)
def test_snap_limit(limit: int, expected: int):
    assert snap_limit(limit) == expected


_PROGRAMME = SectionOption(
    id=1, label="Informatik MSc", path=("Informatik MSc",), parent_id=None, level=0
)


def _state(
    *,
    q: str = "",
    programme: SectionOption | None = None,
    newest: bool = False,
    semesters: tuple[str, ...] = (),
    levels: tuple[str, ...] = (),
    min_credits: int | None = None,
    min_rating: float | None = None,
) -> NewSearchState:
    return NewSearchState(
        q=q,
        program=programme.id if programme else None,
        section=None,
        newest=newest,
        semesters=semesters,
        levels=levels,
        depts=(),
        min_credits=min_credits,
        min_rating=min_rating,
        sort="relevance",
        order="asc",
        limit=20,
        page=1,
        section_data=SectionFilterData("2026W", (), (), programme, None),
        order_by="relevance",
    )


@pytest.mark.parametrize(
    ("state", "expected"),
    [
        pytest.param(_state(), "", id="empty"),
        pytest.param(_state(q="analysis"), "analysis", id="text-only"),
        pytest.param(_state(newest=True), "semkez:2026W", id="newest"),
        pytest.param(_state(semesters=("W",)), "semester:W", id="one-semester"),
        pytest.param(
            _state(levels=("BSC", "MSC")), "(level:BSC OR level:MSC)", id="two-levels"
        ),
        pytest.param(
            _state(q="ml", min_credits=4, min_rating=4.5),
            "ml credits>=4 coursereview>=4.5",
            id="minimums",
        ),
        pytest.param(
            _state(programme=_PROGRAMME), 'o:"Informatik MSc"', id="programme"
        ),
    ],
)
def test_compose_query(state: NewSearchState, expected: str):
    assert compose_query(state) == expected


@pytest.mark.parametrize(
    "q",
    [
        "algebra OR analysis",
        "a or (b c)",
        "a AND b OR c",
        "(a OR b)",
        "level:BSC OR level:MSC",
        "-foo OR bar",
        'a OR "b (c"',
        "252-0027-00L OR 263-2800-00L",
    ],
)
def test_compose_query_filters_apply_to_whole_or(q: str):
    [group] = build_search_operators(
        compose_query(_state(q=q, levels=("MSC",), programme=_PROGRAMME))
    ).ops
    [alone] = build_search_operators(q).ops
    assert isinstance(group, AND)
    assert isinstance(alone, OR)
    assert str(group) == f"({alone}) and offered=\"Informatik MSc\" and level='MSC'"


@pytest.mark.parametrize(
    "q",
    [
        "linear algebra",
        "organic chemistry",
        "(a OR b) c",
        "OR",
        "OR a",
        '"a OR b"',
        "c++ (intro)",
        "a OR",
        "foo)",
        "(foo",
        "foo OR bar) baz",
        "()",
    ],
)
def test_compose_query_without_top_level_or_is_unchanged(q: str):
    assert compose_query(_state(q=q, levels=("MSC",))) == f"{q} level:MSC"


@pytest.mark.parametrize(
    ("sort", "order", "expected_sort", "expected_order"),
    [
        pytest.param(None, "", "relevance", "asc", id="empty-order"),
        pytest.param("credits", "ascending", "credits", "desc", id="unknown-order"),
        pytest.param("bogus", None, "relevance", "asc", id="unknown-sort"),
    ],
)
@pytest.mark.anyio
async def test_build_state_falls_back_on_unknown_sort_and_order(
    monkeypatch: pytest.MonkeyPatch,
    sort: str | None,
    order: str | None,
    expected_sort: SortKey,
    expected_order: str,
):
    async def no_sections(*_: object) -> SectionFilterData:
        return SectionFilterData(None, (), (), None, None)

    monkeypatch.setattr(search_context, "get_section_filter_data", no_sections)
    state = await build_new_search_state(
        q="analysis",
        program=0,
        section=0,
        newest=False,
        semesters=(),
        levels=(),
        depts=(),
        min_credits=0,
        min_rating=0,
        sort=sort,
        order=order,
        limit=20,
        page=1,
    )
    assert (state.sort, state.order) == (expected_sort, expected_order)


@pytest.fixture
def anyio_backend():
    return "asyncio"
