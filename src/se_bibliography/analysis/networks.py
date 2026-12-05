"""Observed co-occurrence and co-authorship by supplied labels."""

from itertools import combinations
from typing import Literal

import networkx as nx

from se_bibliography.analysis.dimensions import keyword_prefix
from se_bibliography.models import Record


def cooccurrence(
    records: tuple[Record, ...],
    field: Literal["authors", "keywords"],
    *,
    prefix: str | None = None,
    cross_prefix: tuple[str, str] | None = None,
    min_occurrence: int = 1,
    min_cooccurrence: int = 1,
) -> nx.Graph:
    """Build a graph and filter by observed record counts."""
    if min_occurrence < 1 or min_cooccurrence < 1:
        raise ValueError("Network thresholds must be positive")

    if prefix is not None and cross_prefix is not None:
        raise ValueError("Choose a prefix or a cross-prefix pair, not both")

    if field == "authors" and (prefix is not None or cross_prefix is not None):
        raise ValueError("Keyword prefixes require a keyword network")

    if cross_prefix is not None and cross_prefix[0] == cross_prefix[1]:
        raise ValueError("Expected two different keyword prefixes")

    graph = nx.Graph()

    for record in records:
        labels = sorted(set(record.authors if field == "authors" else record.keywords))

        if prefix is not None:
            labels = [k for k in labels if keyword_prefix(k) == prefix]
        elif cross_prefix is not None:
            labels = [k for k in labels if keyword_prefix(k) in cross_prefix]

        for label in labels:
            if label not in graph:
                graph.add_node(label, documents=0)

            graph.nodes[label]["documents"] += 1

        for left, right in combinations(labels, 2):
            if cross_prefix is not None and keyword_prefix(left) == keyword_prefix(
                right
            ):
                continue

            if not graph.has_edge(left, right):
                graph.add_edge(left, right, weight=0)

            graph[left][right]["weight"] += 1

    graph.remove_nodes_from(
        [
            label
            for label, values in graph.nodes(data=True)
            if values["documents"] < min_occurrence
        ]
    )

    graph.remove_edges_from(
        [
            (a, b)
            for a, b, values in graph.edges(data=True)
            if values["weight"] < min_cooccurrence
        ]
    )

    return graph
