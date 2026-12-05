"""Write header-based count tables."""

import csv
from pathlib import Path


def write_counts(path: Path, counts: dict[str, int]) -> None:
    """Write a count table to a CSV file at the specified path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["label", "count"])
        writer.writerows(counts.items())
