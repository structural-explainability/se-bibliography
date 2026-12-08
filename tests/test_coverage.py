"""Regression tests for discovered prefix networks and coverage reporting."""

import json
from pathlib import Path

import pytest

from se_bibliography.analysis.coverage import (
    metadata_coverage,
    pair_coverage,
    prefix_coverage,
    section_coverage,
)
from se_bibliography.generation import artifact_token, generate
from se_bibliography.models import Corpus, Record


def corpus() -> Corpus:
    """Return a corpus whose prefixes are unknown to the toolkit."""
    return Corpus(
        (
            Record(
                "a",
                "article",
                "A",
                2000,
                ("A",),
                ("alpha:x", "beta:p", "gamma:u"),
                "One",
                doi="10.1/a",
            ),
            Record(
                "b",
                "article",
                "B",
                2010,
                ("B",),
                ("alpha:x", "beta:q"),
                "Two",
                url="https://example.org/b",
            ),
            Record("c", "misc", "C", None, (), ("alpha:y",), "Two"),
        ),
        "sample.bib",
        "b" * 64,
    )


def test_prefix_coverage() -> None:
    result = prefix_coverage(corpus().records)

    assert set(result) == {"alpha", "beta", "gamma"}
    assert result["alpha"]["labels"] == 2
    assert result["alpha"]["records"] == 3
    assert result["alpha"]["single_record_label_list"] == ["alpha:y"]
    assert result["beta"]["single_record_labels"] == 2


def test_pair_coverage() -> None:
    result = pair_coverage(corpus().records)

    assert result["alpha × beta"] == {
        "possible_pairs": 4,
        "observed_pairs": 2,
        "unobserved_pairs": 2,
        "observed_share": 0.5,
    }
    assert set(result) == {"alpha × beta", "alpha × gamma", "beta × gamma"}


def test_section_and_metadata_coverage() -> None:
    records = corpus().records

    assert section_coverage(records)["Two"] == {
        "records": 2,
        "alpha": 2,
        "beta": 1,
        "gamma": 0,
    }
    metadata = metadata_coverage(records)
    assert metadata["missing_doi"] == ["b", "c"]
    assert metadata["missing_doi_and_url"] == ["c"]
    assert metadata["missing_year"] == ["c"]


def test_each_prefix_networks(tmp_path: Path) -> None:
    generate(corpus(), tmp_path, "networks", each_prefix=True)

    for item in ("alpha", "beta", "gamma"):
        assert (
            tmp_path
            / f"explore-keywords-vosviewer-prefix-{artifact_token(item)}"
            / "index.md"
        ).is_file()

    for left, right in (("alpha", "beta"), ("alpha", "gamma"), ("beta", "gamma")):
        stem = (
            f"keywords-vosviewer-cross-{artifact_token(left)}-{artifact_token(right)}"
        )
        assert (tmp_path / f"explore-{stem}" / "index.md").is_file()

    index = (tmp_path / "explore-keyword-networks" / "index.md").read_text(
        encoding="utf-8"
    )
    assert "alpha × beta" in index
    assert (
        f"../explore-keywords-vosviewer-prefix-{artifact_token('gamma')}/index.md"
        in index
    )


def test_build_includes_coverage_and_discovered_networks(tmp_path: Path) -> None:
    generate(corpus(), tmp_path, "build")

    data = json.loads(
        (tmp_path / "assets/data/references-coverage.json").read_text(encoding="utf-8")
    )
    assert data["prefixes"]["alpha"]["labels"] == 2
    assert (tmp_path / "explore-coverage" / "index.md").is_file()
    assert (tmp_path / "explore-keyword-networks" / "index.md").is_file()


def test_each_prefix_rejects_explicit_prefix(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        generate(corpus(), tmp_path, "networks", prefix="alpha", each_prefix=True)
    with pytest.raises(ValueError):
        generate(corpus(), tmp_path, "coverage", each_prefix=True)


def test_cli_each_prefix(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from se_bibliography import cli

    monkeypatch.setattr(cli, "read_bibtex", lambda path, commit: corpus())

    assert (
        cli.main(
            [
                "networks",
                "--each-prefix",
                "--input",
                "x.bib",
                "--output-dir",
                str(tmp_path),
            ]
        )
        == 0
    )
    assert (tmp_path / "explore-keyword-networks" / "index.md").is_file()
    assert (
        cli.main(["coverage", "--input", "x.bib", "--output-dir", str(tmp_path)]) == 0
    )
    assert (tmp_path / "explore-coverage" / "index.md").is_file()
