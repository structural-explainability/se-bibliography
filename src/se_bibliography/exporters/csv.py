"""Write header-based count tables."""

import csv
from pathlib import Path


def write_counts(path: Path, counts: dict[str, int]) -> None:
    """Write a count table to a CSV file at the specified path."""
    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: newline = ""
    with path.open("w", encoding="utf-8", newline="") as stream:
        # REQ: lineterminator = "\n"
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["label", "count"])
        writer.writerows(counts.items())


def write_matrix(path: Path, matrix: dict[str, dict[str, int]]) -> None:
    """Export every nonzero pair count in a tidy, header-based table."""
    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: newline = ""
    with path.open("w", encoding="utf-8", newline="") as stream:
        # REQ: lineterminator = "\n"
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["row", "column", "records"])
        writer.writerows(
            (a, b, count) for a, counts in matrix.items() for b, count in counts.items()
        )
