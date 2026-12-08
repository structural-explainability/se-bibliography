"""Accessible linked tables and reference collections."""

import hashlib
from html import escape
import re
from urllib.parse import quote, urlsplit

from se_bibliography.models import Record


def md(text: str) -> str:
    """Escape text for safe inclusion in Markdown."""
    value = escape(" ".join(text.split()), quote=False)
    return re.sub(r"([\\`*_\[\]|])", r"\\\1", value)


def anchor(label: str) -> str:
    """Generate a consistent anchor ID for a given label."""
    return "section-" + hashlib.sha256(label.encode()).hexdigest()[:16]


def reference(record: Record) -> str:
    """Render a single bibliographic record as a Markdown reference."""
    title = md(record.title or record.key)
    url = record.url or (f"https://doi.org/{record.doi}" if record.doi else "")
    if urlsplit(url).scheme.lower() in {"https", "http"} and urlsplit(url).netloc:
        target = quote(url, safe=":/?#[]@!$&()*+,;=%")
        title = f"[{title}](<{target}>)"
    if record.authors:
        authors = md("; ".join(record.authors))
    elif record.editors:
        role = "ed." if len(record.editors) == 1 else "eds."
        authors = md(f"{'; '.join(record.editors)} ({role})")
    else:
        authors = "Author or editor not recorded"
    year = str(record.year) if record.year is not None else "Year not recorded"
    return f"- {authors} ({year}). {title}." + (
        f" {md(record.annotation)}" if record.annotation else ""
    )


def section_table(groups: dict[str, list[Record]]) -> str:
    """Render a summary table of sections and their record counts as Markdown."""
    rows = ["| Research area | Records |", "| --- | ---: |"]
    rows.extend(f"| [{md(k)}](#{anchor(k)}) | {len(v)} |" for k, v in groups.items())
    rows.append(f"| **Total records** | **{sum(map(len, groups.values()))}** |")
    return "\n".join(rows)


def section_references(groups: dict[str, list[Record]]) -> str:
    """Render a collection of records grouped by section as Markdown references."""
    parts = []
    for name, records in groups.items():
        parts.append(
            f'<a id="{anchor(name)}"></a>\n\n## {md(name)}\n\n'
            + "\n".join(reference(r) for r in records)
        )
    return "\n\n".join(parts)


def count_table(counts: dict[str, int]) -> str:
    """Render a count table as Markdown."""
    return "\n".join(
        [
            "| Label | Records |",
            "| --- | ---: |",
            *(f"| {md(k)} | {v} |" for k, v in counts.items()),
        ]
    )


def network_embed(url: str, title: str) -> str:
    """Embed an interactive VOSviewer network."""
    src = escape(url + "&simple_ui=true", quote=True)

    return "\n".join(
        [
            "<iframe",
            f'  src="{src}"',
            f'  title="{escape(title, quote=True)}"',
            '  height="600"',
            '  loading="lazy"',
            "  allowfullscreen",
            '  style="width: 100%; border: 0;"',
            "></iframe>",
        ]
    )


def chart_embed(filename: str, title: str, height: int, up: str = "../") -> str:
    """Embed a chart on a page written as ``<page>/index.md``.

    WHY: Raw HTML paths are not rewritten by the site builder, so the page
    lives one folder below docs/ in both the source tree and the built site.
    The same ``../assets`` path then resolves in both places.
    Root pages such as overview.md pass ``up=""``.
    """
    src = f"{up}assets/html/{filename}"

    return "\n".join(
        [
            "<iframe",
            f'  src="{escape(src, quote=True)}"',
            f'  title="{escape(title, quote=True)}"',
            f'  height="{height + 30}"',
            '  loading="lazy"',
            '  style="width: 100%; border: 0;"',
            "></iframe>",
            "",
            f"[Open interactive chart]({src})",
        ]
    )
