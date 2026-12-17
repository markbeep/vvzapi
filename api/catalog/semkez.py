from collections.abc import Iterable
from datetime import date


def semkez_to_comparable(semkez: str) -> int:
    """Convert semkez to an integer for correct chronological comparison.

    W (winter/autumn) comes after S (spring) in the same year.
    Returns e.g. 2025S→20250, 2025W→20251, 2026S→20260, 2026W→20261.
    """
    year = int(semkez[:4])
    sem = 1 if semkez[4] == "W" else 0
    return year * 10 + sem


def current_semkez(today: date) -> str:
    """Semester running on `today`: Mar-Aug is S, Sep-Feb is W (Jan/Feb belong to last year's W)."""
    if today.month >= 9:
        return f"{today.year}W"
    if today.month >= 3:
        return f"{today.year}S"
    return f"{today.year - 1}W"


def is_stale(unit_semkez: str, semkezs: Iterable[str], today: date) -> bool:
    """True if a newer version of the unit exists whose semester has already started."""
    own = semkez_to_comparable(unit_semkez)
    current = semkez_to_comparable(current_semkez(today))
    return any(own < semkez_to_comparable(s) <= current for s in semkezs)


def previous_semkez(semkez: str) -> str:
    """Semester before `semkez`: 2026W -> 2026S, 2026S -> 2025W."""
    year, season = int(semkez[:4]), semkez[4]
    return f"{year}S" if season == "W" else f"{year - 1}W"
