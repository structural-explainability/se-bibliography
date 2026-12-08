"""Structural checks, not verification of scholarly claims."""

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Literal

from se_bibliography.models import Corpus, Record

# WHY: Curators keep the keyword vocabulary next to the .bib file.
VOCABULARY_FILE = "references-keywords.md"
_VOCABULARY_TOKEN = re.compile(r"`([a-z0-9][a-z0-9-]*:[^`\s]+)`")
_ARXIV = re.compile(
    r"(?:arxiv\.org/(?:abs|pdf)/|10\.48550/arxiv\.)([0-9]{4}\.[0-9]{4,5})",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Issue:
    """One finding, located at path:line when the line is known."""

    level: Literal["error", "warning"]
    key: str
    message: str
    path: str = ""
    line: int = 0

    def __str__(self) -> str:
        """Format as ``path:line: level: key: message`` for editors."""
        where = f"{self.path}:{self.line}: " if self.path and self.line else ""
        return f"{where}{self.level}: {self.key}: {self.message}"


def validate(records: tuple[Record, ...]) -> list[str]:
    """Validate a tuple of Record objects for structural issues."""
    errors = []
    seen: set[str] = set()
    for record in records:
        if record.key.casefold() in seen:
            errors.append(f"Duplicate citation key: {record.key}")
        seen.add(record.key.casefold())
        if not record.title:
            errors.append(f"Missing title: {record.key}")
    return errors


def read_vocabulary(path: Path) -> set[str]:
    """Keywords listed in backticks in a vocabulary Markdown file."""
    return set(_VOCABULARY_TOKEN.findall(path.read_text(encoding="utf-8")))


def arxiv_id(record: Record) -> str:
    """The arXiv identifier named by eprint, DOI or URL, if any."""
    if re.fullmatch(r"[0-9]{4}\.[0-9]{4,5}", record.eprint):
        return record.eprint
    for value in (record.doi, record.url):
        match = _ARXIV.search(value)
        if match:
            return match[1]
    return ""


def title_token(title: str) -> str:
    """A title with case, punctuation and spacing removed."""
    return re.sub(r"[^0-9a-z]+", "", title.casefold())


def check(corpus: Corpus, vocabulary: set[str] | None = None) -> list[Issue]:
    """Errors (structure) and warnings (likely mistakes), in file order.

    Errors: duplicate key, missing title.
    Warnings: keyword not in the vocabulary (when one is given), and
    records sharing a DOI, an arXiv identifier or a normalized title.
    """
    issues: list[Issue] = []

    def add(level: Literal["error", "warning"], record: Record, message: str) -> None:
        line = corpus.lines.get(record.key.casefold(), 0)
        issues.append(Issue(level, record.key, message, corpus.path, line))

    seen: set[str] = set()
    first: dict[tuple[str, str], str] = {}
    for record in corpus.records:
        if record.key.casefold() in seen:
            add("error", record, "duplicate citation key")
        seen.add(record.key.casefold())
        if not record.title:
            add("error", record, "missing title")
        if vocabulary is not None:
            for keyword in record.keywords:
                if keyword not in vocabulary:
                    add(
                        "warning",
                        record,
                        f"keyword not in {VOCABULARY_FILE}: {keyword}",
                    )
        for kind, value in (
            ("DOI", record.doi.casefold()),
            ("arXiv identifier", arxiv_id(record)),
            ("title", title_token(record.title)),
        ):
            if not value:
                continue
            other = first.setdefault((kind, value), record.key)
            if other != record.key:
                add("warning", record, f"same {kind} as {other}")
    return issues


def summary(issues: list[Issue]) -> str:
    """One line: counts of errors and warnings."""
    errors = sum(i.level == "error" for i in issues)
    warnings = len(issues) - errors
    return f"{errors} error{'s' * (errors != 1)}, {warnings} warning{'s' * (warnings != 1)}"
