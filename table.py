"""table.py: writes tables.md with all test cases (reads the outputs in this repository)"""
import re, os
import numpy as np
from figure import bands
ten = ["LiH", "LiF", "NaF", "NaCl", "MgO", "MgS", "C", "Si", "BN", "AlP"]
whole = ["Si", "C", "MgO", "AlP", "BN", "NaCl"]

def levels(folder):
    """k points; DFT and G0W0 energies (k, occupied band)"""
    k, e = [], []
    for line in open(f"{folder}/bandstructure_SCF_and_G0W0"):
        if "coordinate:" in line: k.append([float(v) for v in line.split("coordinate:")[1].split()[:3]]); e.append([])
        m = re.match(r"\s*\d+ \(occ\)\s+\d+\s+(\S+)\s+\S+\s+\S+\s+\S+\s+(\S+)", line)
        if m: e[-1].append([float(m[1]), float(m[2])])
    k = np.array(k); return k, np.array(e), np.all(np.abs(4*k - np.rint(4*k)) < 1e-3, axis=1)

def splitting(folder):
    """largest G0W0 splitting (meV) of the three highest valence bands where they are equal in DFT, k-points between the mesh points"""
    k, e, mesh = levels(folder); s = 0
    for x in e[~mesh]:
        x = x[np.argsort(x[:, 0])][-3:]
        for a, b in zip(x, x[1:]):
            if abs(a[0] - b[0]) <= .0015: s = max(s, 1000*abs(a[1] - b[1]))
    return s

def last(folder, pattern):
    return [float(l.split()[-1]) for l in open(f"{folder}/gw.out", errors="replace") if re.match(pattern, l)][-1]

run_time = lambda f: last(f, r" CP2K  +"); memory = lambda f: last(f, r" MEMORY\| Estimated peak process memory")
o = ["# Tables of all test cases", "", "## Ten crystals, `crystals/`", "",
     "| Crystal | change at the mesh points, largest (meV) | change between them (eV) | splitting of equal bands before (meV) | after (meV) |", "|---|---|---|---|---|"]
for c in ten:
    b, a = (f"crystals/{c}/all_electron_{v}" for v in ("before", "after"))
    _, x, mesh = levels(b); d = np.abs(levels(a)[1][:, -3:, 1].max(1) - x[:, -3:, 1].max(1))
    o.append(f"| {c} | {1000*d[mesh].max():.0f} | {d[~mesh].min():.2f} to {d[~mesh].max():.2f} | {splitting(b):.0f} | {splitting(a):.0f} |")
o += ["", "Change: highest valence band. Splitting: largest G₀W₀ splitting of valence bands that are equal in DFT, between the mesh points.", "",
      "## Whole band structures, `band_structures/`", "", "| Crystal | direct or indirect gap before (eV) | after (eV) | pseudopotentials (eV) | PBE gap all-electron (eV) | PBE gap pseudopotentials (eV) |", "|---|---|---|---|---|---|"]
def gap(f):
    k, e, n = bands(f); return e[:, n:].min()
pbe = lambda f: last(f, r" SCF fundamental band gap")
for c in whole:
    if not os.path.exists(f"band_structures/{c}/all_electron_before/bandstructure_SCF_and_G0W0"): continue
    r = [f"band_structures/{c}/{v}" for v in ("all_electron_before", "all_electron_after", "pseudopotential")]
    o.append(f"| {c} | " + " | ".join(f"{gap(f):.2f}" for f in r) + f" | {pbe(r[1]):.2f} | {pbe(r[2]):.2f} |")
open("tables.md", "w").write("\n".join(o) + "\n"); print("\n".join(o))
