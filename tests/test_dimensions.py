"""Regression tests for multidimensional bibliography exploration."""

import csv
import json
from pathlib import Path

import pytest

from se_bibliography.analysis.authors import author_counts
from se_bibliography.analysis.dimensions import (
    context_matrix,
    keyword_matrix,
    keyword_prefixes,
    matrix_view,
    prefix_counts,
)
from se_bibliography.analysis.networks import cooccurrence
from se_bibliography.analysis.summary import summarize
from se_bibliography.generation import artifact_token, generate
from se_bibliography.models import Corpus, Record
from se_bibliography.renderers.markdown import reference


def example() -> Corpus:
    """Return a corpus with known associations and an editor-only record."""
    return Corpus(
        (
            Record(
                "a",
                "article",
                "A",
                2000,
                ("A", "B"),
                (
                    "topic:x",
                    "topic:x",
                    "topic:y",
                    "method:m",
                    "domain:d",
                    "plain",
                ),
                "One",
            ),
            Record(
                "b",
                "article",
                "B",
                2010,
                ("A",),
                ("topic:x", "method:m", "domain:d"),
                "Two",
            ),
            Record(
                "c",
                "book",
                "C",
                None,
                (),
                ("topic:z", "method:n"),
                "Two",
                editors=("Editor",),
            ),
        ),
        "sample.bib",
        "a" * 64,
    )


def test_prefixes_and_matrices() -> None:
    records = example().records

    assert keyword_prefixes(records) == (
        "domain",
        "method",
        "topic",
    )

    assert prefix_counts(records, "topic") == {
        "topic:x": 2,
        "topic:y": 1,
        "topic:z": 1,
    }

    assert keyword_matrix(records, "topic", "method") == {
        "topic:x": {"method:m": 2},
        "topic:y": {"method:m": 1},
        "topic:z": {"method:n": 1},
    }

    assert context_matrix(records, "topic", "year") == {
        "2000": {"topic:x": 1, "topic:y": 1},
        "2010": {"topic:x": 1},
    }

    assert context_matrix(records, "topic", "section")["Two"]["topic:z"] == 1

    matrix = keyword_matrix(records, "topic", "method")

    assert matrix_view(matrix, 1) == (
        ["topic:x"],
        ["method:m"],
        [[2]],
    )

    assert matrix_view({}, 1) == ([], [], [])


def test_filtered_networks() -> None:
    records = example().records

    full = cooccurrence(records, "keywords")

    assert full["topic:x"]["method:m"]["weight"] == 2

    graph = cooccurrence(
        records,
        "keywords",
        prefix="topic",
    )

    assert set(graph.nodes) == {
        "topic:x",
        "topic:y",
        "topic:z",
    }

    assert graph.number_of_edges() == 1

    graph = cooccurrence(
        records,
        "keywords",
        cross_prefix=("topic", "method"),
        min_occurrence=2,
        min_cooccurrence=2,
    )

    assert set(graph.nodes) == {"topic:x", "method:m"}
    assert graph.number_of_edges() == 1
    assert graph["topic:x"]["method:m"]["weight"] == 2

    graph = cooccurrence(
        records,
        "keywords",
        cross_prefix=("topic", "method"),
    )

    assert not graph.has_edge("topic:x", "topic:y")
    assert graph.nodes["topic:x"]["documents"] == 2


def test_editor_roles() -> None:
    records = example().records

    assert "Editor (ed.)" in reference(records[2])
    assert "Editor" not in author_counts(records)
    assert summarize(records)["editor_only_records"] == 1
    assert summarize(records)["missing_authors_and_editors"] == 0


def test_dimensions_and_independent_outputs(tmp_path: Path) -> None:
    corpus = example()

    generate(
        corpus,
        tmp_path,
        "build",
        "https://example.org/bib/",
    )

    page = (tmp_path / "explore-keyword-dimensions" / "index.md").read_text(
        encoding="utf-8"
    )

    assert "Prefix: topic" in page
    assert "Section × topic" in page
    assert 'src="../assets/html/' in page

    keywords_page = (tmp_path / "explore-keywords" / "index.md").read_text(
        encoding="utf-8"
    )

    assert "Keyword co-occurrence" in keywords_page

    data = tmp_path / "assets/data"

    stem = f"references-matrix-{artifact_token('method')}-{artifact_token('topic')}"

    matrix = json.loads((data / f"{stem}.json").read_text(encoding="utf-8"))

    assert matrix["counts"]["method:m"]["topic:x"] == 2
    assert matrix["provenance"]["sha256"] == corpus.sha256

    with (data / f"{stem}.csv").open(
        encoding="utf-8",
        newline="",
    ) as stream:
        assert {
            "row": "method:m",
            "column": "topic:x",
            "records": "2",
        } in list(csv.DictReader(stream))

    with (data / "references-records.csv").open(
        encoding="utf-8",
        newline="",
    ) as stream:
        assert json.loads(list(csv.DictReader(stream))[2]["editors"]) == ["Editor"]

    full = data / "keywords-vosviewer.json"
    before = full.read_bytes()

    generate(
        corpus,
        tmp_path,
        "networks",
        prefix="topic",
        min_cooccurrence=2,
    )

    assert full.read_bytes() == before

    filtered = data / f"keywords-vosviewer-prefix-{artifact_token('topic')}-n1-e2.json"

    assert filtered.is_file()

    assert not json.loads(filtered.read_text(encoding="utf-8"))["network"]["links"]

    generate(
        corpus,
        tmp_path,
        "keywords",
        prefix="method",
    )

    assert (
        tmp_path / f"explore-keywords-prefix-{artifact_token('method')}" / "index.md"
    ).is_file()


def test_cli_prefix_options(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from se_bibliography import cli

    monkeypatch.setattr(
        cli,
        "read_bibtex",
        lambda path, commit: example(),
    )

    assert (
        cli.main(
            [
                "keywords",
                "--by-prefix",
                "--input",
                "x.bib",
                "--output-dir",
                str(tmp_path),
            ]
        )
        == 0
    )

    assert (tmp_path / "explore-keyword-dimensions" / "index.md").is_file()

    assert (
        cli.main(
            [
                "networks",
                "--cross-prefix",
                "method",
                "topic",
                "--min-cooccurrence",
                "2",
                "--input",
                "x.bib",
                "--output-dir",
                str(tmp_path),
            ]
        )
        == 0
    )

    stem = (
        f"keywords-vosviewer-cross-{artifact_token('method')}"
        f"-{artifact_token('topic')}-n1-e2.json"
    )

    assert (tmp_path / "assets/data" / stem).is_file()

    assert (
        cli.main(
            [
                "keywords",
                "--prefix",
                "absent",
                "--input",
                "x.bib",
                "--output-dir",
                str(tmp_path),
            ]
        )
        == 1
    )
