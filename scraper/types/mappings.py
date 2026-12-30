"""
Mappings for values we get on a separate page, but still want
to, for example, add to the LearningUnit model
"""

from pydantic import BaseModel

from api.catalog.models import Department, Level


class UnitDepartmentMapping(BaseModel):
    department: Department
    unit_id: int


class UnitLevelMapping(BaseModel):
    level: Level
    unit_id: int


class UnitRelations(BaseModel):
    """
    Everything a unit page links to right now. The other items only ever add
    rows, so the pipeline uses this to delete what the page no longer lists.
    """

    unit_id: int
    semkez: str
    lecturer_ids: set[int]
    examiner_ids: set[int]
    section_ids: set[int]
    course_lecturers: dict[str, set[int]]
    """Course number -> its lecturers. Lists every course of the unit."""
