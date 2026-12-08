"""Tests for the default input search and the dry run."""

from pathlib import Path

import pytest

from se_bibliography import cli
from se_bibliography.locate import defaults, docs_root, locate

BIB = "% ========\n% === First ===\n% ========\n@article{a, title={A}, year={2000}}\n"


def test_packaged_order_ends_with_root_references() -> None:
    order = [e["input"] for e in defaults()["search"]]
    assert order[0] == "bibliography/references-curated.bib"
    assert order[-1] == "references.bib"


def test_curated_in_bibliography_wins(tmp_path: Path) -> None:
    (tmp_path / "docs/en").mkdir(parents=True)
    (tmp_path / "bibliography").mkdir()
    (tmp_path / "bibliography/references-curated.bib").write_text(BIB, "utf-8")
    (tmp_path / "bibliography/references-contributed.bib").write_text(BIB, "utf-8")
    (tmp_path / "references.bib").write_text(BIB, "utf-8")
    found = locate(tmp_path)
    assert found.input.as_posix() == "bibliography/references-curated.bib"
    assert found.output_dir.as_posix() == "docs/en/bibliography"


def test_docs_root_prefers_docs_en(tmp_path: Path) -> None:
    candidates = defaults()["output"]["docs"]
    assert docs_root(tmp_path, candidates).as_posix() == "docs"
    (tmp_path / "docs").mkdir()
    assert docs_root(tmp_path, candidates).as_posix() == "docs"
    (tmp_path / "docs/en").mkdir()
    assert docs_root(tmp_path, candidates).as_posix() == "docs/en"


def test_bibliography_folder_with_only_docs(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "bibliography").mkdir()
    (tmp_path / "bibliography/references-curated.bib").write_text(BIB, "utf-8")
    assert locate(tmp_path).output_dir.as_posix() == "docs/bibliography"


def test_root_bib_with_docs_en(tmp_path: Path) -> None:
    (tmp_path / "docs/en").mkdir(parents=True)
    (tmp_path / "references.bib").write_text(BIB, "utf-8")
    assert locate(tmp_path).output_dir.as_posix() == "docs/en"


def test_single_bib_in_bibliography(tmp_path: Path) -> None:
    (tmp_path / "bibliography").mkdir()
    (tmp_path / "bibliography/mine.bib").write_text(BIB, "utf-8")
    assert locate(tmp_path).input.as_posix() == "bibliography/mine.bib"


def test_several_matches_are_reported_not_guessed(tmp_path: Path) -> None:
    (tmp_path / "bibliography").mkdir()
    (tmp_path / "bibliography/a.bib").write_text(BIB, "utf-8")
    (tmp_path / "bibliography/b.bib").write_text(BIB, "utf-8")
    with pytest.raises(ValueError, match="matches 2 files"):
        locate(tmp_path)


def test_root_references_is_last(tmp_path: Path) -> None:
    (tmp_path / "references.bib").write_text(BIB, "utf-8")
    found = locate(tmp_path)
    assert (found.input.as_posix(), found.output_dir.as_posix()) == (
        "references.bib",
        "docs",
    )


def test_nothing_found(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no bibliography found"):
        locate(tmp_path)


def test_bare_run_is_a_dry_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "references.bib").write_text(BIB, "utf-8")
    assert cli.main([]) == 0
    out = capsys.readouterr().out
    assert "input:    references.bib (from references.bib)" in out
    assert "First" in out and "=== First" not in out
    assert not (tmp_path / "docs").exists()
