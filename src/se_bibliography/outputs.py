"""Find and remove files an earlier build wrote.

WHY: build writes and overwrites, but never removed anything, so views of
a removed section, keyword or prefix stayed in the docs. A build now
removes what earlier builds generated, then writes everything again.
Only files this tool can recognize as its own are touched.
"""

from pathlib import Path

from se_bibliography.generation import GENERATED_MARKER

ASSET_FOLDERS = ("assets/data", "assets/html", "assets/images")
ASSET_PREFIXES = ("references-", "keywords-", "authors-")


def generated_files(out: Path) -> set[Path]:
    """Files under out that an earlier build generated.

    Pages: Markdown files whose first line is the generated marker.
    Assets: files in the asset folders named with a generated prefix.
    """
    found: set[Path] = set()
    if not out.is_dir():
        return found
    for page in out.rglob("*.md"):
        with page.open(encoding="utf-8", errors="replace") as f:
            if f.readline().rstrip("\n") == GENERATED_MARKER:
                found.add(page)
    for folder in ASSET_FOLDERS:
        base = out / folder
        if base.is_dir():
            found.update(
                p
                for p in base.iterdir()
                if p.is_file() and p.name.startswith(ASSET_PREFIXES)
            )
    return found


def remove(files: set[Path], out: Path) -> None:
    """Delete files, then any folders under out they leave empty."""
    for path in files:
        path.unlink(missing_ok=True)
    for folder in sorted({p.parent for p in files}, key=lambda p: -len(p.parts)):
        current = folder
        while current != out and current.is_dir() and not any(current.iterdir()):
            current.rmdir()
            current = current.parent
