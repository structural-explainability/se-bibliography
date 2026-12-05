from pathlib import Path

from se_bibliography.readers.bibtex import read_bibtex


def test_read_bibtex(tmp_path: Path):
    path = tmp_path / "sample.bib"
    path.write_text(
        r"""% ========
% Foundations
% ========
@string{venue = "Example Journal"}
@article{a,
  title = {M{\'e}moire},
  author = {Case, Denise and Smith, Alex},
  journal = venue,
  year = {2026},
  keywords = {topic:example, topic:example}
}
""",
        encoding="utf-8",
    )
    corpus = read_bibtex(path)
    record = corpus.records[0]
    assert record.section == "Foundations"
    assert record.year == 2026
    assert len(record.authors) == 2
    assert record.keywords == ("topic:example",)
    assert "Mémoire" in record.title
