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

Each reference belongs to one bibliography section.
The chart shows the proportion of all references assigned to each section.

<iframe
  src="assets/html/references-sections-pie.html"
  title="References by Bibliography Section"
  height="530"
  loading="lazy"
  style="width: 100%; border: 0;">
</iframe>

[Open interactive chart](assets/html/references-sections-pie.html)

### Keyword Relationships

Explore relationships among supplied keyword labels.
Links represent co-occurrence within references.

<iframe
  src="https://app.vosviewer.com/?json=https%3A%2F%2Fstructural-explainability.github.io%2Fse-bibliography%2Fassets%2Fdata%2Fkeywords-vosviewer.json&amp;simple_ui=true"
  title="Keyword Relationships"
  height="600"
  loading="lazy"
  allowfullscreen
  style="width: 100%; border: 0;">
</iframe>

<details markdown="1">
<summary>Explore All Analytical Views</summary>

| View                                                               | Illuminates                                      |
| ------------------------------------------------------------------ | ------------------------------------------------ |
| [Overview](overview.md)                                            | Corpus characteristics and linked references     |
| [Research Areas](explore-sections/index.md)                        | Organization and distribution of knowledge       |
| [Publication Timeline](explore-timeline-plotly/index.md)           | Historical development                           |
| [Authors](explore-authors/index.md)                                | Authorship patterns                              |
| [Keywords](explore-keywords/index.md)                              | Recurring concepts and terminology               |
| [Author Network](explore-authors-vosviewer/index.md)               | Scholarly collaboration                          |
| [Keyword Network](explore-keywords-vosviewer/index.md)             | Conceptual relationships                         |
| [Keyword Dimensions](explore-keyword-dimensions/index.md)          | Associations across supplied metadata dimensions |
| [Keyword Networks by Dimension](explore-keyword-networks/index.md) | Networks for each discovered prefix and pair     |
| [Coverage](explore-coverage/index.md)                              | Observed dimensions, pairs and metadata          |

</details>

## Quick Start

Install [uv](https://docs.astral.sh/uv/getting-started/installation/).

From a repository root:

```shell
uvx se-bibliography init    # starter files in bibliography/ (skip if you have a .bib)
uvx se-bibliography         # dry run: what it found and where views go
uvx se-bibliography build   # generate the views
```

Without `--input`, the bibliography is found in this order:
`bibliography/references-curated.bib`, the only `.bib` in
`bibliography/`, `references-curated.bib`, then `references.bib`.
Views go under `docs/en/` if it exists, otherwise `docs/`.

To specify an alternative bibliography and output directory:

```shell
uvx se-bibliography build --input references.bib --output-dir docs
```

The source bibliography remains unchanged.

## Command-Line Interface

Each analytical capability can be executed independently.

| Command      | Purpose                                              |
| ------------ | ---------------------------------------------------- |
| `validate`   | Check bibliography structure                         |
| `summary`    | Generate corpus overview and linked references       |
| `sections`   | Analyze research area distributions                  |
| `timeline`   | Analyze historical publication patterns              |
| `authors`    | Analyze authorship                                   |
| `keywords`   | Analyze keywords                                     |
| `networks`   | Generate relationship networks                       |
| `export`     | Generate reusable datasets                           |
| `build`      | Generate all analytical views                        |
| `dimensions` | Explore keyword dimensions and relationship matrices |
| `check`      | Validate, build, check links and build the site      |
| `init`       | Write starter files for a new bibliography           |

For available options:

```shell
uvx se-bibliography --help
```

## Explore Keyword Dimensions

Keyword prefixes identify supplied dimensions of bibliographic metadata.

For example, a bibliography may use `domain:`, `method:`,
`topic:`, `tool:` and `type:`.

The toolkit discovers these dimensions automatically.

```shell
uvx se-bibliography dimensions
```

The generated views include:

- Keyword distributions within each dimension.
- Cross-dimensional relationship heatmaps.
- Associations between keywords, research areas and publication years.

Each matrix cell counts records containing the corresponding
labels.

## Explore Relationship Networks

Generate a network for every discovered keyword dimension
and every pair of dimensions:

```shell
uvx se-bibliography networks --each-prefix
```

Prefixes are discovered from the bibliography,
so the same command works for any keyword vocabulary.

Select one dimension or one pair for ad hoc exploration:

```shell
uvx se-bibliography networks --prefix <prefix>
uvx se-bibliography networks --cross-prefix <left> <right>
```

Require multiple supporting records:

```shell
uvx se-bibliography networks --min-occurrence 2 --min-cooccurrence 2
```

Filtered networks are generated independently of the complete
network.

The original bibliography and unfiltered network remain unchanged.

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
