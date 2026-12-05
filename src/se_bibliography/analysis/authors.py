"""Count supplied author labels, not resolved personal identities."""

from collections import Counter

from se_bibliography.models import Record


def author_counts(records: tuple[Record, ...]) -> dict[str, int]:
    """Count the occurrences of each author across all records."""
    counts = Counter(a for r in records for a in set(r.authors))
    return dict(
        sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].casefold(), kv[0]))
    )
