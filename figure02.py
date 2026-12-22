"""Lay out the native ANSYS mesh view and a text-free magnified detail."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Rectangle
from PIL import Image, ImageChops


def render_mesh(source: Path, output: Path):
    with Image.open(source) as image:
        viewport = image.convert("RGB")
    bounds = ImageChops.difference(viewport, Image.new("RGB", viewport.size, "white")).getbbox()
    if bounds is None:
        raise ValueError("Empty ANSYS mesh viewport")
    x0, y0, x1, y1 = bounds
    width, height = viewport.size

    # Match the geometry figure's view scale, with a small detail in the margin.
    half = (x1 - x0) / (2 * 0.65)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fig = plt.figure(figsize=(6, 4.5), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), frameon=False)
    ax.imshow(viewport, extent=(0, width, height, 0), interpolation="antialiased")
    ax.set(
        xlim=(cx - 0.93*half, cx + 1.07*half),
        ylim=(cy + 0.80*half, cy - 0.70*half),
    )
    ax.set_axis_off()

    detail = (2110, 1735, 2300, 1900)
    xa, ya, xb, yb = detail
    color = "#25384a"
    outline = Rectangle((xa, ya), xb-xa, yb-ya, fill=False, lw=0.85, ec=color)
    ax.add_patch(outline)
    inset_width = 0.215
    inset_height = inset_width * 4/3 * (yb-ya)/(xb-xa)
    inset = fig.add_axes((0.752, 0.048, inset_width, inset_height))
    inset.imshow(viewport.crop(detail), interpolation="none")
    inset.set(xticks=[], yticks=[])
    for spine in inset.spines.values():
        spine.set_visible(True)
        spine.set_color(color)
        spine.set_linewidth(0.85)
    fig.add_artist(ConnectionPatch(
        (xb, yb), (0, 1), "data", "axes fraction", axesA=ax, axesB=inset,
        color=color, lw=0.72, zorder=2,
    ))

    target = output / "vector"
    target.mkdir(parents=True, exist_ok=True)
    name = "02_finite_element_mesh"
    fig.savefig(output / f"{name}.png", dpi=600, facecolor="white")
    fig.savefig(target / f"{name}.pdf", facecolor="white")
    fig.savefig(target / f"{name}.svg", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render_mesh(args.source, args.output)

