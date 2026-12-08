"""Stable JSON serialization."""

import json
from pathlib import Path


def write_json(path: Path, data: object) -> None:
    """Write data to a JSON file at the specified path."""
    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: newline = "\n"
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
