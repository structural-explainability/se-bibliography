"""Descriptive measures; missing values remain visible."""

from se_bibliography.analysis.sections import group_sections
from se_bibliography.models import Record


def summarize(records: tuple[Record, ...]) -> dict[str, int | None]:
    """Summarize a collection of Record objects with descriptive measures."""
    years = [r.year for r in records if r.year is not None]
    return {
        "records": len(records),
        "sections": len(group_sections(records)),
        "earliest_year": min(years) if years else None,
        "latest_year": max(years) if years else None,
        "year_span": max(years) - min(years) if years else None,
        "missing_year": len(records) - len(years),
        "author_labels": len({a for r in records for a in r.authors}),
        "keyword_labels": len({k for r in records for k in r.keywords}),
        "missing_authors": sum(not r.authors for r in records),
        "editor_labels": len({e for r in records for e in r.editors}),
        "editor_only_records": sum(not r.authors and bool(r.editors) for r in records),
        "missing_authors_and_editors": sum(
            not r.authors and not r.editors for r in records
        ),
        "missing_keywords": sum(not r.keywords for r in records),
    }
