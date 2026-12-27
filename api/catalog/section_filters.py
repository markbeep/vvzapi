from collections.abc import Sequence
from dataclasses import dataclass
from time import monotonic

from sqlmodel import col, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from api.catalog.models import Section
from api.core.db import aengine


@dataclass(frozen=True)
class SectionOption:
    id: int
    label: str
    path: tuple[str, ...]
    parent_id: int | None
    level: int


@dataclass(frozen=True)
class SectionFilterData:
    latest_semester: str | None
    programmes: tuple[SectionOption, ...]
    sections: tuple[SectionOption, ...]
    selected_programme: SectionOption | None
    selected_section: SectionOption | None

    @property
    def path_names(self) -> tuple[str, ...]:
        if self.selected_section:
            return self.selected_section.path
        if self.selected_programme:
            return self.selected_programme.path
        return ()

    @property
    def active_label(self) -> str | None:
        if self.selected_section:
            return " › ".join(self.selected_section.path)
        if self.selected_programme:
            return self.selected_programme.label
        return None


@dataclass(frozen=True)
class _Info:
    id: int
    parent_id: int | None
    level: int
    name: str


@dataclass(frozen=True)
class _PathInfo:
    names: tuple[str, ...]
    root_id: int


@dataclass(frozen=True)
class _Tree:
    latest: str
    info: dict[int, _Info]
    paths: dict[int, _PathInfo]


# The scraper writes sections from another process, so a cached tree is at most this old.
_TTL = 300.0  # seconds
_cache: tuple[float, _Tree | None] | None = None


async def _load_sections() -> tuple[str | None, Sequence[Section]]:
    async with AsyncSession(aengine) as session:
        latest = await session.scalar(select(func.max(Section.semkez)))
        if not latest:
            return None, ()
        rows = (
            await session.exec(select(Section).where(col(Section.semkez) == latest))
        ).all()
    return latest, rows


def _build_tree(latest: str, section_rows: Sequence[Section]) -> _Tree:
    info = {
        row.id: _Info(
            id=row.id,
            parent_id=row.parent_id,
            level=row.level or 0,
            name=row.name_english or row.name or "Unnamed section",
        )
        for row in section_rows
    }

    paths: dict[int, _PathInfo] = {}
    for section in info:
        names: list[str] = []
        current: int | None = section
        seen: set[int] = set()
        root_id = section
        while current is not None and current in info and current not in seen:
            seen.add(current)
            node = info[current]
            names.append(node.name)
            root_id = current
            current = node.parent_id
        paths[section] = _PathInfo(tuple(reversed(names)), root_id)
    return _Tree(latest, info, paths)


async def _get_tree() -> _Tree | None:
    global _cache
    if _cache is None or monotonic() - _cache[0] > _TTL:
        latest, rows = await _load_sections()
        _cache = (monotonic(), _build_tree(latest, rows) if latest else None)
    return _cache[1]


async def get_section_filter_data(
    programme_id: int | None = None,
    section_id: int | None = None,
) -> SectionFilterData:
    tree = await _get_tree()
    if tree is None:
        return SectionFilterData(None, (), (), None, None)
    latest, info, paths = tree.latest, tree.info, tree.paths
    path_of = paths.get

    roots: list[SectionOption] = []
    for node in info.values():
        if node.parent_id is None:
            roots.append(
                SectionOption(
                    id=node.id,
                    label=node.name,
                    path=(node.name,),
                    parent_id=None,
                    level=node.level,
                )
            )
    roots.sort(key=lambda option: option.label)

    selected_programme: SectionOption | None = None
    if programme_id is not None:
        selected_programme = next(
            (option for option in roots if option.id == programme_id), None
        )

    selected_section: SectionOption | None = None
    if section_id is not None and section_id in info:
        selected_path = path_of(section_id)
        if selected_path and selected_path.root_id != section_id:
            selected_section = SectionOption(
                id=section_id,
                label=" › ".join(selected_path.names[1:]),
                path=selected_path.names,
                parent_id=info[section_id].parent_id,
                level=info[section_id].level,
            )

    if selected_section:
        root_id = path_of(selected_section.id)
        if root_id:
            selected_programme = next(
                (option for option in roots if option.id == root_id.root_id),
                None,
            )

    section_options: list[SectionOption] = []
    if selected_programme:
        for node in info.values():
            if node.id == selected_programme.id:
                continue
            path = path_of(node.id)
            if not path or path.root_id != selected_programme.id:
                continue
            section_options.append(
                SectionOption(
                    id=node.id,
                    label=" › ".join(path.names[1:]),
                    path=path.names,
                    parent_id=node.parent_id,
                    level=node.level,
                )
            )
        section_options.sort(key=lambda option: option.label)

    if (
        selected_programme
        and selected_section
        and selected_section.id not in {option.id for option in section_options}
    ):
        selected_section = None

    return SectionFilterData(
        latest_semester=latest,
        programmes=tuple(roots),
        sections=tuple(section_options),
        selected_programme=selected_programme,
        selected_section=selected_section,
    )
