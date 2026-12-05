from pathlib import Path

from se_bibliography.readers.bibtex import read_bibtex


def test_editor_metadata(tmp_path: Path) -> None:
    path = tmp_path / "editors.bib"

    path.write_text(
        """
@book{editoronly,
  title = {An Edited Collection},
  editor = {Smith, Alex and Jones, Morgan},
  year = {2026}
}
@book{both,
  title = {An Authored Collection},
  author = {Lee, Taylor},
  editor = {Smith, Alex},
  year = {2026}
}
""",
        encoding="utf-8",
    )

    corpus = read_bibtex(path)
    editor_only, both = corpus.records

    assert editor_only.authors == ()
    assert len(editor_only.editors) == 2
    assert len(both.authors) == 1
    assert len(both.editors) == 1
