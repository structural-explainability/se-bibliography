"""Discover supplied keyword dimensions and count observed relationships."""

from collections import Counter
from collections.abc import Callable, Iterable
from typing import Literal

from se_bibliography.analysis.keywords import keyword_counts
from se_bibliography.models import Record

Matrix = dict[str, dict[str, int]]


def keyword_prefix(label: str) -> str | None:
    """Return the supplied prefix of a nonempty prefix:value label."""
    prefix, separator, value = label.partition(":")
    return prefix.strip() if separator and prefix.strip() and value.strip() else None


def keyword_prefixes(records: tuple[Record, ...]) -> tuple[str, ...]:
    """Discover prefixes without imposing a predefined vocabulary."""
    prefixes = {
        prefix
        for record in records
        for label in record.keywords
        if (prefix := keyword_prefix(label)) is not None
    }
    return tuple(sorted(prefixes))


def prefix_counts(records: tuple[Record, ...], prefix: str) -> dict[str, int]:
    """Count distinct supplied labels in the selected dimension."""
    return {
        label: count
        for label, count in keyword_counts(records).items()
        if keyword_prefix(label) == prefix
    }


def labels_for_prefix(record: Record, prefix: str) -> tuple[str, ...]:
    """Return this record's labels in the selected dimension."""
    return tuple(k for k in record.keywords if keyword_prefix(k) == prefix)


def cross_counts(
    records: tuple[Record, ...],
    rows: Callable[[Record], Iterable[str]],
    columns: Callable[[Record], Iterable[str]],
) -> Matrix:
    """Count records containing each row/column pair, once per record."""
    counts: Counter[tuple[str, str]] = Counter()

    for record in records:
        counts.update((a, b) for a in set(rows(record)) for b in set(columns(record)))

    result: Matrix = {}

    for (a, b), count in sorted(counts.items()):
        result.setdefault(a, {})[b] = count

    return result


def keyword_matrix(records: tuple[Record, ...], left: str, right: str) -> Matrix:
    """Count associations between two different keyword dimensions."""
    if left == right:
        raise ValueError("Expected two different keyword prefixes")

    return cross_counts(
        records,
        lambda r: labels_for_prefix(r, left),
        lambda r: labels_for_prefix(r, right),
    )


def context_matrix(
    records: tuple[Record, ...],
    prefix: str,
    context: Literal["section", "year"],
) -> Matrix:
    """Count keyword associations with sections or known publication years."""

    def context_labels(record: Record) -> tuple[str, ...]:
        if context == "section":
            return (record.section,)
        return (str(record.year),) if record.year is not None else ()

    return cross_counts(
        records,
        context_labels,
        lambda r: labels_for_prefix(r, prefix),
    )


def matrix_view(
    matrix: Matrix,
    top: int,
    *,
    chronological: bool = False,
) -> tuple[list[str], list[str], list[list[int]]]:
    """Select readable axes by pair totals, preserving the complete export."""
    if top < 1:
        raise ValueError("top must be positive")

    totals: Counter[str] = Counter()

    for counts in matrix.values():
        totals.update(counts)

    rows = sorted(
        matrix,
        key=lambda k: (-sum(matrix[k].values()), k),
    )[:top]

    if chronological:
        rows.sort(key=int)

    columns = sorted(
        totals,
        key=lambda k: (-totals[k], k),
    )[:top]

    return (
        rows,
        columns,
        [[matrix[a].get(b, 0) for b in columns] for a in rows],
    )
