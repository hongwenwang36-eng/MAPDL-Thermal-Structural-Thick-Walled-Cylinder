"""Plot the radial verification profiles for the thick-walled cylinder."""
import argparse
from pathlib import Path

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator


def reference(r):
    # Long cylinder, free radial traction and zero net axial force.
    assert np.all(r > 0)
    a, b = 0.020, 0.040
    E, nu, alpha = 200e9, 0.3, 12e-6
    slope = 60 / np.log(b / a)
    theta = slope * np.log(b / r)  # temperature relative to 20 C
    # Integral of theta(s)*s ds from a to r.
    integ = slope * (r*r*(0.5*np.log(b/r)+0.25) - a*a*(0.5*np.log(b/a)+0.25))
    mean = slope * (0.5 - a*a*np.log(b/a)/(b*b-a*a))
    factor = E * alpha / (1 - nu)
    sr = factor * (0.5*mean*(1-a*a/r**2) - integ/r**2)
    st = factor * (0.5*mean*(1+a*a/r**2) + integ/r**2 - theta)
    sz = factor * (mean - theta)
    ur = r * ((st - nu*(sr+sz))/E + alpha*theta)
    return np.array([20 + theta, st / 1e6, ur * 1e6])


def render_profiles(radius_mm, computed, out):
    """Compare the analytical solution with marked finite-element samples."""
    if not np.all(np.diff(radius_mm) > 0) or not np.isfinite(computed).all():
        raise ValueError("Profiles must have ascending radii and finite values.")

    profiles = (
        ("06_temperature_profile", "Temperature (°C)", (15, 105), [20, 40, 60, 80, 100]),
        ("07_hoop_stress_profile", "Hoop stress (MPa)", (-140, 100),
         [-120, -80, -40, 0, 40, 80]),
        ("08_radial_displacement_profile", "Radial displacement (µm)", (5, 14.2),
         [6, 8, 10, 12, 14]),
    )
    line_radius = np.linspace(radius_mm[0], radius_mm[-1], 501)
    exact = reference(line_radius / 1000)
    vector = out / "vector"
    vector.mkdir(parents=True, exist_ok=True)
    settings = {
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": 10,
        "mathtext.fontset": "stix",
        "axes.labelsize": 11,
        "axes.linewidth": 0.8,
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "axes.edgecolor": "#4b535c",
        "axes.labelcolor": "#20252a",
        "text.color": "#20252a",
        "xtick.color": "#20252a",
        "ytick.color": "#20252a",
        "legend.fontsize": 9.5,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    }

    with mpl.rc_context(settings):
        for index, (name, ylabel, ylimits, yticks) in enumerate(profiles):
            fig, ax = plt.subplots(figsize=(100 / 25.4, 68 / 25.4))
            fig.subplots_adjust(left=0.159, bottom=0.168, right=0.984, top=0.974)
            ax.set(xlabel=r"Radius $r$ (mm)", ylabel=ylabel,
                   xlim=(19.5, 40.5), ylim=ylimits)
            ax.set_xticks([20, 25, 30, 35, 40])
            ax.set_yticks(yticks)
            ax.xaxis.set_minor_locator(AutoMinorLocator(2))
            ax.yaxis.set_minor_locator(AutoMinorLocator(2))
            ax.tick_params(which="major", direction="out", length=3.5, width=0.72, pad=3)
            ax.tick_params(which="minor", direction="out", length=1.8, width=0.55)
            ax.set_axisbelow(True)
            ax.grid(which="major", color="#d5dae1", linewidth=0.6)
            ax.grid(which="minor", color="#edf0f4", linewidth=0.45)
            if index == 1:
                ax.axhline(0, color="#a9b1bc", linewidth=0.68, zorder=1.5)

            ax.plot(line_radius, exact[index], color="#df252d", linewidth=2.6,
                    label="Analytical solution", zorder=2)
            # Space the markers so the analytical curve remains visible.
            ax.plot(radius_mm, computed[index], linestyle="none", marker="o",
                    markevery=4, markersize=5.1, markeredgewidth=0, color="#063cff",
                    label="ANSYS-MCP results", zorder=3)
            ax.legend(loc="upper left", frameon=True, fancybox=False, framealpha=1,
                      facecolor="#edf2fb", edgecolor="#acb8ca", borderpad=0.55,
                      borderaxespad=0.7, labelspacing=0.48, handlelength=2.3,
                      handletextpad=0.65)

            fig.savefig(out / f"{name}.png", dpi=600, facecolor="white")
            fig.savefig(vector / f"{name}.pdf", facecolor="white")
            fig.savefig(vector / f"{name}.svg", facecolor="white")
            plt.close(fig)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = np.loadtxt(base / "radial_profile.csv", delimiter=",", skiprows=1,
                      encoding="utf-8-sig")
    np.testing.assert_allclose(reference(data[:, 0] / 1000), data[:, [2, 4, 6]].T)
    render_profiles(data[:, 0], data[:, [1, 3, 5]].T, args.output)
