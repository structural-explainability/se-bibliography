"""Full counting: at most one occurrence per record and label."""

from collections import Counter

from se_bibliography.models import Record


def keyword_counts(records: tuple[Record, ...]) -> dict[str, int]:
    """Count the occurrences of each keyword across all records."""
    counts = Counter(k for r in records for k in set(r.keywords))
    return dict(
        sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].casefold(), kv[0]))
    )
