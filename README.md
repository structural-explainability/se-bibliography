# se-bibliography

<!--
REQ: This README is shown on PyPI; use full URLs, never relative links.
REQ: Python and license badges read from PyPI (shields.io pypi/pyversions, pypi/l).
REQ: Badge only workflows with their own triggers; a workflow that runs
     only through workflow_call shows "no status".
-->

[![PyPI](https://img.shields.io/pypi/v/se-bibliography?logo=pypi&label=pypi)](https://pypi.org/project/se-bibliography/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://structural-explainability.github.io/se-bibliography/)
[![Python](https://img.shields.io/python/required-version-toml?tomlFilePath=https://raw.githubusercontent.com/structural-explainability/se-bibliography/main/pyproject.toml&logo=python)](https://github.com/structural-explainability/se-bibliography/blob/main/pyproject.toml)
![uv](https://img.shields.io/badge/uv-managed-DE5FE9)
[![License](https://img.shields.io/pypi/l/se-bibliography?color=blue)](https://github.com/structural-explainability/se-bibliography/blob/main/LICENSE)

[![CI](https://github.com/structural-explainability/se-bibliography/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-bibliography/actions/workflows/ci-python-zensical.yml)
[![Docs](https://github.com/structural-explainability/se-bibliography/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-bibliography/actions/workflows/deploy-zensical.yml)
[![Links](https://github.com/structural-explainability/se-bibliography/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-bibliography/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/structural-explainability/se-bibliography/security)

> A reusable Python command-line toolkit for structural exploration,
> analysis, visualization and publication of bibliography collections.

Helps visualize a bibliography to support research and discovery.

## Quick Start

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then,
from a repository root:

```shell
uvx se-bibliography init    # starter files in bibliography/ (skip if you have a .bib)
uvx se-bibliography         # dry run: what it found and where views go
uvx se-bibliography build   # generate the views
```

## Overview

Bibliographies are collections of references.

They contain evidence of intellectual development, historical
relationships, disciplinary connections and recurring concepts.

`se-bibliography` illuminates various structures through
complementary analytical visualizations.

A BibTeX corpus can provide:

- Linked reference collections, descriptive statistics and analytical tables.
- Historical timelines, distribution charts and relationship networks.
- Interactive literature exploration and machine-readable data exports.

## Design Principles

The source bibliography stays independent of analysis and visualization tools.

## Analytical Views

| View       | Illuminates                                           |
| ---------- | ----------------------------------------------------- |
| Summary    | Overall corpus characteristics and coverage           |
| Sections   | Distribution across research areas                    |
| Timeline   | Historical development and publication activity       |
| Authors    | Authorship patterns and collaboration                 |
| Keywords   | Concepts, terminology and recurring topics            |
| Networks   | Relationships supported by bibliographic evidence     |
| References | Accessible, linked scholarly reference collections    |
| Dimensions | Associations across bibliographic metadata dimensions |
| Coverage   | Observed dimensions, pairs, sections and metadata     |

## Output Formats

- Markdown, SVG and interactive HTML for documentation and exploration.
- CSV and JSON for computational analysis and independent reuse.
- Compatible data formats for established external visualization tools.

Generated artifacts can be incorporated into README files,
documentation sites and other analytical applications.

## Integrations

The toolkit complements established software and services
for bibliography management, literature exploration
and visualization.

| Tool                                            | Capability                             |
| ----------------------------------------------- | -------------------------------------- |
| [BibBase](https://bibbase.org/)                 | Hosted bibliography exploration        |
| [JabRef](https://www.jabref.org/)               | Bibliography management and validation |
| [LitStudy](https://github.com/NLeSC/litstudy)   | Computational literature analysis      |
| [NetworkX](https://networkx.org/)               | Graph and network analysis             |
| [Plotly](https://plotly.com/python/)            | Interactive visualization              |
| [Pybtex](https://pybtex.org/)                   | Bibliographic data processing          |
| [SurVis](https://github.com/fabian-beck/survis) | Interactive literature browsing        |
| [VOSviewer Online](https://app.vosviewer.com/)  | Interactive bibliometric networks      |
| [Zensical](https://zensical.org/)               | Documentation and publication          |

## Prerequisites

Install [uv](https://docs.astral.sh/uv/getting-started/installation/).

`uv` allows execution of `se-bibliography` in an isolated
environment without manually managing Python virtual
environments or global packages.

### macOS and Linux

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows (PowerShell)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

The toolkit requires Python 3.15 or later.
`uv` can download a compatible Python runtime when needed.

## Command-Line Reference

The command interface supports independently
executable analytical and generation capabilities.

Run it from a repository root without a command for a dry run:
it shows the bibliography it found, where views would go, records per
section and the available commands, and writes nothing.

```shell
uvx se-bibliography
```

Without `--input`, the first match in the packaged
[defaults.toml][defaults-toml] is used:

[defaults-toml]: https://github.com/structural-explainability/se-bibliography/blob/main/src/se_bibliography/defaults.toml

1. `bibliography/references-curated.bib`
2. the only `.bib` file in `bibliography/`
3. `references-curated.bib`
4. `references.bib`

Without `--output-dir`, views go to the docs root: `docs/en/` if it
exists, otherwise `docs/`. Inputs under `bibliography/` get a
`bibliography/` folder there (for example `docs/en/bibliography/`);
root inputs use the docs root itself. `--input` and `--output-dir`
override both.

```shell
uvx se-bibliography validate
uvx se-bibliography summary
uvx se-bibliography sections
uvx se-bibliography timeline
uvx se-bibliography authors
uvx se-bibliography keywords
uvx se-bibliography dimensions
uvx se-bibliography networks
uvx se-bibliography coverage
uvx se-bibliography export
uvx se-bibliography build
uvx se-bibliography check
uvx se-bibliography init
```

Each command can be executed locally or through a GitHub Actions workflow.

The `build` command generates configured analytical views. It first
removes the pages and assets earlier builds generated (pages that start
with the generated marker; assets named `references-*`, `keywords-*` or
`authors-*`), so views of a removed section or keyword do not linger.
Files you wrote yourself are never touched.

The `init` command writes `bibliography/references-curated.bib` (one
section and one example record) and `bibliography/references-keywords.md`.
It never overwrites an existing file.

Useful options:

| Option          | Effect                                                          |
| --------------- | --------------------------------------------------------------- |
| `--offline`     | Local network views instead of embedded VOSviewer Online        |
| `--watch`       | Rebuild whenever the `.bib` or keyword file changes             |
| `--strict`      | Exit 3 when there are warnings but no errors                    |
| `--json`        | With no command (dry run), print the result as JSON             |
| `--version`     | Print the installed version                                     |

Network views without `--public-base-url`, or with `--offline`, are
local interactive charts; with a public base URL, a VOSviewer Online
link is still given.

## Validation

Every command validates first. Messages name the file and line,
so editors can open them with a click:

```text
bibliography/references-curated.bib:212: warning: smith2020x: keyword not in references-keywords.md: topic:typo
validate: 0 errors, 1 warning
```

- **Errors:** duplicate citation key, missing title.
- **Warnings:** a keyword missing from `references-keywords.md` (checked
  when that file sits next to the `.bib` file; keywords are read from
  backticks), and records sharing a DOI, an arXiv identifier or a title
  (compared without case, spacing or punctuation).

Exit codes: 0 ok, 1 errors, 2 usage, 3 warnings with `--strict`.

## Check Before Pushing

The `check` command finds locally, in seconds, the problems
that CI would otherwise find after a push.

```shell
uvx se-bibliography check --public-base-url https://<org>.github.io/<repo>/
```

It runs four steps and stops at the first failure:

1. Validate the bibliography.
2. Build all analytical views into the output folder, removing stale ones.
3. Check that every relative link and embedded chart path
   resolves in the source tree, as repository link checkers read it.
4. Build the documentation site with `uv run python -m zensical build`
   when `zensical.toml` is present (skip with `--skip-site`).

External URLs are not requested, so the check works offline.

## Multidimensional Exploration

Supplied keyword prefixes are discovered automatically.

```shell
uvx se-bibliography dimensions
uvx se-bibliography networks --each-prefix
uvx se-bibliography networks --each-prefix --min-cooccurrence 2
uvx se-bibliography coverage
```

`--each-prefix` generates one network per discovered prefix
and one per pair of prefixes, with an index page.
Repositories and workflows never name their own prefixes.

For ad hoc exploration, `--prefix <prefix>` and
`--cross-prefix <left> <right>` select a single dimension or pair.

Keyword dimensions support frequency distributions,
cross-dimensional heatmaps, and associations with
bibliography sections and publication years.

Filtered network outputs remain independent of the complete
network.

No predefined keyword taxonomy is required.

## Automation

Bibliography repositories can configure
analyses and visualizations for their collections.

Generated data and visualizations can be published through
GitHub Pages and incorporated into documentation websites.

Externally hosted visualization tools can consume published
datasets without requiring local installation or maintenance
of the visualization engine.

## Structural Explainability

The toolkit supports Structural Explainability by illuminating
the organization and relationships in academic literature.

Bibliographic observations, analytical transformations and
interpretations are distinguished.

Publication counts, keyword associations and network relationships
do not establish research quality, mathematical correctness,
or intellectual influence.

## Related Projects

- [Structural Explainability](https://github.com/structural-explainability)
- [Mathematical Operations Bibliography](https://github.com/structural-explainability/se-bibliography-math-ops)

## Project Status

Active development.

---

## Annotations

[.annotations/annotations.md](https://github.com/structural-explainability/se-bibliography/blob/main/.annotations/annotations.md)

## Citation

[CITATION.cff](https://github.com/structural-explainability/se-bibliography/blob/main/CITATION.cff)

## Documentation

[Documentation](https://structural-explainability.github.io/se-bibliography)

## License

[MIT](https://github.com/structural-explainability/se-bibliography/blob/main/LICENSE)

## Releases

- [GitHub Releases](https://github.com/structural-explainability/se-bibliography/releases)
  (includes `.whl`, `.tar.gz`, `sbom.spdx.json`, and `sbom.cdx.json`)
- [PyPI](https://pypi.org/project/se-bibliography/)
