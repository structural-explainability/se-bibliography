"""Regression tests for the local pre-push check."""

from pathlib import Path

import pytest

from se_bibliography import cli
from se_bibliography.models import Corpus, Record
from se_bibliography.validation.links import (
    link_errors,
    markdown_files,
    relative_targets,
)


def corpus() -> Corpus:
    return Corpus(
        (
            Record(
                "a",
                "article",
                "A",
                2000,
                ("A",),
                ("alpha:x", "beta:y"),
                "One",
                url="https://example.org/a",
            ),
        ),
        "sample.bib",
        "c" * 64,
    )


def test_relative_targets_skip_external_anchor_and_code() -> None:
    lines = [
        "[a](page.md) [b](https://example.org) [c](#top) [d](mailto:x@y.z)",
        '<iframe src="../assets/x.html"></iframe> [e](<with space.md>)',
        "```",
        "[ignored](inside-code.md)",
        "```",
    ]
    text = "\n".join(lines)
    assert relative_targets(text) == [
        (1, "page.md"),
        (2, "with space.md"),
        (2, "../assets/x.html"),
    ]


def test_link_errors_report_missing_targets(tmp_path: Path) -> None:
    (tmp_path / "ok.md").write_text("x", encoding="utf-8")
    page = tmp_path / "page.md"
    page.write_text("[ok](ok.md#part) [bad](missing.md)\n", encoding="utf-8")

    assert link_errors([page]) == [f"{page.as_posix()}:1: missing missing.md"]


def test_markdown_files_include_docs_and_root(tmp_path: Path) -> None:
    docs = tmp_path / "docs" / "nested"
    docs.mkdir(parents=True)
    (docs / "index.md").write_text("x", encoding="utf-8")
    (tmp_path / "README.md").write_text("x", encoding="utf-8")

    names = {p.name for p in markdown_files(tmp_path / "docs", tmp_path)}
    assert names == {"index.md", "README.md"}


def test_check_passes_and_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "read_bibtex", lambda path, commit: corpus())

    assert cli.main(["check", "--input", "x.bib", "--output-dir", "docs"]) == 0
    out = capsys.readouterr().out
    assert "3/4 links" in out
    assert "4/4 site: skipped (no zensical.toml)" in out

    (tmp_path / "README.md").write_text("[gone](docs/gone.md)\n", encoding="utf-8")
    assert (
        cli.main(["check", "--input", "x.bib", "--output-dir", "docs", "--skip-site"])
        == 1
    )
    assert "missing docs/gone.md" in capsys.readouterr().err


def test_check_runs_site_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "read_bibtex", lambda path, commit: corpus())
    (tmp_path / "zensical.toml").write_text("", encoding="utf-8")
    calls: list[list[str]] = []

    class Result:
        returncode = 0

    def fake_run(command: list[str], check: bool) -> Result:
        calls.append(command)
        return Result()

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    assert cli.main(["check", "--input", "x.bib", "--output-dir", "docs"]) == 0
    assert calls == [["uv", "run", "python", "-m", "zensical", "build"]]

    Result.returncode = 1
    assert cli.main(["check", "--input", "x.bib", "--output-dir", "docs"]) == 1


def test_skip_site_requires_check() -> None:
    with pytest.raises(SystemExit):
        cli.main(["build", "--skip-site"])
