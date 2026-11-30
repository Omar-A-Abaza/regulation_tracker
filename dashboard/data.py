"""Data for the dashboard: loading from the database, filtering, and small helpers.

No Streamlit in this file, so it's easy to test.
"""
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.engine import Engine

from database import repository as repo
from database.models import Document

ROOT = Path(__file__).resolve().parent.parent
TIMELINE_FILE = ROOT / "data" / "timeline.yaml"

FRAMEWORKS = {"eu_ai_act": "EU AI Act", "nist_ai_rmf": "NIST", "us_federal": "US federal", "us_state": "US states"}
CATEGORIES = {
    "gpai": "GPAI", "high_risk": "High-risk", "prohibited": "Banned uses", "penalties": "Fines & enforcement",
    "transparency": "Transparency", "governance": "Governance", "other": "Other",
}
SOURCES = {
    "eurlex": "EUR-Lex", "eu_ai_office": "EU AI Office", "nist": "NIST",
    "federal_register": "Federal Register", "state_laws": "State law",
}
# Names used in the scrape log (one per scraper).
RUN_SOURCES = {
    "eurlex": "EUR-Lex", "eurlex_versions": "EUR-Lex (AI Act text versions)", "eu_ai_office": "EU AI Office",
    "nist": "NIST", "federal_register": "Federal Register", "pages": "Watched pages",
}
DATE_RANGES = {"Last 30 days": 30, "Last 90 days": 90, "Last 12 months": 365, "All time": None}
# Urgency from the AI summary. "none" = not summarized yet.
RISK_LEVELS = {"Action Required": "🔴 Action Required", "Watch": "🟡 Watch",
               "Informational": "⚪ Informational", "none": "Not summarized yet"}
# Short forms people type, and the full names our documents use.
SEARCH_ALIASES = {
    "ftc": "federal trade commission",
    "eo": "executive order",
    "caisi": "center for ai standards",
    "fda": "food and drug administration",
    "doe": "energy department",
    "dhs": "homeland security",
}


@dataclass
class DocRow:
    id: int
    source: str
    title: str
    url: str
    date_published: date | None
    date_detected: datetime
    framework: str
    note: str | None
    status: str  # "new", "backfill" (found on a scraper's first run) or "seed" (starting data)
    categories: list[str] = field(default_factory=list)
    summary: dict | None = None
    risk_level: str | None = None
    watched: bool = False  # an "updated" note from the page watcher, not a document from a source

    @property
    def is_new(self) -> bool:
        return self.status == "new"


def source_label(doc: DocRow) -> str:
    """Where a document came from: a source's name, "Watched page", or "Starting data"."""
    if doc.watched:
        return "Watched page"
    if doc.status == "seed":
        return "Starting data"
    return SOURCES.get(doc.source, doc.source)


@dataclass
class SourceHealth:
    key: str
    label: str
    status: str
    last_checked: datetime
    new_count: int
    error: str | None


def load_documents(engine: Engine) -> list[DocRow]:
    with repo.make_session(engine) as session:
        backfill_runs = repo.first_run_ids(session)
        rows = []
        for doc in session.scalars(select(Document)):
            status = "seed" if doc.is_seed else "new" if repo.is_new(doc, backfill_runs) else "backfill"
            rows.append(DocRow(
                id=doc.id, source=doc.source, title=doc.title, url=doc.url, date_published=doc.date_published,
                date_detected=doc.date_detected, framework=doc.framework, note=doc.note, status=status,
                categories=list(doc.categories or []), summary=doc.summary_json, risk_level=doc.risk_level,
                watched=(doc.external_id or "").startswith("page:"),
            ))
    return sort_newest_first(rows)


def sort_newest_first(docs: list[DocRow]) -> list[DocRow]:
    # Documents with no publish date go last.
    return sorted(docs, key=lambda d: (d.date_published is not None, d.date_published or date.min, d.id), reverse=True)


def filter_documents(
    docs: list[DocRow],
    *,
    today: date,
    frameworks: list[str] | None = None,
    categories: list[str] | None = None,
    sources: list[str] | None = None,
    days: int | None = None,
    query: str = "",
    risk_levels: list[str] | None = None,
) -> list[DocRow]:
    """Empty filter lists mean "everything"."""
    query = query.strip().lower()
    terms = [query, SEARCH_ALIASES[query]] if query in SEARCH_ALIASES else [query]
    since = today - timedelta(days=days) if days is not None else None
    kept = []
    for doc in docs:
        if frameworks and doc.framework not in frameworks:
            continue
        if categories and not set(doc.categories) & set(categories):
            continue
        if sources and doc.source not in sources:
            continue
        if risk_levels and (doc.risk_level or "none") not in risk_levels:
            continue
        if since and (doc.date_published is None or doc.date_published < since):
            continue
        text = f"{doc.title} {doc.note or ''}".lower()
        if query and not any(term in text for term in terms):
            continue
        kept.append(doc)
    return kept


def new_this_week(docs: list[DocRow], now: datetime, days: int = 7) -> list[DocRow]:
    """Really new documents (not starting data, not first-run backfill) found in the last `days` days."""
    since = now - timedelta(days=days)
    return [d for d in docs if d.is_new and d.date_detected >= since]


CHECK_EVERY_DAYS = 7  # the weekly job runs every Monday


def check_is_late(last_checked: datetime, now: datetime) -> bool:
    """True when the sources should have been checked again by now (one spare day for delays)."""
    return now - last_checked > timedelta(days=CHECK_EVERY_DAYS + 1)


def load_health(engine: Engine) -> list[SourceHealth]:
    with repo.make_session(engine) as session:
        runs = repo.last_runs(session)
    return [
        SourceHealth(key=key, label=RUN_SOURCES.get(key, key), status=run.status, last_checked=run.started_at,
                     new_count=run.new_count, error=run.error)
        for key, run in sorted(runs.items(), key=lambda kv: RUN_SOURCES.get(kv[0], kv[0]))
    ]


def load_milestones(path: Path = TIMELINE_FILE) -> list[dict]:
    return sorted(yaml.safe_load(path.read_text())["milestones"], key=lambda m: m["date"])


# --- timeline -------------------------------------------------------------

JURISDICTIONS = {"EU": "EU", "US-CA": "California", "US-CO": "Colorado"}


def time_ago(then: datetime, now: datetime) -> str:
    seconds = (now - then).total_seconds()
    if seconds < 60:
        return "just now"
    for unit, size in (("day", 86400), ("hour", 3600), ("minute", 60)):
        if seconds >= size:
            n = int(seconds // size)
            return f"{n} {unit}{'s' if n != 1 else ''} ago"
    return "just now"


def nice_date(d: date) -> str:
    return f"{d:%b} {d.day}, {d.year}"


# --- numbers for the charts ------------------------------------------------

def month_start(d: date) -> date:
    return d.replace(day=1)


def add_months(d: date, months: int) -> date:
    total = d.year * 12 + d.month - 1 + months
    return date(total // 12, total % 12 + 1, 1)


def docs_per_month(docs: list[DocRow], today: date, months: int = 12) -> list[tuple[date, int]]:
    """Documents published in each of the last `months` months (this month included), oldest first.
    Months with no documents count as 0. Undated documents are left out."""
    first = add_months(month_start(today), -(months - 1))
    counts = {add_months(first, i): 0 for i in range(months)}
    for doc in docs:
        if doc.date_published and first <= doc.date_published <= today:
            counts[month_start(doc.date_published)] += 1
    return list(counts.items())


def count_by_topic(docs: list[DocRow]) -> list[tuple[str, int]]:
    """How many documents touch each topic, biggest first and "Other" last. A document can have more
    than one topic."""
    other = CATEGORIES["other"]
    counts = {label: 0 for label in CATEGORIES.values()}
    for doc in docs:
        for label in {CATEGORIES.get(c, other) for c in doc.categories} or {other}:
            counts[label] += 1
    return sorted(((k, v) for k, v in counts.items() if v), key=lambda kv: (kv[0] == other, -kv[1], kv[0]))


def count_by_source(docs: list[DocRow]) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for doc in docs:
        label = source_label(doc)
        counts[label] = counts.get(label, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def count_by_urgency(docs: list[DocRow]) -> list[tuple[str, int]]:
    """Documents per AI urgency level, in the order of RISK_LEVELS ("none" = not summarized yet)."""
    counts = {level: 0 for level in RISK_LEVELS}
    for doc in docs:
        counts[doc.risk_level if doc.risk_level in counts else "none"] += 1
    return list(counts.items())


# --- email sign-up -------------------------------------------------------------

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def looks_like_email(text: str) -> bool:
    """A light check that catches typos. The confirmation email (double opt-in) is the real check."""
    text = text.strip()
    return len(text) <= 254 and bool(EMAIL_PATTERN.match(text))
