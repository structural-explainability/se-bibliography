"""Find the input and output folder when they are not given.

WHY: the search order and docs roots live in defaults.toml, so they can
change without changing code.
"""

from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
import tomllib
from typing import Any


@dataclass(frozen=True)
class Located:
    """An input file and its output folder, and the search entry that matched."""

    input: Path
    output_dir: Path
    rule: str


def defaults() -> dict[str, Any]:
    """The packaged defaults.toml."""
    text = files("se_bibliography").joinpath("defaults.toml").read_text("utf-8")
    return tomllib.loads(text)


def docs_root(root: Path, candidates: list[str]) -> Path:
    """The first candidate folder that exists under root, else the last."""
    for candidate in candidates:
        if (root / candidate).is_dir():
            return Path(candidate)
    return Path(candidates[-1])


def locate(root: Path, config: dict[str, Any] | None = None) -> Located:
    """The first search entry that names exactly one file under root."""
    config = defaults() if config is None else config
    order = config["search"]
    for entry in order:
        pattern = entry["input"]
        matches = sorted(p for p in root.glob(pattern) if p.is_file())
        if len(matches) > 1:
            names = ", ".join(p.relative_to(root).as_posix() for p in matches)
            raise ValueError(
                f"{pattern} matches {len(matches)} files ({names}); use --input"
            )
        if matches:
            output = docs_root(root, config["output"]["docs"]) / entry["subfolder"]
            return Located(matches[0].relative_to(root), output, pattern)
    tried = ", ".join(e["input"] for e in order)
    raise ValueError(f"no bibliography found (looked for {tried}); use --input")
