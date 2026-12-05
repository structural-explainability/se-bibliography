"""Domain-independent bibliographic observations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    """One bibliographic record with key metadata and optional annotations."""

    key: str
    kind: str
    title: str
    year: int | None
    authors: tuple[str, ...]
    keywords: tuple[str, ...]
    section: str
    url: str = ""
    doi: str = ""
    annotation: str = ""
    editors: tuple[str, ...] = ()


@dataclass(frozen=True)
class Corpus:
    """A collection of bibliographic records with provenance information."""

    records: tuple[Record, ...]
    source: str
    sha256: str
    commit: str = ""
