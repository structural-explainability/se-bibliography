"""Check relative links in Markdown files as a repository link checker would.

WHY: Repository link checkers (for example, lychee in CI) read Markdown files
in the source tree, not the built site. Checking the same relative paths
locally finds broken links before a push instead of after a CI run.

OBS: Only local relative targets are checked. External URLs are not requested,
so the check is fast and works offline.
"""

from pathlib import Path
import re
from urllib.parse import unquote

MARKDOWN_TARGET = re.compile(r"\]\(\s*(<[^>]+>|[^)\s]+)")
HTML_TARGET = re.compile(r"""\b(?:src|href)\s*=\s*["']([^"']+)["']""")
FENCE = re.compile(r"^\s*(```|~~~)")
EXTERNAL = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//|#)")


def _outside_fences(text: str) -> list[tuple[int, str]]:
    """Return numbered lines outside fenced code blocks."""
    lines: list[tuple[int, str]] = []
    fenced = False

    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            lines.append((number, line))

    return lines


def relative_targets(text: str) -> list[tuple[int, str]]:
    """Return (line number, target) for local relative link targets."""
    found: list[tuple[int, str]] = []

    for number, line in _outside_fences(text):
        targets = [m.strip("<>") for m in MARKDOWN_TARGET.findall(line)]
        targets += HTML_TARGET.findall(line)
        found.extend(
            (number, target)
            for target in targets
            if target and not EXTERNAL.match(target)
        )

    return found


def link_errors(files: list[Path]) -> list[str]:
    """Report relative targets that do not resolve from their own file."""
    errors: list[str] = []

    for path in sorted(files):
        text = path.read_text(encoding="utf-8")
        for number, target in relative_targets(text):
            local = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if local and not (path.parent / local).exists():
                errors.append(f"{path.as_posix()}:{number}: missing {target}")

    return errors


def markdown_files(output_dir: Path, root: Path) -> list[Path]:
    """Select generated and authored documentation plus root Markdown files."""
    files = set(output_dir.rglob("*.md")) if output_dir.is_dir() else set()
    files.update(root.glob("*.md"))
    return sorted(files)
