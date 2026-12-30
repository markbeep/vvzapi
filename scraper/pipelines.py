import time
import traceback
from collections.abc import Iterator
from pathlib import Path
from typing import cast

from pydantic import BaseModel
from scrapy import Spider
from scrapy.utils.log import SpiderLoggerAdapter
from sqlmodel import Session, col, select

from api.catalog.models import (
    Course,
    CourseLecturerLink,
    Department,
    FinishedScrapingSemester,
    LatestSemkez,
    LearningUnit,
    Lecturer,
    Level,
    Overwriteable,
    Rating,
    Section,
    UnitExaminerLink,
    UnitLecturerLink,
    UnitSectionLink,
    UnitTypeLegends,
)
from api.core import db
from scraper.spiders.units import UnitsSpider
from scraper.types.mappings import (
    UnitDepartmentMapping,
    UnitLevelMapping,
    UnitRelations,
)
from scraper.util.scrapercache import CACHE_PATH

DEP_LINK = CACHE_PATH / "unit_dep_link.jsonl"
LEVEL_LINK = CACHE_PATH / "unit_level_link.jsonl"


def append(file_path: Path, item: BaseModel):
    with open(file_path, "a") as f:
        f.write(item.model_dump_json() + "\n")


def iter_lines(file_path: Path) -> Iterator[str]:
    with open(file_path, "r") as f:
        yield from f


def inc_stat(spider: Spider, key: str):
    """Increment a Scrapy stat.

    `Crawler.stats` is optional in the type stubs but always set while the
    (default-enabled) CoreStats extension is loaded.
    """
    if stats := spider.crawler.stats:
        stats.inc_value(key)


class DatabasePipeline:
    def open_spider(self, spider: Spider):
        self.session: Session = next(db.get_session())
        self.logger: SpiderLoggerAdapter = spider.logger
        CACHE_PATH.mkdir(parents=True, exist_ok=True)
        # Distinct ids so a unit that is inserted from the catalogue page and
        # then overwritten from its detail page is counted as new, not updated.
        self._new_unit_ids: set[int] = set()
        self._updated_unit_ids: set[int] = set()

    def process_item(self, item: object, spider: Spider):
        try:
            # first check if they are mappings. Dept/level mappings update
            # existing unit models
            if isinstance(item, UnitDepartmentMapping):
                unit = self.session.get(LearningUnit, item.unit_id)
                if unit:
                    unit.departments = [Department.get(dep) for dep in unit.departments]
                    if item.department not in unit.departments:
                        unit.departments.append(item.department)
                        self.session.add(unit)
                    self.session.commit()
                else:
                    append(DEP_LINK, item)
                return item
            elif isinstance(item, UnitLevelMapping):
                unit = self.session.get(LearningUnit, item.unit_id)
                if unit:
                    unit.levels = [Level(level) for level in unit.levels]
                    if item.level not in unit.levels:
                        unit.levels.append(item.level)
                        self.session.add(unit)
                else:
                    append(LEVEL_LINK, item)
                return item
            elif isinstance(item, UnitRelations):
                self.remove_stale(item)
                return item

            # Then we process models that get added to the database
            if isinstance(item, (LearningUnit, Section, Lecturer, UnitTypeLegends)):
                old = self.session.get(cast(type[BaseModel], type(item)), item.id)
            elif isinstance(item, Course):
                old = self.session.exec(
                    select(Course).where(
                        Course.number == item.number,
                        Course.semkez == item.semkez,
                        Course.unit_id == item.unit_id,
                    )
                ).first()
            elif isinstance(item, UnitSectionLink):
                old = self.session.get(
                    UnitSectionLink,
                    (item.unit_id, item.section_id),
                )
            elif isinstance(item, (UnitExaminerLink, UnitLecturerLink)):
                old = self.session.get(
                    cast(type[BaseModel], type(item)),
                    (item.unit_id, item.lecturer_id),
                )
            elif isinstance(item, CourseLecturerLink):
                old = self.session.get(
                    CourseLecturerLink,
                    (item.course_number, item.course_semkez, item.lecturer_id),
                )
            elif isinstance(item, Rating):
                old = self.session.get(
                    Rating,
                    item.course_number,
                )
                if old:
                    old.recommended = item.recommended
                    old.engaging = item.engaging
                    old.difficulty = item.difficulty
                    old.effort = item.effort
                    old.resources = item.resources
                    old.scraped_at = int(time.time())
                else:
                    old = item
            elif isinstance(item, LatestSemkez):
                old = self.session.exec(
                    select(LatestSemkez)
                    .where(LatestSemkez.semkez == item.semkez)
                    .limit(1)
                ).first()
                self.logger.debug(
                    "LatestSemkez item processed",
                    extra={"semkez": item.semkez},
                )
            else:
                self.logger.error("Unknown item type", extra={"item": item})
                return item

            # check off the course as having been added
            if (
                isinstance(item, LearningUnit)
                and isinstance(spider, UnitsSpider)
                and item.id in (ids := spider.course_ids[item.semkez])
            ):
                ids.remove(item.id)
                if len(ids) == 0:
                    if not self.session.get(FinishedScrapingSemester, item.semkez):
                        self.session.add(FinishedScrapingSemester(semkez=item.semkez))
                        self.session.commit()
                    self.logger.info(
                        "Finished scraping all courses for semester",
                        extra={"semkez": item.semkez},
                    )

            if not old:
                self.session.add(item)
                self.session.commit()
                inc_stat(spider, "vvzapi/items_new")
                if isinstance(item, LearningUnit):
                    if item.id not in self._new_unit_ids:
                        self._new_unit_ids.add(item.id)
                        self._updated_unit_ids.discard(item.id)
                        inc_stat(spider, "vvzapi/units_new")
                elif isinstance(item, Lecturer):
                    inc_stat(spider, "vvzapi/lecturers_new")
            elif isinstance(old, Overwriteable):
                old.overwrite_with(item)
                old.scraped_at = int(time.time())
                self.session.add(old)
                self.session.commit()
                inc_stat(spider, "vvzapi/items_updated")
                if isinstance(item, LearningUnit):
                    if (
                        item.id not in self._new_unit_ids
                        and item.id not in self._updated_unit_ids
                    ):
                        self._updated_unit_ids.add(item.id)
                        inc_stat(spider, "vvzapi/units_updated")
                elif isinstance(item, Lecturer):
                    inc_stat(spider, "vvzapi/lecturers_updated")

            return item
        except Exception as e:  # noqa: BLE001 - log and keep the crawl running
            self.logger.error(
                "Error adding item",
                extra={
                    "item": item,
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                },
            )

    def remove_stale(self, item: UnitRelations):
        """
        Deletes what a unit page no longer lists. Everything else in this
        pipeline only adds or updates rows.
        """
        session = self.session
        courses = session.exec(
            select(Course).where(
                Course.unit_id == item.unit_id,
                col(Course.number).not_in(list(item.course_lecturers)),
            )
        ).all()
        stale: list[object] = [
            *courses,
            *session.exec(
                select(UnitLecturerLink).where(
                    UnitLecturerLink.unit_id == item.unit_id,
                    col(UnitLecturerLink.lecturer_id).not_in(item.lecturer_ids),
                )
            ),
            *session.exec(
                select(UnitExaminerLink).where(
                    UnitExaminerLink.unit_id == item.unit_id,
                    col(UnitExaminerLink.lecturer_id).not_in(item.examiner_ids),
                )
            ),
            *session.exec(
                select(UnitSectionLink).where(
                    UnitSectionLink.unit_id == item.unit_id,
                    col(UnitSectionLink.section_id).not_in(item.section_ids),
                )
            ),
        ]
        for number, lecturer_ids in item.course_lecturers.items():
            stale += session.exec(
                select(CourseLecturerLink).where(
                    CourseLecturerLink.course_number == number,
                    CourseLecturerLink.course_semkez == item.semkez,
                    col(CourseLecturerLink.lecturer_id).not_in(lecturer_ids),
                )
            )
        for row in stale:
            session.delete(row)
        session.flush()

        # Course lecturers are not tied to a unit and the same course can be part of
        # several units, so they only go once no unit has the course anymore.
        for course in courses:
            still_used = session.exec(
                select(Course).where(
                    Course.number == course.number, Course.semkez == course.semkez
                )
            ).first()
            if not still_used:
                links = session.exec(
                    select(CourseLecturerLink).where(
                        CourseLecturerLink.course_number == course.number,
                        CourseLecturerLink.course_semkez == course.semkez,
                    )
                ).all()
                stale += links
                for link in links:
                    session.delete(link)
        session.commit()

        if stale:
            self.logger.info(
                "Removed rows a unit page no longer lists",
                extra={
                    "unit_id": item.unit_id,
                    "removed": [repr(row) for row in stale],
                },
            )

    def close_spider(self, spider: Spider):
        """
        Update mappings after hopefully all LearningUnits have been added
        """
        if DEP_LINK.exists():
            for line in iter_lines(DEP_LINK):
                mapping = UnitDepartmentMapping.model_validate_json(line)
                unit = self.session.get(LearningUnit, mapping.unit_id)
                if unit:
                    self.logger.debug(
                        f"Updating LearningUnit id={mapping.unit_id} with department={mapping.department}"
                    )
                    unit.departments = [Department.get(dep) for dep in unit.departments]
                    if mapping.department not in unit.departments:
                        unit.departments.append(mapping.department)
                        self.session.add(unit)
                else:
                    self.logger.error(
                        f"Failed to update LearningUnit id={mapping.unit_id} with department={mapping.department}"
                    )
                    append(DEP_LINK.with_suffix(".failed"), mapping)
            DEP_LINK.unlink()

        if LEVEL_LINK.exists():
            for line in iter_lines(LEVEL_LINK):
                mapping = UnitLevelMapping.model_validate_json(line)
                unit = self.session.get(LearningUnit, mapping.unit_id)
                if unit:
                    self.logger.debug(
                        f"Updating LearningUnit id={mapping.unit_id} with level={mapping.level}"
                    )
                    unit.levels = [Level(level) for level in unit.levels]
                    if mapping.level not in unit.levels:
                        unit.levels.append(mapping.level)
                        self.session.add(unit)
                else:
                    self.logger.error(
                        f"Failed to update LearningUnit id={mapping.unit_id} with level={mapping.level}"
                    )
                    append(LEVEL_LINK.with_suffix(".failed"), mapping)
            LEVEL_LINK.unlink()

        self.session.commit()
        self.session.close()

        if isinstance(spider, UnitsSpider):
            for semkez, semester in spider.course_ids.items():
                if len(semester) > 0:
                    self.logger.warning(
                        "Not all courses were added for semester",
                        extra={"semkez": semkez, "remaining_courses": semester},
                    )
