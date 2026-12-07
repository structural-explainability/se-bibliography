"""Describe observed coverage of supplied metadata without judging content."""

from itertools import combinations
from typing import TypedDict

from se_bibliography.analysis.dimensions import (
    keyword_matrix,
    keyword_prefix,
    keyword_prefixes,
    prefix_counts,
)
from se_bibliography.analysis.sections import group_sections
from se_bibliography.models import Record


class PrefixCoverage(TypedDict):
    """Observed label counts for one discovered prefix."""

    labels: int
    records: int
    single_record_labels: int
    single_record_label_list: list[str]


def prefix_coverage(records: tuple[Record, ...]) -> dict[str, PrefixCoverage]:
    """Count labels per discovered prefix and list single-record labels."""
    result: dict[str, PrefixCoverage] = {}

    for prefix in keyword_prefixes(records):
        counts = prefix_counts(records, prefix)
        single = sorted(label for label, count in counts.items() if count == 1)
        result[prefix] = {
            "labels": len(counts),
            "records": sum(
                any(keyword_prefix(k) == prefix for k in r.keywords) for r in records
            ),
            "single_record_labels": len(single),
            "single_record_label_list": single,
        }

    return result


def pair_coverage(records: tuple[Record, ...]) -> dict[str, dict[str, int | float]]:
    """Compare observed label pairs with possible pairs for each prefix pair."""
    result: dict[str, dict[str, int | float]] = {}

    for left, right in combinations(keyword_prefixes(records), 2):
        matrix = keyword_matrix(records, left, right)
        possible = len(prefix_counts(records, left)) * len(
            prefix_counts(records, right)
        )
        observed = sum(len(row) for row in matrix.values())
        result[f"{left} × {right}"] = {
            "possible_pairs": possible,
            "observed_pairs": observed,
            "unobserved_pairs": possible - observed,
            "observed_share": round(observed / possible, 3) if possible else 0.0,
        }

    return result


def section_coverage(records: tuple[Record, ...]) -> dict[str, dict[str, int]]:
    """Count records and distinct labels per section for each prefix."""
    prefixes = keyword_prefixes(records)
    result: dict[str, dict[str, int]] = {}

    for section, members in group_sections(records).items():
        row = {"records": len(members)}
        for prefix in prefixes:
            row[prefix] = len(
                {k for r in members for k in r.keywords if keyword_prefix(k) == prefix}
            )
        result[section] = row

    return result


def metadata_coverage(records: tuple[Record, ...]) -> dict[str, list[str]]:
    """List record keys missing commonly expected metadata fields."""
    return {
        "missing_doi": sorted(r.key for r in records if not r.doi),
        "missing_url": sorted(r.key for r in records if not r.url),
        "missing_doi_and_url": sorted(
            r.key for r in records if not r.doi and not r.url
        ),
        "missing_annotation": sorted(r.key for r in records if not r.annotation),
        "missing_keywords": sorted(r.key for r in records if not r.keywords),
        "missing_year": sorted(r.key for r in records if r.year is None),
    }
