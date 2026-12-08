"""Starter files for a new bibliography (the init command)."""

from pathlib import Path

CURATED = """\
% ============================================================
% references-curated.bib
% ============================================================
% Records grouped under section headings. Keywords use prefix:value;
% list each keyword in references-keywords.md.
% Omit missing metadata; never guess.

% ============================================================
% === Example Section ===
% ============================================================

@book{knuth1984texbook,
  author   = {Knuth, Donald E.},
  title    = {The {\\TeX}book},
  publisher = {Addison-Wesley},
  year     = {1984},
  keywords = {type:book, topic:typesetting, tool:tex},
}
"""

KEYWORDS = """\
# Reference Keywords

Keywords used in [references-curated.bib](references-curated.bib).
Each keyword has the form `prefix:value`, in lowercase, with words
joined by hyphens. `se-bibliography validate` warns about keywords
not listed here.

| Keyword             | Use                        |
| ------------------- | -------------------------- |
| `type:book`         | A book                     |
| `topic:typesetting` | Typesetting and layout     |
| `tool:tex`          | The TeX typesetting system |
"""

FILES = {
    "references-curated.bib": CURATED,
    "references-keywords.md": KEYWORDS,
}


def init(folder: Path) -> list[Path]:
    """Write starter files into folder. Never overwrite an existing file."""
    targets = [folder / name for name in FILES]
    existing = [p for p in targets if p.exists()]
    if existing:
        names = ", ".join(p.as_posix() for p in existing)
        raise ValueError(f"already exists, nothing written: {names}")
    folder.mkdir(parents=True, exist_ok=True)
    for path in targets:
        # REQ: encoding = "utf-8"
        # REQ: newline = "\n"
        path.write_text(FILES[path.name], encoding="utf-8", newline="\n")
    return targets
