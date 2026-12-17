import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from urllib.parse import quote

from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from jinja2 import Environment, FileSystemLoader
from jinja2_htmlmin import minify_loader
from jinja2_pluralize import pluralize_dj
from jinjax import Catalog
from jinjax.jinjax import JinjaX
from opentelemetry import trace
from starlette.background import BackgroundTask

from api.core.version import get_api_version

tracer = trace.get_tracer(__name__)

templates_dir = Path("api") / "templates"

env = Environment(
    loader=minify_loader(
        FileSystemLoader(templates_dir),
        remove_comments=True,
        remove_empty_space=True,
        remove_all_empty_space=True,
        reduce_boolean_attributes=True,
    )
)
templates = Jinja2Templates(env=env)


def trim_float(value: float | None) -> int | float:
    if value is None:
        return 0
    if value % 1 == 0:
        return int(value)
    return round(value, 3)


def urlquote(value: object) -> str:
    """Percent-encode like `encodeURIComponent` (decode with `decodeURIComponent`)."""
    return quote(str(value), safe="!~*'()")


# o:/offered/dep/dept/department terms, quoted or bare (the parser prefix-matches keys).
_SECTION_TERM = re.compile(
    r'(?<!\w)-?(?:o|off\w*|dep\w*)(?:!=|[:=])\s?(?:"[^"]*"|`[^`]*`|[^\s()]+)',
    re.IGNORECASE,
)


def strip_section_filters(query: str) -> str:
    """The query without section/department terms, for handing off to the /new pickers."""
    stripped = _SECTION_TERM.sub(" ", query)
    return " ".join(re.sub(r"\(\s*\)", " ", stripped).split())


# jinja2 infers the filter/global maps from their specific default values, so assigning
# custom callables of different signatures reports a false positive.
templates.env.filters["pluralize"] = pluralize_dj
templates.env.filters["trim_float"] = trim_float  # pyright: ignore[reportArgumentType]
templates.env.filters["urlquote"] = urlquote
templates.env.filters["strip_section_filters"] = strip_section_filters
templates.env.globals["version"] = get_api_version()  # pyright: ignore[reportArgumentType]


env.add_extension(JinjaX)
catalog = Catalog(jinja_env=env)
catalog.add_folder(templates_dir / "components")
catalog.add_folder(templates_dir / "pages")
catalog.add_folder(templates_dir / "layouts")


def catalog_response(
    name: str,
    status_code: int = 200,
    headers: Mapping[str, str] | None = None,
    media_type: str | None = None,
    background: BackgroundTask | None = None,
    **kwargs: Any,  # pyright: ignore[reportExplicitAny, reportAny]
):
    with tracer.start_as_current_span("catalog_response") as span:
        span.set_attribute("template_name", name)
        span.set_attribute("status_code", status_code)
        return HTMLResponse(
            catalog.render(name, **kwargs),  # pyright: ignore[reportAny]
            status_code=status_code,
            headers=headers,
            media_type=media_type,
            background=background,
        )
