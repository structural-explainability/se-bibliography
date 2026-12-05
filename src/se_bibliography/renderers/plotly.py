"""Interactive self-contained charts without a hosted Python server."""

from pathlib import Path
from typing import Literal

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
    fig.write_html(
        str(path), full_html=True, include_plotlyjs="cdn", config={"responsive": True}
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

    fig.write_html(
        str(path),
        full_html=True,
        include_plotlyjs="cdn",
        config={"responsive": True},
    )

    return height
