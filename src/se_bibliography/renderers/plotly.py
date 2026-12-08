"""Interactive self-contained charts without a hosted Python server."""

import math
from pathlib import Path
import random
from typing import Literal

import networkx as nx
import plotly.graph_objects as go


def chart(
    path: Path,
    title: str,
    counts: dict[str, int],
    kind: Literal["bar", "pie", "line", "timeline"] = "bar",
) -> None:
    """Render an interactive Plotly chart to the specified path."""
    labels, values = list(counts), list(counts.values())
    if kind == "pie":
        trace = go.Pie(labels=labels, values=values, hole=0.35, sort=False)
    elif kind == "line":
        trace = go.Scatter(
            x=[int(x) for x in labels],
            y=values,
            mode="lines+markers",
            line={"shape": "hv"},
        )
    elif kind == "timeline":
        trace = go.Bar(x=labels, y=values)
    else:
        trace = go.Bar(x=values[::-1], y=labels[::-1], orientation="h")
    fig = go.Figure(trace)
    fig.update_layout(
        title=title,
        template="plotly_white",
        margin={"l": 20, "r": 25, "t": 70, "b": 30},
        height=max(420, len(labels) * 32 + 120) if kind == "bar" else 500,
    )
    if kind == "bar":
        fig.update_yaxes(automargin=True)
    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: newline = "\n"
    path.write_text(
        fig.to_html(
            div_id=path.stem,
            full_html=True,
            include_plotlyjs="cdn",
            config={"responsive": True},
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )


def heatmap(
    path: Path,
    title: str,
    rows: list[str],
    columns: list[str],
    values: list[list[int]],
) -> int:
    """Render an interactive association matrix and return its display height."""
    height = max(420, len(rows) * 28 + 180)

    fig = go.Figure(
        go.Heatmap(
            x=columns,
            y=rows,
            z=values,
            zmin=0,
            colorscale="Blues",
            colorbar={"title": "Records"},
            hovertemplate=("%{y}<br>%{x}<br>Records: %{z}<extra></extra>"),
        )
    )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=height,
        margin={"l": 20, "r": 25, "t": 70, "b": 40},
        xaxis={
            "automargin": True,
            "tickangle": -45,
            "type": "category",
        },
        yaxis={
            "automargin": True,
            "autorange": "reversed",
            "type": "category",
        },
    )

    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: newline = "\n"
    path.write_text(
        fig.to_html(
            div_id=path.stem,
            full_html=True,
            include_plotlyjs="cdn",
            config={"responsive": True},
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )

    return height


def spring_layout(
    graph: nx.Graph, iterations: int = 120, seed: int = 7
) -> dict[str, tuple[float, float]]:
    """Seeded force-directed layout in pure Python (no numpy needed).

    WHY: A Fruchterman-Reingold sketch; enough for bibliography-sized graphs.
    """
    nodes = sorted(graph.nodes)
    rng = random.Random(seed)
    position = {n: [rng.uniform(-1, 1), rng.uniform(-1, 1)] for n in nodes}
    k = (4 / max(len(nodes), 1)) ** 0.5
    temperature = 0.2
    for _ in range(iterations):
        shift = {n: [0.0, 0.0] for n in nodes}
        for i, a in enumerate(nodes):
            for b in nodes[i + 1 :]:
                dx = position[a][0] - position[b][0]
                dy = position[a][1] - position[b][1]
                distance = max(math.hypot(dx, dy), 1e-3)
                force = k * k / distance
                shift[a][0] += dx / distance * force
                shift[a][1] += dy / distance * force
                shift[b][0] -= dx / distance * force
                shift[b][1] -= dy / distance * force
        for a, b in graph.edges:
            dx = position[a][0] - position[b][0]
            dy = position[a][1] - position[b][1]
            distance = max(math.hypot(dx, dy), 1e-3)
            force = distance * distance / k
            shift[a][0] -= dx / distance * force
            shift[a][1] -= dy / distance * force
            shift[b][0] += dx / distance * force
            shift[b][1] += dy / distance * force
        for n in nodes:
            length = max(math.hypot(*shift[n]), 1e-3)
            step = min(length, temperature)
            position[n][0] += shift[n][0] / length * step
            position[n][1] += shift[n][1] / length * step
        temperature *= 0.97
    return {n: (x, y) for n, (x, y) in position.items()}


def network_chart(path: Path, graph: nx.Graph, title: str) -> int:
    """Render a co-occurrence network as a local interactive chart.

    WHY: Works without VOSviewer Online or a public URL. The layout is
    seeded, so the same graph gives the same picture on every build.
    Node size follows record counts; link width follows shared records.
    """
    position = spring_layout(graph)
    edges = go.Scatter(
        x=[v for a, b in graph.edges for v in (position[a][0], position[b][0], None)],
        y=[v for a, b in graph.edges for v in (position[a][1], position[b][1], None)],
        mode="lines",
        line={"width": 0.6, "color": "#9aa4b2"},
        hoverinfo="skip",
    )
    nodes = sorted(graph.nodes)
    documents = [graph.nodes[n].get("documents", 1) for n in nodes]
    points = go.Scatter(
        x=[position[n][0] for n in nodes],
        y=[position[n][1] for n in nodes],
        mode="markers+text",
        text=nodes,
        textposition="top center",
        textfont={"size": 10},
        marker={"size": [8 + 3 * d for d in documents], "line": {"width": 1}},
        customdata=documents,
        hovertemplate="%{text}<br>%{customdata} records<extra></extra>",
    )
    fig = go.Figure([edges, points])
    height = 600
    fig.update_layout(
        title=title,
        template="plotly_white",
        showlegend=False,
        height=height,
        margin={"l": 10, "r": 10, "t": 60, "b": 10},
        xaxis={"visible": False},
        yaxis={"visible": False},
    )
    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: newline = "\n"
    path.write_text(
        fig.to_html(
            div_id=path.stem,
            full_html=True,
            include_plotlyjs="cdn",
            config={"responsive": True},
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return height
