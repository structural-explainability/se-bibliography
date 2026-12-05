"""Produce VOSviewer Online's network JSON representation."""

import networkx as nx


def vosviewer_data(graph: nx.Graph) -> dict:
    """Convert a NetworkX graph to VOSviewer Online's network JSON format."""
    ids = {label: i for i, label in enumerate(sorted(graph.nodes), 1)}
    return {
        "network": {
            "items": [
                {
                    "id": i,
                    "label": label,
                    "weights": {"Documents": graph.nodes[label]["documents"]},
                }
                for label, i in ids.items()
            ],
            "links": [
                {"source_id": ids[a], "target_id": ids[b], "strength": values["weight"]}
                for a, b, values in sorted(graph.edges(data=True))
            ],
        }
    }
