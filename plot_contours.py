"""Typeset native ANSYS banded contours with matching publication colorbars."""
import argparse
from collections import Counter
from pathlib import Path
import re

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageChops

PANELS = (
    ("03_temperature_field", "Temperature (°C)", 0, 1,
     ("TMPMIN", "TMPMAX"), 1, (40, 60), 0),
    ("04_radial_displacement_field", "Radial displacement (µm)", 2, 4,
     ("URMIN", "URMAX"), 1e6, (7.5, 9.5), 2),
    ("05_hoop_stress_field", "Hoop stress (MPa)", 3, 5,
     ("SMIN", "SMAX"), 1e-6, (-80, -40, 0, 40), 1),
)


def read_extrema(source: Path):
    pattern = r"\*GET\s+(\w+)\s+FROM PLNSOL ITEM=\w+\s+VALUE=\s*([\d.\-+Ee]+)"
    log = (source / "fields.out").read_text(encoding="ascii", errors="replace")
    return {key: float(value) for key, value in re.findall(pattern, log)}


def native_palette(path: Path):
    with Image.open(path) as image:
        rgb = np.asarray(image.convert("RGB"))
    # The native ANSYS legend at right lists its bands from low to high.
    window = rgb[:, int(rgb.shape[1]*.762):int(rgb.shape[1]*.798)]
    saturation = window.max(axis=2).astype(int) - window.min(axis=2)
    colors = Counter(map(tuple, window[saturation > 100]))
    samples = [color for color, _ in colors.most_common(9)]
    if len(samples) != 9:
        raise ValueError(f"Expected nine bands in {path.name}")
    samples.sort(key=lambda color:
                 np.argwhere((window == color).all(axis=2))[:, 0].mean())
    return samples


def render_contours(source: Path, output: Path):
    vector = output / "vector"
    vector.mkdir(parents=True, exist_ok=True)
    extrema = read_extrema(source)
    palette = native_palette(source / "fields001.png")
    with mpl.rc_context({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    }):
        for name, label, field_id, legend_id, extremes, unit_scale, ticks, digits in PANELS:
            if native_palette(source / f"fields{legend_id:03}.png") != palette:
                raise ValueError(f"ANSYS palette differs for {name}")
            low, high = (extrema[key]*unit_scale for key in extremes)
            boundaries = np.linspace(low, high, len(palette)+1)
            cmap = mpl.colors.ListedColormap(np.asarray(palette)/255)
            norm = mpl.colors.BoundaryNorm(boundaries, cmap.N)

            with Image.open(source / f"fields{field_id:03}.png") as native:
                body = native.convert("RGB")
            bounds = ImageChops.difference(body, Image.new("RGB", body.size, "white")).getbbox()
            if bounds is None:
                raise ValueError(f"Empty native contour in {name}")

            fig = plt.figure(figsize=(6.3, 4.5), facecolor="white")
            model = fig.add_axes((.020, .050, .746, .900), frameon=False)
            model.imshow(body.crop(bounds), interpolation="antialiased")
            model.set_axis_off()

            legend = fig.add_axes((.805, .145, .027, .710))
            bar = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), cax=legend,
                               boundaries=boundaries, ticks=(low, *ticks, high))
            numbers = [f"{low:.{digits}f}", *(format(t, "g") for t in ticks), f"{high:.{digits}f}"]
            bar.ax.set_yticklabels([s.replace("-", "−") for s in numbers])
            bar.ax.tick_params(labelsize=14, length=3, width=.6, pad=3)
            bar.set_label(label, size=15, labelpad=7)
            bar.outline.set_linewidth(.6)
            fig.savefig(output / f"{name}.png", dpi=600, facecolor="white")
            fig.savefig(vector / f"{name}.pdf", facecolor="white")
            fig.savefig(vector / f"{name}.svg", facecolor="white")
            plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render_contours(args.source, args.output)
