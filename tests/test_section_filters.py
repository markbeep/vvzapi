from collections.abc import Sequence

import pytest

from api.catalog import section_filters
from api.catalog.models import Section

_ROWS = [
    Section(id=1, parent_id=None, semkez="2027S", name_english="Physics Bachelor"),
    Section(id=2, parent_id=1, semkez="2027S", name_english="First Year"),
    Section(id=3, parent_id=2, semkez="2027S", name_english="Labs"),
    Section(id=4, parent_id=None, semkez="2027S", name_english="Maths Master"),
    Section(id=5, parent_id=4, semkez="2027S", name_english="Electives"),
]


@pytest.fixture
def loads(monkeypatch: pytest.MonkeyPatch) -> tuple[list[int], list[float]]:
    calls: list[int] = []
    now = [1000.0]

    async def fake_load() -> tuple[str | None, Sequence[Section]]:
        calls.append(1)
        return "2027S", _ROWS

    monkeypatch.setattr(section_filters, "_cache", None)
    monkeypatch.setattr(section_filters, "_load_sections", fake_load)
    monkeypatch.setattr(section_filters, "monotonic", lambda: now[0])
    return calls, now


@pytest.mark.anyio
async def test_cached_within_ttl_and_reloaded_after(
    loads: tuple[list[int], list[float]],
):
    calls, now = loads
    plain = await section_filters.get_section_filter_data()
    assert [p.label for p in plain.programmes] == ["Maths Master", "Physics Bachelor"]
    assert plain.sections == ()

    programme = await section_filters.get_section_filter_data(1)
    assert programme.selected_programme and programme.selected_programme.id == 1
    assert [s.label for s in programme.sections] == ["First Year", "First Year › Labs"]

    section = await section_filters.get_section_filter_data(4, 3)
    assert section.selected_programme and section.selected_programme.id == 1
    assert section.active_label == "Physics Bachelor › First Year › Labs"
    assert len(calls) == 1

    now[0] += 301
    await section_filters.get_section_filter_data()
    assert len(calls) == 2


@pytest.fixture
def anyio_backend():
    return "asyncio"
