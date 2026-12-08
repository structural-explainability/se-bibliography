"""Standalone accessible SVGs for README files and static sites."""

from pathlib import Path
import textwrap
from xml.etree import ElementTree as ET


def bar_chart(
    path: Path,
    title: str,
    counts: dict[str, int],
    *,
    colorful: bool = False,
) -> None:
    """Render a bar chart as an accessible SVG."""
    width = 1000
    rows = [(textwrap.wrap(label, width=62) or [""], n) for label, n in counts.items()]
    height = 65 + sum(32 + 19 * len(lines) for lines, _ in rows) + 15
    root = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "viewBox": f"0 0 {width} {height}",
            "role": "img",
            "aria-labelledby": "title desc",
        },
    )
    ET.SubElement(root, "title", id="title").text = title
    ET.SubElement(root, "desc", id="desc").text = (
        "; ".join(f"{k}: {v}" for k, v in counts.items()) or "No data"
    )
    ET.SubElement(
        root, "rect", width=str(width), height=str(height), rx="12", fill="#ffffff"
    )

    def label(
        x: int, y: int, value: str, size: int = 19, weight: str = "normal"
    ) -> None:
        ET.SubElement(
            root,
            "text",
            x=str(x),
            y=str(y),
            fill="#233247",
            **{
                "font-family": "system-ui, sans-serif",
                "font-size": str(size),
                "font-weight": weight,
            },
        ).text = value

    label(24, 38, title, 25, "600")
    maximum = max(counts.values(), default=0) or 1
    y = 66
    palette = (
        "#447bb0",
        "#168779",
        "#8b70c5",
        "#d18e42",
        "#bf687e",
        "#64748b",
        "#369bc0",
        "#829b45",
        "#b87956",
    )

    for index, (lines, n) in enumerate(rows):
        color = palette[index % len(palette)] if colorful else "#447bb0"
        for line in lines:
            label(24, y, line)
            y += 19
        w = round(880 * n / maximum)
        ET.SubElement(
            root,
            "rect",
            x="24",
            y=str(y - 7),
            width="880",
            height="12",
            rx="5",
            fill="#e4e9f0",
        )
        if w:
            ET.SubElement(
                root,
                "rect",
                x="24",
                y=str(y - 7),
                width=str(w),
                height="12",
                rx="5",
                fill=color,
            )
        label(920, y + 4, str(n), 18, "600")
        y += 32
    path.parent.mkdir(parents=True, exist_ok=True)

    # REQ: encoding = "utf-8"
    # REQ: end with one newline (bytes are written as is)
    path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")
