"""table.py: writes table.md, the highest valence band of all ten crystals (reads the outputs in this repository)"""
import numpy as np, sys
sys.argv = [""]; import re
src = open("figure.py").read().split("fig = plt.figure")[0]; exec(src)
def absolute(folder):
    k, e = [], []
    for line in open(f"{folder}/bandstructure_SCF_and_G0W0"):
        if "coordinate:" in line: k.append([float(v) for v in line.split("coordinate:")[1].split()[:3]]); e.append([])
        m = re.match(r"\s*\d+ \(occ\)\s+\d+\s+\S+\s+\S+\s+\S+\s+\S+\s+(\S+)", line)
        if m: e[-1].append(float(m[1]))
    return np.array(k), np.array([max(v) for v in e])
o = ["| Crystal | mesh points: largest change (meV) | between: change, smallest to largest (eV) | largest difference to pseudopotentials, before (eV) | after (eV) | run time before (s) | after (s) |", "|---|---|---|---|---|---|---|"]
for c in crystals:
    k, b = absolute(f"crystals/{c}/all_electron_before"); _, a = absolute(f"crystals/{c}/all_electron_after"); m = np.all(np.abs(4*k - np.rint(4*k)) < 1e-3, axis=1); d = np.abs(b - a)
    p = highest_valence_band(f"crystals/{c}/pseudopotential")[1]; r = [np.abs(highest_valence_band(f"crystals/{c}/all_electron_{v}")[1] - p).max() for v in ("before", "after")]
    o.append(f"| {c} | {1000*d[m].max():.0f} | {d[~m].min():.2f} to {d[~m].max():.2f} | {r[0]:.2f} | {r[1]:.2f} | {run_time(f'crystals/{c}/all_electron_before'):.0f} | {run_time(f'crystals/{c}/all_electron_after'):.0f} |")
def memory(folder):
    return [int(l.split()[-1]) for l in open(f"{folder}/gw.out", errors="replace") if "Estimated peak process memory" in l][-1]
o += ["", "Peak memory per MPI process (MiB, `Estimated peak process memory` in the outputs):", "", "| Crystal | before | after |", "|---|---|---|"] + [f"| {c} | {memory(f'crystals/{c}/all_electron_before')} | {memory(f'crystals/{c}/all_electron_after')} |" for c in crystals]
o += ["", "Denser k-point meshes, largest difference of the all-electron band after the change to the band with pseudopotentials (Si: same mesh; C: `4x4x4` mesh of the pseudopotentials):", "", "| Crystal | 4x4x4 (eV) | 6x6x6 (eV) | 8x8x8 (eV) |", "|---|---|---|---|"]
for c in ("Si", "C"):
    v = []
    for n in (4, 6, 8):
        a = f"crystals/{c}/all_electron_after" if n == 4 else f"denser_mesh/{c}_{n}/all_electron_after"; p = f"crystals/{c}/pseudopotential" if n == 4 or c == "C" else f"denser_mesh/{c}_{n}/pseudopotential"
        v.append(np.abs(highest_valence_band(a)[1] - highest_valence_band(p)[1]).max())
    o.append(f"| {c} | " + " | ".join(f"{x:.2f}" for x in v) + " |")
open("table.md", "w").write("\n".join(o) + "\n"); print("\n".join(o))
