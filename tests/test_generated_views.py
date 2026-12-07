import json
from pathlib import Path
import xml.etree.ElementTree as ET

from se_bibliography.analysis.networks import cooccurrence
from se_bibliography.analysis.sections import group_sections
from se_bibliography.analysis.timeline import timeline
from se_bibliography.generation import generate
from se_bibliography.models import Corpus, Record
from se_bibliography.readers.bibtex import comment_sections
from se_bibliography.renderers.markdown import anchor


def sample() -> Corpus:
    return Corpus(
        (
            Record(
                "a",
                "article",
                "A & B",
                1852,
                ("A", "B"),
                ("topic:x", "topic:y"),
                "First",
                "https://example.org/a",
            ),
            Record("b", "article", "Other", 2026, ("A",), ("topic:x",), "Second"),
            Record("c", "misc", "Unknown date", None, (), (), "First"),
        ),
        "sample.bib",
        "a" * 64,
    )


def test_sections():
    assert {k: len(v) for k, v in group_sections(sample().records).items()} == {
        "First": 2,
        "Second": 1,
    }
    assert comment_sections(
        "% ========\n% First\n% ========\n@article{a, title={A}}\n% ========\n% Second\n% ========\n@book{b, title={B}}"
    ) == {"a": "First", "b": "Second"}


def test_timeline():
    assert timeline(sample().records)["cumulative"] == {"1852": 1, "2026": 2}


def test_network():
    assert (
        cooccurrence(sample().records, "keywords")["topic:x"]["topic:y"]["weight"] == 1
    )


def test_build(tmp_path: Path):
    generate(sample(), tmp_path, "build", "https://example.org/bib/")
    overview = (tmp_path / "overview.md").read_text()
    assert overview.index("references-summary-bar.svg") < overview.index(
        "| Corpus measure | Value |"
    )
    assert '<details markdown="1">' in overview
    assert "Corpus Measures and Completeness" in overview

    assert f"#{anchor('First')}" in overview
    assert "https://example.org/a" in overview
    assert "Total records" in overview
    ET.parse(tmp_path / "assets/images/references-summary-bar.svg")
    metrics = json.loads(
        (tmp_path / "assets/data/references-summary.json").read_text()
    )["metrics"]
    assert metrics["records"] == 3 and metrics["missing_year"] == 1
    assert (
        "app.vosviewer.com/?json="
        in (tmp_path / "explore-keywords-vosviewer.md").read_text()
    )
    assert (tmp_path / "assets/html/references-sections-pie.html").stat().st_size > 1000
    assert (tmp_path / "assets/data/references-records.csv").is_file()
