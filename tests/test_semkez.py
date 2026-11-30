from datetime import date

import pytest

from api.catalog.semkez import current_semkez, is_stale


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 2, 28), "2025W"),
        (date(2026, 3, 1), "2026S"),
        (date(2026, 8, 31), "2026S"),
        (date(2026, 9, 1), "2026W"),
        (date(2026, 12, 31), "2026W"),
        (date(2027, 1, 1), "2026W"),
    ],
)
def test_current_semkez(today: date, expected: str):
    assert current_semkez(today) == expected


@pytest.mark.parametrize(
    ("unit_semkez", "semkezs", "expected"),
    [
        pytest.param("2026W", ["2026W"], False, id="only-version"),
        pytest.param("2027S", ["2026W", "2027S"], False, id="next-semester"),
        pytest.param("2026W", ["2026W", "2027S"], False, id="current-next-exists"),
        pytest.param("2026S", ["2026S", "2026W"], True, id="newer-active"),
        pytest.param("2025S", ["2025S", "2026S"], True, id="newer-already-over"),
        pytest.param("2025W", ["2025W", "2027S"], False, id="newer-not-started"),
    ],
)
def test_is_stale(unit_semkez: str, semkezs: list[str], expected: bool):
    # current semester on this date is 2026W
    assert is_stale(unit_semkez, semkezs, date(2026, 11, 30)) is expected
