"""Render eight individual figures from the archived axisymmetric ANSYS run."""
import argparse
import csv
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
from figure01 import render_geometry
from figure02 import render_mesh
from plot_contours import render_contours
from plot_profiles import reference, render_profiles

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
out = parser.parse_args().output
out.mkdir(exist_ok=True, parents=True)
mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Arial","DejaVu Sans"],"font.size":10,"axes.labelsize":11,
    "axes.spines.top":False, "axes.spines.right":False,"axes.linewidth":0.8,
    "pdf.fonttype":42, "svg.fonttype":"none","figure.facecolor":"white",
    "axes.facecolor":"white","savefig.facecolor":"white","legend.frameon":False})


def data(tag):
    nodes = np.loadtxt(base/tag/"nodes.csv", delimiter=",")
    assert np.array_equal(nodes[:,0], np.arange(1,len(nodes)+1))
    return nodes

def middle(nodes):
    cut = nodes[np.isclose(nodes[:,2],0.005)]
    return cut[np.argsort(cut[:,1])]

nodes=data("fine")
cut=middle(nodes)
r=cut[:,1]
radius=r*1000
computed=np.array([cut[:,3],cut[:,6]/1e6,cut[:,4]*1e6])
exact=reference(r)
quad=np.loadtxt(base/"fine/elements.csv", delimiter=",",dtype=float)[:,1:].astype(int)-1
assert len(quad)==1600 and len(cut)==81 and len(nodes)==1701
assert np.max(abs(computed[0]-exact[0]))<0.001
assert np.max(abs(computed[1]-exact[1]))<2
assert np.max(abs(computed[2]-exact[2]))<0.01

# Native ANSYS viewport with labels.
render_geometry(base / "figure01_source/ansys_geometry.png", out)

# Native screenshot of the circumferential display of the analysis mesh.
render_mesh(base / "figure02_source/ansys_mesh.png", out)

# Native ANSYS results with publication-size colorbars.
render_contours(base / "contour_source", out)

render_profiles(radius, computed, out)


def write_csv(dest,head,rows):
    with dest.open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.writer(stream);writer.writerow(head);writer.writerows(rows)

write_csv(base/"radial_profile.csv",
    ["radius_mm","T_FE_C","T_exact_C","hoop_FE_MPa","hoop_exact_MPa","ur_FE_um","ur_exact_um"],
    zip(radius,computed[0],exact[0],computed[1],exact[1],computed[2],exact[2]))
rows=[]
for j,i,quantity,unit in [(0,40,"Mid-wall temperature","degC"),(1,0,"Inner hoop stress","MPa"),
    (1,-1,"Outer hoop stress","MPa"),(2,0,"Inner radial displacement","um"),(2,-1,"Outer radial displacement","um")]:
    val,ref=computed[j,i],exact[j,i]
    rows.append([quantity,radius[i],unit,f"{ref:.8f}",f"{val:.8f}",f"{abs(val-ref):.8f}",
                 "" if j==0 else f"{100*abs(val-ref)/abs(ref):.5f}"])
write_csv(out/"Table_verification.csv",["Quantity","r_mm","Unit","Analytical","ANSYS_MCP","Absolute_difference","Relative_difference_percent"],rows)
for row in rows: print(row)
