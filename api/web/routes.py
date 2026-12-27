from __future__ import annotations

import html
import os
import re
from datetime import date
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import quote, urlencode

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    Form,
    HTTPException,
    Query,
    Request,
)
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    RedirectResponse,
    StreamingResponse,
)
from opentelemetry import trace
from pydantic import BaseModel
from sqlalchemy import true
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from api.analytics.events import classify_client
from api.analytics.prometheus import INDEX_VIEWS
from api.catalog.models import (
    Course,
    HTTPCache,
    LatestSemkez,
    LearningUnit,
    Lecturer,
    Rating,
    Section,
    SectionPathView,
    SimilarCourse,
    UnitExaminerLink,
    UnitLecturerLink,
)
from api.catalog.sections import get_parent_from_unit
from api.catalog.semkez import (
    current_semkez,
    is_stale,
    previous_semkez,
    semkez_to_comparable,
)
from api.core.db import aget_meta_session, aget_session
from api.core.env import Settings
from api.routers.v1.units import get_unit
from api.search.query import offered_in_query
from api.search.router import run_search
from api.web.search_context import (
    FILTER_KEYS,
    build_new_search_context,
    build_new_search_state,
    compose_query,
    url_without,
)
from api.web.sitemap import generate_sitemap
from api.web.templates import catalog_response
from api.webhook import send_flagged_webhook

router = APIRouter()
tracer = trace.get_tracer(__name__)

# classic pages fetched "/" fragments with this header; keep caches from mixing the two
# TODO: deprecated, remove together with the fx-request branch in root()
VARY_FX = {"Vary": "FX-Request"}


@router.get("/new", include_in_schema=False, deprecated=True)
async def new_search_redirect(request: Request):
    # bare /new showed the empty filter page, which is /?q= now (plain / is the landing page)
    return RedirectResponse("/?" + (request.url.query or "q="), status_code=301)


@router.get("/", include_in_schema=False)
async def root(
    request: Request,
    q: Annotated[str | None, Query(description="Raw search query.")] = None,
    program: Annotated[
        int,
        Query(ge=0, description="Root programme section id; 0 means any."),
    ] = 0,
    section: Annotated[
        int,
        Query(ge=0, description="Section id below the programme; 0 means any."),
    ] = 0,
    newest: Annotated[
        bool,
        Query(description="Only the newest semester in the catalogue."),
    ] = False,
    semester: Annotated[
        list[str] | None,
        Query(description="Semester type filter: W (Autumn) or S (Spring)."),
    ] = None,
    level: Annotated[
        list[str] | None,
        Query(description="Degree-program level filter, e.g. BSC or MSC."),
    ] = None,
    dept: Annotated[
        list[str] | None,
        Query(description="Department id filter."),
    ] = None,
    min_credits: Annotated[
        int,
        Query(ge=0, le=20, description="Minimum ECTS; 0 means any."),
    ] = 0,
    min_rating: Annotated[
        float,
        Query(ge=0, le=5, description="Minimum CourseReview average; 0 means any."),
    ] = 0,
    sort: Annotated[str | None, Query(description="Sort key.")] = None,
    order_by: Annotated[
        str | None,
        Query(
            description="Legacy sort key of the classic page; used if sort is unset."
        ),
    ] = None,
    order: Annotated[
        str | None,
        Query(description="Sort direction; defaults per sort key."),
    ] = None,
    limit: Annotated[
        int,
        Query(ge=1, le=100, description="Results per page, snapped to 20-100."),
    ] = 20,
    page: Annotated[int, Query(ge=1, description="Page number.")] = 1,
    view: Annotated[
        Literal["table", "cards"],
        Query(description="Results layout."),
    ] = "table",
):
    if request.headers.get("fx-request") == "true":
        # only a browser-cached classic page sends this; send it to the full page instead
        # TODO: deprecated, remove once browser-cached classic pages have expired
        url = html.escape("/?" + urlencode(request.query_params.multi_items()))
        return HTMLResponse(
            f'<meta http-equiv="refresh" content="0;url={url}">'
            + f'<a href="{url}">This page was updated — continue</a>',
            headers={"Cache-Control": "no-store", "Clear-Site-Data": '"cache"'}
            | VARY_FX,
        )

    if q is None and not FILTER_KEYS & request.query_params.keys():
        INDEX_VIEWS.labels(
            client_type=classify_client(
                request.headers.get("user-agent"),
                "sec-fetch-mode" in request.headers,
            ),
        ).inc()
        return catalog_response("Index.Empty", headers=VARY_FX)

    state = await build_new_search_state(
        q=q or "",
        program=program,
        section=section,
        newest=newest,
        semesters=semester or (),
        levels=level or (),
        depts=dept or (),
        min_credits=min_credits,
        min_rating=min_rating,
        sort=sort,
        order_by=order_by,
        order=order,
        limit=limit,
        page=page,
    )
    query = compose_query(state)
    results = None
    error = None
    if query:
        try:
            results = await run_search(
                query,
                offset=(state.page - 1) * state.limit,
                limit=state.limit,
                order_by=state.order_by,
                order=state.order,
                source="web",
                view="new" if view == "table" else "big",
                page=state.page,
                request=request,
            )
        except HTTPException as exc:
            if exc.status_code != 400:
                raise
            error = str(exc.detail)
    context = build_new_search_context(
        state,
        request,
        results=results,
        error=error,
        view=view,
    )

    # old links (e.g. limit=10, snapped to 20) can point past the last page
    if results is not None and state.page > context["pages"]:
        return RedirectResponse(
            url_without(request, page=context["pages"]),
            status_code=303,
            headers=VARY_FX,
        )

    # jump to the course on a direct hit, but not while the user is narrowing with filters
    if (
        results
        and results.total == 1
        and not context["active_count"]
        and state.page == 1
    ):
        values = list(results.results.values())
        first = values[0].latest_unit() if len(values) == 1 else None
        if first:
            return RedirectResponse(
                f"/unit/{first.id}#q={quote(state.q, safe="!~*'()")}",
                status_code=303,
                headers=VARY_FX,
            )

    # sort, filter and page links multiply into endless URL variants for crawlers
    noindex = not query or bool(request.query_params.keys() - {"q"})
    return catalog_response(
        "New.Index",
        status_code=400 if error else 200,
        headers=VARY_FX,
        **context,
        robots="noindex" if noindex else None,
    )


class RecursiveSection(BaseModel):
    section: Section
    search_query: str = ""
    sub_sections: list[RecursiveSection] = []


@router.get("/unit/{unit_id}", include_in_schema=False)
async def unit_detail(
    request: Request,
    unit_id: int,
    session: Annotated[AsyncSession, Depends(aget_session, scope="function")],
    meta_session: Annotated[AsyncSession, Depends(aget_meta_session, scope="function")],
    query: Annotated[str | None, Query(alias="q"), str] = None,
):
    with tracer.start_as_current_span("unit_detail") as span:
        span.set_attribute("unit_id", unit_id)

        unit = await get_unit(unit_id, session)
        if not unit:  # TODO: redirect to 404 page once implemented
            return HTMLResponse(status_code=404)

        span.set_attribute("unit_number", unit.number or "")
        span.set_attribute("unit_title", unit.title_english or "")

        with tracer.start_as_current_span("lecturer"):
            lecturers = (
                await session.exec(
                    select(Lecturer)
                    .join(
                        UnitLecturerLink,
                        col(UnitLecturerLink.lecturer_id) == Lecturer.id,
                    )
                    .where(UnitLecturerLink.unit_id == unit_id)
                )
            ).all()
            span.set_attribute("lecturer_count", len(lecturers))

        with tracer.start_as_current_span("examiner"):
            examiners = (
                await session.exec(
                    select(Lecturer)
                    .join(
                        UnitExaminerLink,
                        col(UnitExaminerLink.lecturer_id) == Lecturer.id,
                    )
                    .where(UnitExaminerLink.unit_id == unit_id)
                )
            ).all()
            span.set_attribute("examiner_count", len(examiners))

        with tracer.start_as_current_span("courses"):
            courses = (
                await session.exec(select(Course).where(Course.unit_id == unit_id))
            ).all()
            span.set_attribute("course_count", len(courses))

        with tracer.start_as_current_span("sections"):
            sections = (await session.exec(get_parent_from_unit(unit_id))).all()
            span.set_attribute("section_count", len(sections))

        with tracer.start_as_current_span("semkezs"):
            semkezs = (
                await session.exec(
                    select(LearningUnit.id, LearningUnit.semkez)
                    .where(LearningUnit.number == unit.number)
                    .distinct()
                )
            ).all()
            span.set_attribute("semkez_count", len(semkezs))

        with tracer.start_as_current_span("section_tree"):
            with tracer.start_as_current_span("section_paths"):
                section_paths = {
                    row.id: row
                    for row in (
                        await session.exec(
                            select(SectionPathView).where(
                                col(SectionPathView.id).in_(
                                    [section.id for section in sections]
                                )
                            )
                        )
                    ).all()
                }

            def offered_in_names(section: Section) -> list[str]:
                path = section_paths.get(section.id)
                value = (path.path_en or path.path_de) if path else None
                if value:
                    return value.split(" > ")

                return [section.name_english or section.name or ""]

            # create tree structure of offered in sections
            section_ids = {
                section.id: RecursiveSection(
                    section=section,
                    search_query=offered_in_query(offered_in_names(section)),
                )
                for section in sections
            }
            root_sections: list[RecursiveSection] = []
            for section in sections:
                if section.parent_id and section.parent_id in section_ids:
                    parent_section = section_ids[section.parent_id]
                    parent_section.sub_sections.append(section_ids[section.id])
                else:
                    root_sections.append(section_ids[section.id])

        with tracer.start_as_current_span("flagged") as span:
            flagged = (
                await meta_session.exec(
                    select(HTTPCache).where(
                        col(HTTPCache.url).contains(f"semkez={unit.semkez}"),
                        col(HTTPCache.url).contains(f"lerneinheitId={unit.id}"),
                        col(HTTPCache.flagged) == true(),
                    )
                )
            ).first()
            span.set_attribute("is_flagged", flagged is not None)

        with tracer.start_as_current_span("latest_semkez"):
            latest_semkez = (
                await session.exec(
                    select(LatestSemkez.semkez)
                    .order_by(col(LatestSemkez.id).desc())
                    .limit(1)
                )
            ).first()
            is_unpublished = False
            if latest_semkez is not None:
                is_unpublished = semkez_to_comparable(
                    unit.semkez
                ) > semkez_to_comparable(latest_semkez)
            span.set_attribute("is_unpublished", is_unpublished)

        # allows us to add canonical links to the newest unit
        newest_unit_id, _ = max(
            [(id, semkez_to_comparable(sk)) for id, sk in semkezs],
            key=lambda x: x[1],
        )

        with tracer.start_as_current_span("rating"):
            rating = None
            average_rating = "n/a"
            if unit.number:
                rating = await session.get(Rating, unit.number)
                average_rating = rating.average() if rating else "n/a"

        with tracer.start_as_current_span("similar") as similar_span:
            similar: list[tuple[int, str, str]] = []  # unit id, number, title
            if unit.number:
                ranked_query = (
                    select(SimilarCourse.similar_number)
                    .where(SimilarCourse.number == unit.number)
                    .order_by(col(SimilarCourse.rank))
                )
                ranked = (await session.exec(ranked_query)).all()

                units_query = (
                    select(
                        col(LearningUnit.id),
                        col(LearningUnit.number),
                        col(LearningUnit.title_english),
                        col(LearningUnit.title),
                    )
                    .where(col(LearningUnit.number).in_(ranked))
                    .order_by(col(LearningUnit.semkez))
                )
                units = (await session.exec(units_query)).all()
                # Ordered by semester, so each number ends up with its newest unit.
                newest: dict[str, tuple[int, str]] = {}
                for similar_id, number, title_english, title in units:
                    if number is not None:
                        newest[number] = (similar_id, title_english or title or number)

                for number in ranked:
                    if number in newest:
                        similar_id, similar_title = newest[number]
                        similar.append((similar_id, number, similar_title))
            similar_span.set_attribute("similar_count", len(similar))
        since = previous_semkez(current_semkez(date.today()))
        similar_query = f"similar:{unit.id} semkez>={since}"

        links = {
            str(request.url_for("unit_detail", unit_id=newest_unit_id)): "canonical"
        }

        span.set_attribute("newest_unit_id", newest_unit_id)
        span.set_attribute(
            "average_rating",
            average_rating if isinstance(average_rating, (int, float)) else -1,
        )

        return catalog_response(
            "Unit.Index",
            request=request,
            query=query or "",
            unit=unit,
            sections=root_sections,
            courses=courses,
            lecturers=lecturers,
            examiners=examiners,
            semkezs=semkezs,
            is_outdated=is_stale(unit.semkez, [sk for _, sk in semkezs], date.today()),
            newest_unit_id=newest_unit_id,
            average_rating=average_rating,
            links=links,
            flagged=flagged is not None,
            is_unpublished=is_unpublished,
            similar=similar,
            similar_query=similar_query,
        )


@router.post("/unit/{unit_id}/flag", include_in_schema=False)
async def flag_unit(
    request: Request,
    unit_id: int,
    background_task: BackgroundTasks,
    session: Annotated[AsyncSession, Depends(aget_session, scope="function")],
    meta_session: Annotated[AsyncSession, Depends(aget_meta_session, scope="function")],
    reason: Annotated[str, Form()] = "",
):
    unit = await get_unit(unit_id, session)
    if not unit:
        return HTMLResponse(status_code=404)

    results = (
        await meta_session.exec(
            select(HTTPCache).where(
                col(HTTPCache.url).contains(f"semkez={unit.semkez}"),
                col(HTTPCache.url).contains(f"lerneinheitId={unit.id}"),
            )
        )
    ).all()

    for entry in results:
        entry.flagged = True
        meta_session.add(entry)

    await meta_session.commit()

    if Settings().flag_webhook:
        background_task.add_task(
            send_flagged_webhook,
            unit_id=unit_id,
            reason=reason,
        )

    base_url = str(request.url_for("unit_detail", unit_id=unit_id))
    return RedirectResponse(
        url=base_url,
        status_code=303,
    )


@router.get("/guide", include_in_schema=False)
async def guide():
    return catalog_response("Guide")


@router.get("/privacy", include_in_schema=False)
async def privacy():
    return catalog_response("Privacy")


@router.get("/{root}", include_in_schema=False)
async def root_static(root: str):
    if root not in [
        "android-chrome-192x192.png",
        "android-chrome-512x512.png",
        "apple-touch-icon.png",
        "favicon-16x16.png",
        "favicon-32x32.png",
        "favicon.ico",
        "site.webmanifest",
        "sitemap.xml",
        "robots.txt",
        "llms.txt",
    ]:
        return HTMLResponse(status_code=404)

    if root == "sitemap.xml":
        generate_sitemap(Settings().sitemap_expiry)
        return FileResponse(
            Path(__file__).parents[1] / "static" / "sitemap" / "sitemap.xml",
            media_type="application/xml",
        )
    elif root == "robots.txt":
        robots_path = Path(__file__).parents[1] / "static" / "robots.txt"
        if robots_path.exists():
            return FileResponse(robots_path, media_type="text/plain")
        return HTMLResponse(status_code=404)

    root_path = Path(__file__).parents[1] / "static" / root
    if root_path.exists():
        match root_path.suffix:
            case ".png":
                return FileResponse(root_path, media_type="image/png")
            case ".ico":
                return FileResponse(root_path, media_type="image/x-icon")
            case ".webmanifest":
                return FileResponse(root_path, media_type="application/manifest+json")
            case _:
                return FileResponse(root_path)

    return HTMLResponse(status_code=404)


@router.get("/sitemap/{sitemap_file}", include_in_schema=False)
async def sitemap_files(sitemap_file: str):
    if re.match(r"sitemap(-\w+?)?\.xml", sitemap_file) is None:
        return HTMLResponse(status_code=404)
    sitemap_path = Path(__file__).parents[1] / "static" / "sitemap" / sitemap_file
    if sitemap_path.exists():
        return FileResponse(sitemap_path, media_type="application/xml")
    return HTMLResponse(status_code=404)


@router.get("/static/{file_path:path}", include_in_schema=False)
async def static_files(file_path: str):
    if file_path.startswith("components"):
        """
        Jinjax static files (JS/CSS) have the path of "/static/components/..."
        and are located in `api/templates` instead of in `api/static` like
        other static files.
        """
        if not file_path.endswith(".js") and not file_path.endswith(".css"):
            return HTMLResponse(status_code=404)
        static_dir = Path("api/templates")
        file_path = file_path.removeprefix("components/")
    else:
        static_dir = Path("api/static")

    # ----------------------------------
    # | Prevent directory traversal.   |
    # | Ensures the real path is still |
    # | within the static directory.   |
    # ----------------------------------
    static_dir = Path(os.path.realpath(static_dir))
    requested_path = Path(os.path.realpath(static_dir / file_path.lstrip("/")))
    common_path = os.path.commonpath([static_dir, requested_path])
    if common_path != str(static_dir):
        print(f"Directory traversal attempt detected: {requested_path = }")
        raise HTTPException(status_code=404, detail="Not found")
    # ----------------------------------

    requested_file = static_dir / requested_path
    if not requested_file.exists() or not requested_file.is_file():
        requested_file /= "index.html"
        if not requested_file.exists() or not requested_file.is_file():
            raise HTTPException(status_code=404, detail="Not Found")

    # Determine media type based on file extension
    extension = requested_file.suffix.lower()
    media_types = {
        ".html": "text/html",
        ".css": "text/css",
        ".js": "application/javascript",
        ".json": "application/json",
        ".xml": "application/xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".svg": "image/svg+xml",
        ".ico": "image/x-icon",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
        ".ttf": "font/ttf",
        ".eot": "application/vnd.ms-fontobject",
        ".otf": "font/otf",
    }
    media_type = media_types.get(extension, "application/octet-stream")
    return StreamingResponse(requested_file.open("rb"), media_type=media_type)
