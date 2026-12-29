"""figure.py: highest valence band of two crystals before and after the change, and run times of all crystals (reads the outputs in this repository)"""
import re
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans"})
crystals = ["LiH", "LiF", "NaF", "NaCl", "MgO", "MgS", "C", "Si", "BN", "AlP"]
legend = dict(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1, fontsize=8)

def highest_valence_band(folder):
    k, e = [], []
    for line in open(f"{folder}/bandstructure_SCF_and_G0W0"):
        if "coordinate:" in line:
            k.append([float(v) for v in line.split("coordinate:")[1].split()[:3]]); e.append([])
        m = re.match(r"\s*\d+ \(occ\)\s+\d+\s+\S+\s+\S+\s+\S+\s+\S+\s+(\S+)", line)
        if m: e[-1].append(float(m[1]))
    k, e = np.array(k), np.array([max(v) for v in e])
    return k, e - e[np.argmin(np.abs(k).sum(1))]

def run_time(folder):
    return [float(l.split()[-1]) for l in open(f"{folder}/gw.out", errors="replace") if re.match(r" CP2K  +", l)][-1]

fig = plt.figure(figsize=(6.4, 5.4)); grid = fig.add_gridspec(2, 2, height_ratios=[1.55, 1], hspace=.32, wspace=.2, left=.11, right=.99, top=.88, bottom=.07)
for p, c in enumerate(("MgO", "Si")):
    q = fig.add_subplot(grid[0, p])
    for folder, style in (("pseudopotential", dict(color="0.65", lw=4, label="pseudopotentials (GTH)")),
                          ("all_electron_before", dict(color="C3", marker="o", ms=3, lw=.8, label="all-electron, current CP2K master")),
                          ("all_electron_after", dict(color="C0", marker="o", ms=3, lw=.8, label="all-electron, this pull request"))):
        k, e = highest_valence_band(f"crystals/{c}/{folder}"); q.plot(e, **style)
    for i in np.where(np.all(np.abs(4*k - np.rint(4*k)) < 1e-3, axis=1))[0]: q.axvline(i, color="0.3", lw=.9, ls=":", zorder=0, label="points of the 4x4x4 SCF k-point mesh" if i == 0 else None)
    q.set_xticks([0, 12, 24], ["L", "Γ", "X"]); q.set_xlim(0, 24); q.set_ylim(*((-2, 6) if p == 0 else (-4, 4))); q.yaxis.set_major_locator(MultipleLocator(2)); q.yaxis.set_minor_locator(MultipleLocator(1))
    q.set_axisbelow(True); q.grid(True, axis="y", color="0.85", lw=.5); q.grid(True, axis="y", which="minor", color="0.92", lw=.4)
    q.text(.03, .96, f"({'ab'[p]}) {c}", transform=q.transAxes, va="top", weight="bold")
    if p == 0: q.set_ylabel("$G_0W_0$ energy of the highest valence\nband relative to its value at Γ (eV)"); fig.legend(*q.get_legend_handles_labels(), loc="upper center", ncol=2, **legend)
q = fig.add_subplot(grid[1, :]); x = np.arange(len(crystals))
q.bar(x - .2, [run_time(f"crystals/{c}/all_electron_before") for c in crystals], .38, color="C3", label="current CP2K master")
q.bar(x + .2, [run_time(f"crystals/{c}/all_electron_after") for c in crystals], .38, color="C0", label="this pull request")
q.set_xticks(x, crystals); q.set_ylabel("Run time of the all-electron\n$G_0W_0$ calculation (s)"); q.yaxis.set_major_locator(MultipleLocator(50)); q.set_ylim(0, 150)
q.set_axisbelow(True); q.grid(True, color="0.85", lw=.5); q.text(.012, .95, "(c)", transform=q.transAxes, va="top", weight="bold"); q.legend(loc="upper right", **legend)
fig.savefig("bands.png", dpi=220)
