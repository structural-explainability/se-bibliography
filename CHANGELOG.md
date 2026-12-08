# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

---

## [Unreleased]

---

## [0.7.0] - 2026-12-08

### Added

- strip any optional `===` before and any `===` after a section header
  in .bib files to work with `comment-section-outline` VS Code extension.
- Without `--input`, find the bibliography from the search order in the
  packaged `defaults.toml`: `bibliography/references-curated.bib`, the only
  `.bib` in `bibliography/`, `references-curated.bib`, then `references.bib`.
  Several matches are reported, never guessed.
- Without `--output-dir`, views go to the docs root (`docs/en/` if it
  exists, otherwise `docs/`, also from `defaults.toml`), in a
  `bibliography/` folder for inputs under `bibliography/`.
- Run without a command for a dry run: input found, output folder, records
  per section and the available commands. Nothing is written.
  `--json` prints the same as JSON.
- `init` writes starter files to `bibliography/`: a curated `.bib` with one
  section and one example record, and `references-keywords.md`. It never
  overwrites.
- Validation messages give `path:line: level: key: message` and end with a
  summary line (`validate: 0 errors, 2 warnings`).
- Warnings for keywords missing from `references-keywords.md` (when it sits
  next to the `.bib` file) and for records sharing a DOI, an arXiv
  identifier or a normalized title. `--strict` exits 3 on warnings.
- `--watch` rebuilds when the `.bib` or keyword file changes.
- `--offline` writes local interactive network views instead of embedding
  VOSviewer Online. Network pages without `--public-base-url` now get a
  local view too.
- `--version`, and a help epilog with the search order, docs roots and
  exit codes.
- README Quick Start at the top.

### Changed

- `build` and `check` first remove the files earlier builds generated
  (pages with the generated marker; `references-*`, `keywords-*` and
  `authors-*` assets), so views of removed sections or keywords no longer
  linger. Files without those marks are never touched.
- Records keep the BibTeX `eprint` field; record exports gain an `eprint`
  column.

### Fixed

- Generated files are written with LF line endings and one final newline
  on every platform (Windows wrote CRLF; CSV files used CRLF everywhere),
  so pre-commit hooks no longer rewrite them and stop commits.
- Interactive charts use a fixed element id from the file name, so
  rebuilding an unchanged bibliography gives byte-identical files.

---

## [0.6.0] - 2026-12-07

### Added

- `check` command for a local pre-push check: validate, build,
  verify relative links and embedded chart paths in the source tree,
  and build the documentation site when `zensical.toml` is present.
- `--skip-site` option to run `check` without the site build.
- Release procedure runs `check` before committing.
- Regression tests for relative link checking and the `check` command.

### Compatibility

- No changes to existing commands or generated outputs.
- External URLs are not requested; CI link checks still cover them.

---

## [0.5.0] - 2026-12-07

### Changed

- Generated explore pages are written as `explore-<name>/index.md`
  instead of `explore-<name>.md`.
  Published URLs are unchanged (`/explore-<name>/`).
- Relative asset, chart and page links resolve identically
  in the source `docs/` tree and the built site,
  so repository link checkers no longer report embedded chart paths as missing.
- `overview.md` remains at the documentation root for snippet inclusion.

### Fixed

- Embedded chart `<iframe>` paths reported as missing by repository link checks.

### Removed

- Flat `explore-*.md` pages from earlier versions are removed on regeneration
  when they carry the generated-file marker. Hand-written files are kept.

### Added

- Regression test that every relative link and iframe source
  in generated pages resolves from the page file.

---

## [0.4.0] - 2026-12-06

### Added

- `networks --each-prefix` generates within-prefix and cross-prefix
  networks for every discovered keyword prefix, with an index page.
- `coverage` command reporting labels and single-record labels per prefix,
  observed versus possible cross-prefix pairs, distinct labels per section,
  and records missing DOI, URL, annotation, keywords or year.
- `build` includes coverage and discovered prefix networks.
- Regression tests for discovered networks and coverage reporting.

### Changed

- Documentation examples no longer name specific keyword prefixes.

### Compatibility

- `--prefix` and `--cross-prefix` remain available for ad hoc exploration.
- Existing outputs and filenames are unchanged.

---

## [0.3.0] - 2026-12-06

### Added

- Embedded interactive VOSviewer author and keyword networks.
- Embedded within-prefix, cross-prefix and filtered network visualizations.
- Independently generated keyword network previews with provenance.
- Interactive bibliography section distribution on the toolkit home page.
- Optional categorical color palette for SVG bar charts.
- Regression tests for embedded network generation.

### Changed

- Visualization-first bibliography overviews.
- Prominent summary counts for references, sections and keyword labels.
- Color-coded bibliography section distributions.
- Collapsible detailed corpus measures and completeness information.
- Collapsible analytical view navigation on the toolkit home page.
- More precise terminology for bibliography section distributions.
- Expanded synthetic demonstration bibliography.

### Compatibility

- Existing CLI commands and analytical outputs remain supported.
- Existing network JSON exports and standalone VOSviewer links are retained.
- Independent generation commands remain independently executable.
- No additional dependencies or source bibliography changes required.

### Limitations

- Embedded VOSviewer networks require publicly accessible network data
  and access to VOSviewer Online.
- Local previews of embedded networks use published network data.
- Bibliography sections represent curator-assigned groupings,
  not authoritative classifications of scholarly knowledge.
- Keyword co-occurrence does not establish semantic equivalence,
  causation or intellectual influence.

---

## [0.2.0] - 2026-12-05

### Added

- Automatic discovery of arbitrary supplied keyword prefixes.
- Independent `dimensions` command for multidimensional exploration.
- Keyword distributions grouped by supplied metadata dimension.
- Interactive cross-prefix relationship heatmaps.
- Section-by-keyword and publication-year-by-keyword heatmaps.
- Complete JSON and tidy CSV relationship matrix exports.
- Individual keyword prefix selection using `--prefix`.
- Within-prefix and cross-prefix relationship networks.
- Configurable minimum occurrence and co-occurrence thresholds.
- Independent filenames and provenance for filtered network outputs.
- Editorial metadata acquisition and role-aware reference rendering.
- Editor-specific corpus summary measures.
- Embedded interactive Plotly charts in generated documentation.
- Regression tests for multidimensional analysis, editorial roles,
  network filtering, independent outputs and CLI options.

### Changed

- Normalized record exports include editorial metadata.
- Synthetic demonstration bibliography includes multiple keyword dimensions.
- Network descriptions identify applied evidence thresholds.
- Bibliography summary measures distinguish missing authors
  from missing authors and editors.

### Fixed

- Corrected the author-specific caveat on generated keyword pages.
- Corrected singular label wording in network descriptions.
- Replaced placeholder documentation site metadata.
- Improved direct presentation of interactive charts in documentation.

### Compatibility

- Existing CLI commands and default network outputs remain supported.
- Normalized CSV and JSON records include a new `editors` field.
- CSV consumers should read columns by header name.
- Complete and filtered network artifacts remain independently identifiable.
- Existing source bibliography files require no modification.

### Limitations

- Supplied keyword prefixes represent curator-provided metadata,
  not an independently established taxonomy.
- Relationship matrices count records containing both labels.
- Multiple labels within a record may contribute to multiple matrix cells.
- Displayed heatmaps may limit axis labels for readability.
  Complete observed relationships remain available in CSV and JSON.
- Association counts do not establish semantic equivalence,
  causal relationships or intellectual influence.

---

## [0.1.0] - 2026-12-05

### Added

- Initial open-source Python command-line toolkit for structural
  exploration, analysis and visualization of scholarly bibliographies.
- Structural Explainability repository declaration.
- Citation metadata and MIT license.
- BibTeX parsing, normalization and structural validation using Pybtex.
- Automatic recognition of bibliography section headings and
  explicit section keywords.
- Bibliographic corpus summaries and descriptive statistics.
- Linked reference collections and section overview tables.
- Research area distributions with bar and pie charts.
- Annual publication distributions and cumulative historical timelines.
- Author and keyword frequency analyses.
- Co-authorship and keyword co-occurrence networks.
- VOSviewer-compatible network datasets for hosted visualization.
- Static SVG charts for README files and documentation.
- Interactive Plotly HTML visualizations using CDN-hosted JavaScript
  to minimize generated file sizes.
- Machine-readable CSV and JSON exports.
- Source bibliography provenance in generated artifacts.
- Independent analysis and generation commands:
  `validate`, `summary`, `sections`, `timeline`, `authors`,
  `keywords`, `networks`, `export`, and `build`.
- Domain-independent analysis, rendering and export components.
- Synthetic demonstration bibliography and generated analytical views.
- Automated tests and Zensical documentation.
- GitHub Actions release infrastructure with PyPI Trusted Publishing,
  software bills of materials and distribution attestations.

### Design

- Source bibliographies remain unchanged.
- Analysis, rendering and publication are independently maintained.
- Generated artifacts support local use, GitHub Pages publication
  and externally hosted visualization services.
- Independent CLI commands support federated automation workflows.

### Limitations

- Bibliographic observations depend on the quality and coverage
  of the supplied metadata.
- Author labels do not establish unique author identities.
- Keyword co-occurrence does not establish semantic equivalence.
- Publication counts do not establish research quality or influence.
- Interactive Plotly charts require access to the Plotly CDN.
- Hosted VOSviewer exploration requires publicly accessible network data.

### Planned Capabilities

- Citation network analysis using documented citation relationships.
- Additional literature exploration integrations.
- Additional configurable analytical and visualization capabilities.

---

## Notes on Versioning and Releases

- We use **SemVer**:
  - **MAJOR** - breaking changes
  - **MINOR** - backward-compatible
  - **PATCH** - fixes, documentation, tooling
- Versions are driven by git tags.
- Push `vX.Y.Z` to start the release workflow.
- Documentation deploys to GitHub Pages on pushes to `main`
  and can also be deployed manually.
- Each GitHub Release includes four attached assets:
  - Python wheel (`.whl`)
  - Source distribution (`.tar.gz`)
  - SPDX SBOM (`sbom.spdx.json`)
  - CycloneDX SBOM (`sbom.cdx.json`)
- PyPI receives the wheel and source distribution through Trusted Publishing.
  The publishing action generates and uploads a PEP 740 attestation for each
  distribution file by default.

## Release Procedure (Required)

Follow these steps exactly when creating a new release.

### Task 1. Update release metadata (manual edits)

1. Update `CITATION.cff`: change `version` and `date-released`
2. Update `CHANGELOG.md`: move from unreleased, add entry, update links
3. Update `pyproject.toml`: update `[tool.hatch.version] fallback-version`

### Task 2. Validate

Recommended. Cleanup, update, validate,
lint Markdown (requires additional tooling),
update deps and check with zizmor.

```shell
uvx pup-clean@latest
uvx pup-clean@latest --delete

uv self update

uvx cffconvert --validate

uvx gha-tools@latest autoupdate --version-strategy=specific --pin=all --write .github/workflows
uvx zizmor@latest .github/ --fix
# 1 informational or suppressed are still okay
```

Required. First if using PowerShell, or individual commands.

```pwsh
./sit.ps1
```

Alternatively:

```shell
uv python install
uv lock --upgrade
uv sync
uv audit

# set up git hooks
uvx prek install --force
uvx prek update

# run git hooks
git add .
uvx prek run --all-files

# repeat if changes were made
git add .
uvx prek run --all-files

# run common chores
uv run ruff format .
uv run ruff check . --fix
uv run ty check
uv run python -m pytest
uv run python -m zensical build
```

Test generation of docs/ pages.

```shell
# generate example pages for docs/ and check them before pushing
uv run se-bibliography check --input examples/references-sample.bib --public-base-url https://structural-explainability.github.io/se-bibliography/

npx markdownlint-cli2 --fix
```

No further edits.
Run `./sit.ps1` last so it stages every change, including release metadata.

```pwsh
./sit.ps1
```

Final prep.

```shell
uv run python -c "import shutil; from pathlib import Path; shutil.rmtree(Path('dist'), ignore_errors=True)"

uv build
uvx twine check dist/*
```

### Task 3. Commit, push, tag

```shell
git add .
git commit -m "Prepare X.Y.Z"
git push -u origin main
```

Verify actions run on GitHub. After success:

```shell
git tag vX.Y.Z -m "X.Y.Z"
git push origin vX.Y.Z
```

## Only As Needed (delete a tag)

```shell
git tag -d vX.Y.Z
git push origin :refs/tags/vX.Y.Z
```

And delete the associated GitHub Release if available.

## Links

[Unreleased]: https://github.com/structural-explainability/se-bibliography/compare/v0.7.0...HEAD
[0.7.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.7.0
[0.6.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.6.0
[0.5.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.5.0
[0.4.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.4.0
[0.3.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.3.0
[0.2.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.2.0
[0.1.0]: https://github.com/structural-explainability/se-bibliography/releases/tag/v0.1.0

<!-- markdownlint-enable MD024 -->
