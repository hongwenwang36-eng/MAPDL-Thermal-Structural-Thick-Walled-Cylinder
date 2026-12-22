"""Add the thermal boundary labels to the native ANSYS Meshing geometry export."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from PIL import Image

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 10,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def render_geometry(source: Path, output: Path):
    # The native geometry fills the centre of a landscape white canvas.
    with Image.open(source) as image:
        viewport = image.convert("RGB")
    nx, ny = viewport.size
    if (nx, ny) != (2200, 2200):
        raise ValueError("Unexpected ANSYS Meshing viewport size")

    fig = plt.figure(figsize=(6, 4.5))
    ax = fig.add_axes((0, 0, 1, 1), frameon=False)
    ax.imshow(viewport, extent=(0, nx, ny, 0), interpolation="none")
    ax.set(xlim=(-440, 2640), ylim=(2180, -130))
    ax.set_axis_off()

    labels = (
        ("Inner wall, 80 °C", (925, 650), (-235, 5), "left"),
        ("Insulated axial faces", (1610, 600), (2430, 5), "right"),
        ("Outer wall, 20 °C", (1513, 1697), (2430, 2060), "right"),
    )
    for label, surface, position, align in labels:
        ax.annotate(
            label, xy=surface, xytext=position, ha=align, va="center",
            color="#151c23", fontsize=18,
            arrowprops={
                "arrowstyle": "-|>", "color": "#151c23", "lw": 1.2,
                "shrinkA": 7, "shrinkB": 0, "mutation_scale": 13,
            },
        )

    name = "01_geometry_boundary_conditions"
    vector = output / "vector"
    vector.mkdir(parents=True, exist_ok=True)
    fig.savefig(output / f"{name}.png", dpi=600)
    fig.savefig(vector / f"{name}.pdf")
    fig.savefig(vector / f"{name}.svg")
    plt.close(fig)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render_geometry(args.source, args.output)


