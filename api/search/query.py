import re
from collections.abc import Generator, Sequence
from enum import Enum
from typing import Literal as TLiteral
from typing import cast, get_args, override

from opentelemetry import trace
from pydantic import BaseModel
from pyparsing import (
    Group,
    Literal,
    NotAny,
    Optional,
    ParseException,
    QuotedString,
    Regex,
    Word,
    alphas,
    infixNotation,  # pyright: ignore[reportUnknownVariableType]
    opAssoc,
)
from rapidfuzz import fuzz, process, utils

tracer = trace.get_tracer(__name__)

ParsedType = Sequence["ParsedType | str"]

QueryKey = TLiteral[
    "title",
    "title_german",
    "title_english",
    "number",
    "credits",
    "year",
    "semester",
    "semkez",
    "semantic",
    "similar",
    "lecturer",
    "descriptions",
    "descriptions_german",
    "descriptions_english",
    "level",
    "department",
    "language",
    "offered",
    "examtype",
    "coursereview",
    "priority",
    "restricted",
    "primary_target_group",
]

OrderKey = TLiteral[QueryKey, "relevance"]

MAX_VECTOR_TERMS = 3

# A bare term shaped like a course number (252-0027, 252-0027-00L) searches numbers.
COURSE_NUMBER = re.compile(r"\d{3}-\d{4}(?:-\w{2,3})?")
# A semester key given a full semester code (s>=2026S) filters by semkez.
SEMKEZ = re.compile(r"\d{4}[SW]", re.IGNORECASE)

mapping: dict[str, QueryKey] = {
    "t": "title",
    "n": "number",
    "c": "credits",
    "mv": "credits",
    "ects": "credits",
    "tg": "title_german",
    "te": "title_english",
    "y": "year",
    "s": "semester",
    "l": "lecturer",
    "i": "lecturer",
    "instructor": "lecturer",
    "d": "descriptions",
    "dg": "descriptions_german",
    "de": "descriptions_english",
    "dep": "department",
    "dept": "department",
    "lvl": "level",
    "lev": "level",
    "lang": "language",
    "offeredin": "offered",
    "o": "offered",
    "off": "offered",
    "e": "examtype",
    "cr": "coursereview",
    "prio": "priority",
    "restrict": "restricted",
    "ptg": "primary_target_group",
    "target": "primary_target_group",
    "target_group": "primary_target_group",
    "sim": "similar",
}


def offered_in_query(names: Sequence[str]) -> str:
    """Build an `o:` query matching section paths that contain every given name.

    Each name becomes its own `o:` term; the search backend ANDs them, requiring a
    single section path (English or German) that contains all of them.
    """

    def term(name: str) -> str:
        quote_char = "`" if '"' in name else '"'
        return f"o:{quote_char}{name}{quote_char}"

    return " ".join(term(name) for name in names if name)


class Operator(str, Enum):
    eq = "="
    ne = "!="
    gt = ">"
    lt = "<"
    ge = ">="
    le = "<="

    @override
    def __str__(self) -> str:
        return self.value


class FilterOperator(BaseModel):
    key: QueryKey
    operator: Operator
    value: str

    @override
    def __str__(self) -> str:
        val = (
            f'"{self.value}"'
            if " " in self.value or '"' in self.value
            else f"'{self.value}'"
        )
        return f"{self.key}{self.operator}{val}"


class LogicalOperator(BaseModel):
    ops: list[FilterOperator | AND | OR]

    @override
    def __iter__(self) -> Generator[FilterOperator]:  # pyright: ignore[reportIncompatibleMethodOverride]
        for op in self.ops:
            if isinstance(op, FilterOperator):
                yield op
            else:
                yield from op

    @override
    def __str__(self) -> str:
        result = ""
        for i, op in enumerate(self.ops):
            if i > 0:
                result += f" {self.__class__.__name__.lower()} "  # AND / OR
            if isinstance(op, (AND, OR)):
                result += f"({op!s})"
            else:
                result += str(op)
        return result

    @override
    def __repr__(self) -> str:
        def _format_ops(ops: list[FilterOperator | AND | OR], indent: int = 0) -> str:
            lines: list[str] = []
            for op in ops:
                if isinstance(op, (AND, OR)):
                    lines.append(" " * indent + f"{op.__class__.__name__.lower()}:")
                    lines.append(_format_ops(op.ops, indent + 2))
                else:
                    lines.append(" " * indent + str(op))
            return "\n".join(lines)

        return _format_ops(self.ops)


class OR(LogicalOperator):
    pass


class AND(LogicalOperator):
    pass


def semantic_filter(phrase: str) -> FilterOperator:
    return FilterOperator(key="semantic", operator=Operator.eq, value=phrase)


def vector_terms(op: AND | OR) -> tuple[list[str], list[str]]:
    """Distinct non-empty `semantic:` phrases and `similar:` refs.

    Both cost a vector lookup each, so they share one limit (ValueError, HTTP 400).
    """
    terms: dict[QueryKey, list[str]] = {"semantic": [], "similar": []}
    for filter_ in op:
        if (values := terms.get(filter_.key)) is None:
            continue
        value = filter_.value.strip()
        if value and value not in values:
            values.append(value)
    if sum(len(values) for values in terms.values()) > MAX_VECTOR_TERMS:
        raise ValueError(
            f"At most {MAX_VECTOR_TERMS} semantic:/similar: terms per query"
        )
    return terms["semantic"], terms["similar"]


def _resolve_key(key: str, value: str) -> QueryKey | None:
    """The query key meant by `key`; a full semester code as value turns semester into semkez."""
    key_mapped = _find_closest_operators(key)
    if key_mapped == "semester" and SEMKEZ.fullmatch(value):
        return "semkez"
    return key_mapped


def _find_closest_operators(key: str) -> QueryKey | None:
    """Best effort to try to figure out what key a user meant"""
    with tracer.start_as_current_span("find_closest_operators") as span:
        span.set_attribute("key", key)
        key = key.lower()
        if key in mapping:
            result = mapping[key]
            span.set_attribute("matched", str(result))
            return result

        args = cast(Sequence[QueryKey], get_args(QueryKey))

        if key in args:
            result = cast(QueryKey, key)
            span.set_attribute("matched", str(result))
            return result

        # first see if there's a key that starts the same
        for query_key in args:
            if query_key.startswith(key):
                span.set_attribute("matched", str(query_key))
                return query_key

        # try to figure out the closest match
        if result := process.extractOne(
            key,
            args,
            scorer=fuzz.partial_ratio,
            processor=utils.default_process,
        ):
            matched_name, score, _ = result
            if score >= 60:
                span.set_attribute("matched", str(matched_name))
                span.set_attribute("match_score", score)
                return matched_name
        span.set_attribute("matched", "None")
        return None


def _negated_operator(op: Operator) -> Operator:
    match op:
        case Operator.eq:
            return Operator.ne
        case Operator.ne:
            return Operator.eq
        case Operator.gt:
            return Operator.le
        case Operator.ge:
            return Operator.lt
        case Operator.lt:
            return Operator.ge
        case Operator.le:
            return Operator.gt


def _parse_operator(item: ParsedType) -> FilterOperator | None:
    match item:
        case [str(key), ":", str(value)]:  # o:value
            key_mapped = _resolve_key(key, value)
            if not key_mapped:
                return None
            return FilterOperator(
                key=key_mapped,
                operator=Operator.eq,
                value=value,
            )
        case ["-", str(key), ":", str(value)]:  # -o:value
            key_mapped = _resolve_key(key, value)
            if not key_mapped:
                return None
            return FilterOperator(
                key=key_mapped,
                operator=Operator.ne,
                value=value,
            )
        case [str(key), ("=" | "!=" | ">" | "<" | ">=" | "<=") as operator, str(value)]:
            # o=val, o!=val, o>val, o<val, ...
            key_mapped = _resolve_key(key, value)
            if not key_mapped:
                return None
            return FilterOperator(
                key=key_mapped,
                operator=Operator(operator),
                value=value,
            )
        case [
            "-",
            str(key),
            ("=" | "!=" | ">" | "<" | ">=" | "<=") as operator,
            str(value),
        ]:
            # -o=val, -o!=val, -o>val, -o<val, ...
            key_mapped = _resolve_key(key, value)
            if not key_mapped:
                return None
            return FilterOperator(
                key=key_mapped,
                operator=_negated_operator(Operator(operator)),
                value=value,
            )
        case ["-", str(value)]:  # -val
            return _plain_filter(value, Operator.ne)
        case [str(value)]:  # val
            return _plain_filter(value, Operator.eq)
        case _:
            return None


def _is_quoted(value: str) -> bool:
    return value[:1] in ('"', "`")


def _plain_filter(value: str, operator: Operator) -> FilterOperator:
    """Quoted plain terms skip the semantic default; course numbers search numbers."""
    if _is_quoted(value):
        value = value[1:-1]
    key = "number" if COURSE_NUMBER.fullmatch(value) else "title"
    return FilterOperator(key=key, operator=operator, value=value)


def _mergeable_word(item: ParsedType | str) -> str | None:
    """A positive, unquoted plain word that semantic search takes over by default."""
    match item:
        case [str(value)] if not _is_quoted(value) and not COURSE_NUMBER.fullmatch(
            value
        ):
            return value
        case _:
            return None


def _build_ops(parsed: ParsedType, merge: bool = True) -> AND | OR:
    with tracer.start_as_current_span("build_ops"):
        ops: list[FilterOperator | AND | OR] = []
        ored = "OR" in parsed or "or" in parsed
        # AND groups merge their plain words into one phrase; OR operands stay apart.
        words: list[str] = []
        merged_at = 0
        for item in parsed:
            if isinstance(item, str) and (
                item.lower() == "or" or item.lower() == "and"
            ):
                continue
            if merge and (word := _mergeable_word(item)):
                if ored:
                    ops.append(semantic_filter(word))
                    continue
                if not words:
                    merged_at = len(ops)
                words.append(word)
                continue
            unparsed = _parse_operator(item)
            if unparsed:
                ops.append(unparsed)
            elif isinstance(item, str):
                raise ParseException("", 0, f"Unknown or invalid search term: {item}")
            else:
                ops.append(_build_ops(item, merge))
        if words:
            ops.insert(merged_at, semantic_filter(" ".join(words)))
        return OR(ops=ops) if ored else AND(ops=ops)


def _parse_query(query: str, parse_all: bool = False) -> ParsedType:
    with tracer.start_as_current_span("parse_query") as span:
        span.set_attribute("query", query)
        key = Word(alphas, alphas + "_")
        unquoted = Regex(r'[^\s()"`]+')
        quoted = QuotedString('"') | QuotedString("`")
        operand = quoted | unquoted
        # NOTE: ensure order of operators from longest to shortest to prevent parsing issues
        operator = (
            Literal("!=")
            | Literal(">=")
            | Literal("<=")
            | Literal(":")
            | Literal("=")
            | Literal(">")
            | Literal("<")
        )
        operator_term = Group(Optional(Literal("-")) + key + operator + operand)
        # plain terms keep their quotes so quoted text can stay a literal title match
        plain_operand = (
            QuotedString('"', unquote_results=False)
            | QuotedString("`", unquote_results=False)
            | unquoted
        )
        plain_term = Group(Optional(Literal("-")) + plain_operand)

        or_literal = Literal("OR") | Literal("or")
        and_literal = Literal("AND") | Literal("and")

        implicit_and = Optional(and_literal) + NotAny(or_literal)

        term = operator_term | plain_term
        parser = infixNotation(
            term,
            [
                (implicit_and, 2, opAssoc.LEFT),
                (or_literal, 2, opAssoc.LEFT),
            ],
        )
        return (
            parser.parseString(query, parse_all=parse_all).asList()  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
        )


def is_disjunction(query: str) -> bool:
    """Whether all of `query` parses to a top-level OR, so terms ANDed after it need parentheses."""
    try:
        ops = _build_ops(_parse_query(query, parse_all=True)).ops
    except ParseException:
        return False
    return len(ops) == 1 and isinstance(ops[0], OR)


def build_search_operators(query: str) -> AND | OR:
    with tracer.start_as_current_span("build_search_operators") as span:
        span.set_attribute("query", query)
        parsed = _parse_query(query)
        result = _build_ops(parsed)
        try:
            vector_terms(result)
        except ValueError:
            # Too many phrases: plain words stay title matches; explicit ones still fail.
            result = _build_ops(parsed, merge=False)
        span.set_attribute("operator_type", result.__class__.__name__)
        span.set_attribute("operator_count", len(result.ops))
        return result
