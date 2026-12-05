"""Observed co-occurrence and co-authorship by supplied labels."""

from itertools import combinations
from typing import Literal

import networkx as nx

from se_bibliography.models import Record


def cooccurrence(
    records: tuple[Record, ...], field: Literal["authors", "keywords"]
) -> nx.Graph:
    """Build a co-occurrence network for the specified field from the given records."""
    graph = nx.Graph()
    for record in records:
        labels = sorted(set(record.authors if field == "authors" else record.keywords))
        for label in labels:
            if label not in graph:
                graph.add_node(label, documents=0)
            graph.nodes[label]["documents"] += 1
        for left, right in combinations(labels, 2):
            if not graph.has_edge(left, right):
                graph.add_edge(left, right, weight=0)
            graph[left][right]["weight"] += 1
    return graph
