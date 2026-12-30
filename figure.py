"""figure.py: G0W0 band structures, run time and memory before and after the change (reads the outputs in this repository)"""
import re, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans"})
root = sys.argv[1] if len(sys.argv) > 1 else "band_structures"
crystals = [("Si", (-14, 8)), ("C", (-25, 20)), ("MgO", (-20, 25))]
n_conduction = 4
versions = [("all_electron_before", "C3", "current CP2K master"), ("all_electron_after", "C0", "this pull request")]
legend = dict(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1, fontsize=8)

def bands(folder):
    """k points, G0W0 energies (k, band) relative to the valence band maximum, number of occupied bands"""
    k, e, occ = [], [], []
    for line in open(f"{folder}/bandstructure_SCF_and_G0W0"):
        if "coordinate:" in line:
            k.append([float(v) for v in line.split("coordinate:")[1].split()[:3]]); e.append([]); occ.append(0)
        m = re.match(r"\s*\d+ \((occ|vir)\)\s+\d+\s+\S+\s+\S+\s+\S+\s+\S+\s+(\S+)", line)
        if m: e[-1].append(float(m[2])); occ[-1] += m[1] == "occ"
    e = np.sort(np.array(e), axis=1); n = occ[0]
    return np.array(k), e - e[:, :n].max(), n

def last_number(folder, pattern):
    return [float(l.split()[-1]) for l in open(f"{folder}/gw.out", errors="replace") if re.match(pattern, l)][-1]

if __name__ == "__main__":
    fig = plt.figure(figsize=(7.2, 6.2))
    top = fig.add_gridspec(2, 3, left=.09, right=.99, top=.915, bottom=.045, hspace=.07, wspace=.2)
    handles = {}
    for c, (crystal, limits) in enumerate(crystals):
        # zero of energy: highest valence band at Γ (a point of the mesh, where the energies before and after are the same)
        for r, (folder, color, label) in enumerate(versions):
            q = fig.add_subplot(top[r, c])
            for f, style in (("pseudopotential", dict(color="0.65", lw=3.2, label="pseudopotentials (GTH), this pull request")),
                             (folder, dict(color=color, lw=1.1, label=f"all-electron, {label}"))):
                k, e, n = bands(f"{root}/{crystal}/{f}")
                e = e - e[np.abs(k).sum(1).argmin(), :n].max()
                q.plot(np.arange(len(k)), e[:, n - 4:n + n_conduction], **style)
            q.axhline(0, color="black", lw=.7, ls="--", label="valence band maximum at Γ")
            if r == 1: q.axhline(e[:, n:].min(), color="black", lw=.9, ls=":", label="conduction band minimum (blue)")
            mesh = np.where(np.all(np.abs(4*k - np.rint(4*k)) < 1e-3, axis=1))[0]
            q.plot(mesh, np.full(len(mesh), limits[0]), "k^", ms=5, clip_on=False, zorder=5, label="k-points of the 4x4x4 mesh")
            q.set_xticks([0, 12, 24, 36, 48, 60], ["L", "Γ", "X", "W", "K", "Γ"] if r else []); q.set_xlim(0, 60); q.set_ylim(*limits)
            q.yaxis.set_major_locator(MultipleLocator(5)); q.yaxis.set_minor_locator(MultipleLocator(1)); q.set_axisbelow(True)
            q.grid(True, color="0.85", lw=.5); q.grid(True, axis="y", which="minor", color="0.93", lw=.4)
            q.text(.03, .975, f"({'abcdef'[3*r + c]}) {crystal}", transform=q.transAxes, va="top", weight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
            if c == 0: q.set_ylabel("$G_0W_0$@PBE energy relative to the\nvalence band maximum at Γ (eV)")
            for h, l in zip(*q.get_legend_handles_labels()): handles.setdefault(l, h)
    fig.legend(handles.values(), handles.keys(), loc="upper center", ncol=3, **legend)
    fig.savefig("bands.png", dpi=200)

    fig, panels = plt.subplots(1, 2, figsize=(5.0, 2.3)); fig.subplots_adjust(left=.085, right=.99, top=.85, bottom=.1, wspace=.32)
    every = ["Si", "C", "MgO", "AlP", "BN", "NaCl"]; x = np.arange(len(every))
    for p, (pattern, unit, label, step) in enumerate(((r" CP2K  +", 60, "Run time (min)", 2), (r" MEMORY\| Estimated peak process memory", 1, "Memory per process (MiB)", 500))):
        q = panels[p]; high = 0
        for shift, (folder, color, label2) in zip((-.2, .2), versions):
            y = [last_number(f"{root}/{c}/{folder}", pattern)/unit for c in every]; high = max(high, *y); q.bar(x + shift, y, .38, color=color, label=label2)
        q.set_xticks(x, every, fontsize=7.5); q.set_ylabel(label); q.yaxis.set_major_locator(MultipleLocator(step)); q.set_ylim(0, 1.25*high)
        q.set_axisbelow(True); q.grid(True, color="0.85", lw=.5)
        q.text(.015, .95, f"({'ab'[p]})", transform=q.transAxes, va="top", weight="bold")
    fig.legend(*panels[0].get_legend_handles_labels(), loc="upper center", ncol=2, **legend)
    fig.savefig("run_time_and_memory.png", dpi=200)
