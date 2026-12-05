# SE Bibliography

> Illuminate the structure of scholarly literature.

[![PyPI](https://img.shields.io/pypi/v/se-bibliography?logo=pypi)](https://pypi.org/project/se-bibliography/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/structural-explainability/se-bibliography)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/structural-explainability/se-bibliography/blob/main/LICENSE)

A reusable Python command-line toolkit for structural exploration,
analysis, visualization and publication of scholarly bibliography
collections.

Transform a curated bibliography into an inviting, interactive
resource for research, education and discovery.

## Explore a Bibliography

The following views demonstrate the analytical capabilities
of `se-bibliography` using a sample bibliography.

| View                                               | Illuminates                                  |
| -------------------------------------------------- | -------------------------------------------- |
| [Overview](overview.md)                            | Corpus characteristics and linked references |
| [Research Areas](explore-sections.md)              | Organization and distribution of knowledge   |
| [Publication Timeline](explore-timeline-plotly.md) | Historical development                       |
| [Authors](explore-authors.md)                      | Authorship patterns                          |
| [Keywords](explore-keywords.md)                    | Recurring concepts and terminology           |
| [Author Network](explore-authors-vosviewer.md)     | Scholarly collaboration                      |
| [Keyword Network](explore-keywords-vosviewer.md)   | Conceptual relationships                     |

![Bibliography overview](assets/images/references-summary-bar.svg)

## Quick Start

Install [uv](https://docs.astral.sh/uv/getting-started/installation/).

From a repository containing a `references-curated.bib` file,
run:

```shell
uvx se-bibliography build
```

To specify an alternative bibliography and output directory:

```shell
uvx se-bibliography build --input references.bib --output-dir docs
```

The source bibliography remains unchanged.

## Command-Line Interface

Each analytical capability can be executed independently.

| Command    | Purpose                                        |
| ---------- | ---------------------------------------------- |
| `validate` | Check bibliography structure                   |
| `summary`  | Generate corpus overview and linked references |
| `sections` | Analyze research area distributions            |
| `timeline` | Analyze historical publication patterns        |
| `authors`  | Analyze authorship                             |
| `keywords` | Analyze keywords                               |
| `networks` | Generate relationship networks                 |
| `export`   | Generate reusable datasets                     |
| `build`    | Generate all analytical views                  |

For available options:

```shell
uvx se-bibliography --help
```

## Reuse the Data

Generated artifacts support human exploration and
computational analysis.

- Markdown, SVG and interactive HTML for documentation.
- CSV and JSON for independent computational analysis.
- Network datasets for externally hosted visualization tools.

Each generated analytical dataset includes or is accompanied
by provenance identifying its source bibliography.

## Design Principles

- Discover before designing.
- Adopt before inventing.
- Extend where necessary.
- Attribute throughout.

The toolkit separates bibliographic observations, analytical
transformations, visual representations and interpretations.

The source knowledge remains independent of the tools
used to explore it.

## Applications

SE Bibliography supports:

- Scholarly literature collections and research surveys.
- Professional data analytics education and experimentation.
- Structural exploration of knowledge across disciplines.

## Related Projects

- [Structural Explainability](https://github.com/structural-explainability)
- [Mathematical Operations Bibliography](https://github.com/structural-explainability/se-bibliography-math-ops)

## Project Information

- [API Reference](api.md)
- [Source Repository](https://github.com/structural-explainability/se-bibliography)
- [Changelog](https://github.com/structural-explainability/se-bibliography/blob/main/CHANGELOG.md)
- [Citation](https://github.com/structural-explainability/se-bibliography/blob/main/CITATION.cff)
- [PyPI](https://pypi.org/project/se-bibliography/)
- [MIT License](https://github.com/structural-explainability/se-bibliography/blob/main/LICENSE)
