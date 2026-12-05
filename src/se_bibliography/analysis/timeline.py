"""Count dated records by year, decade and cumulative year."""

from collections import Counter
from itertools import accumulate

from se_bibliography.models import Record


def timeline(records: tuple[Record, ...]) -> dict[str, dict[str, int]]:
    """Generate a timeline of records by year, decade, and cumulative year."""
    years = Counter(r.year for r in records if r.year is not None)
    ordered = sorted(years.items())
    decades = Counter()
    for year, count in ordered:
        decades[year // 10 * 10] += count
    return {
        "year": {str(y): n for y, n in ordered},
        "decade": {f"{y}s": n for y, n in sorted(decades.items())},
        "cumulative": {
            str(y): n for (y, _), n in zip(ordered, accumulate(n for _, n in ordered))
        },
    }
