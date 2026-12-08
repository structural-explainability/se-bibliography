"""Parse with Pybtex; recognize the optional three-line section convention."""

import hashlib
from pathlib import Path
import re

from se_bibliography.models import Corpus, Record

# WHY: an optional "=== " before and " ===" after the title, as used by
# the comment-section-outline VS Code extension, is not part of the name.
_HEADER = re.compile(
    r"^%\s*={5,}\s*\n%\s*(?:===\s+)?([^\n]+?)(?:\s+===)?\s*\n%\s*={5,}\s*$",
    re.MULTILINE,
)
_ENTRY = re.compile(
    r"^\s*@([a-z]+)\s*[({]\s*([^,\s{}()]+)\s*,", re.IGNORECASE | re.MULTILINE
)


def comment_sections(text: str) -> dict[str, str]:
    """Recognize headings preceding conventionally line-started entries.

    This is a section locator, not a BibTeX parser. Unrecognized layouts
    fall back to Uncategorized or explicit section keywords.
    """
    headers = list(_HEADER.finditer(text))
    result: dict[str, str] = {}
    for i, header in enumerate(headers):
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        for match in _ENTRY.finditer(text, header.end(), end):
            if match[1].lower() not in {"string", "comment", "preamble"}:
                result[match[2].casefold()] = header[1].strip()
    return result


def entry_lines(text: str) -> dict[str, int]:
    """Line number (from 1) where each entry starts, by casefolded key."""
    return {
        match[2].casefold(): text.count("\n", 0, match.start(1)) + 1
        for match in _ENTRY.finditer(text)
        if match[1].lower() not in {"string", "comment", "preamble"}
    }


def read_bibtex(path: Path, commit: str = "") -> Corpus:
    """Read without modifying the corpus. Fail on parser errors."""
    from pybtex.database import parse_string
    from pybtex.richtext import Text

    def plain(value: str) -> str:
        return " ".join(Text.from_latex(value).render_as("plaintext").split())

    raw = path.read_bytes()
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    sections = comment_sections(text)
    data = parse_string(text, "bibtex")
    records = []
    for key, entry in data.entries.items():
        fields = entry.fields
        keywords = tuple(
            dict.fromkeys(
                x.strip() for x in fields.get("keywords", "").split(",") if x.strip()
            )
        )
        explicit = [
            x.split(":", 1)[1].strip() for x in keywords if x.startswith("section:")
        ]
        if len(explicit) > 1 or (explicit and not explicit[0]):
            raise ValueError(f"{key}: expected at most one nonempty section keyword")
        section = (
            explicit[0] if explicit else sections.get(key.casefold(), "Uncategorized")
        )
        year = fields.get("year", "").strip()
        records.append(
            Record(
                key=key,
                kind=entry.type,
                title=plain(fields.get("title", "")),
                year=int(year) if re.fullmatch(r"[0-9]{4}", year) else None,
                authors=tuple(
                    dict.fromkeys(
                        plain(str(person)) for person in entry.persons.get("author", [])
                    )
                ),
                keywords=tuple(x for x in keywords if not x.startswith("section:")),
                section=section,
                url=fields.get("url", "").strip(),
                doi=fields.get("doi", "").strip(),
                annotation=plain(fields.get("annote", "")),
                eprint=fields.get("eprint", "").strip(),
                editors=tuple(
                    dict.fromkeys(
                        plain(str(person)) for person in entry.persons.get("editor", [])
                    )
                ),
            )
        )
    return Corpus(
        tuple(records),
        path.name,
        hashlib.sha256(raw).hexdigest(),
        commit,
        path=path.as_posix(),
        lines=entry_lines(text),
    )
