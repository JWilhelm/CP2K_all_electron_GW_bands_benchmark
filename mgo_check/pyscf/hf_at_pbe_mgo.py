"""MgO, PBE and Hartree-Fock eigenvalues with PBE orbitals (PySCF, Gaussian density fitting), basis set read from the CP2K input.
Usage: hf_at_pbe_mgo.py <ae|gth> <nk>"""
import re, sys
import numpy as np
from pyscf.pbc import gto, dft
which, nk = sys.argv[1], int(sys.argv[2]); eV = 27.211386
text = open(f"{which}.inp").read()
def basis(el):
    lines = [l.split() for l in re.search(r"&KIND %s\n.*?&BASIS ORB\n(.*?)&END BASIS" % el, text, re.S)[1].strip().split("\n")]
    return [[int(lines[1 + 2*i][1]), [float(lines[2 + 2*i][0]), 1.0]] for i in range(int(lines[0][0]))]
cell = gto.Cell()
cell.a = np.array([[float(v) for v in re.search(r"(?m)^\s*%s\s+(\S+)\s+(\S+)\s+(\S+)" % x, text[text.index("&CELL"):]).groups()] for x in "ABC"])
half = 0.5 * cell.a.sum(0)
cell.atom = [["Mg", (0, 0, 0)], ["O", tuple(half)]]
cell.basis = {"Mg": basis("Mg"), "O": basis("O")}
if which == "gth": cell.pseudo = {"Mg": "gth-pbe-q10", "O": "gth-pbe-q6"}
cell.verbose = 4; cell.precision = 1e-9; cell.build()
print("cell", cell.a, "atoms", cell.atom, "electrons", cell.nelectron)
kpts = cell.make_kpts([nk] * 3)
kmf = dft.KRKS(cell, kpts).density_fit(auxbasis="def2-universal-jkfit"); kmf.xc = "pbe"; kmf.conv_tol = 1e-8; kmf.kernel()
dm = kmf.make_rdm1(); C = kmf.mo_coeff; n = cell.nelectron // 2
_, _, vxc = kmf._numint.nr_rks(cell, kmf.grids, kmf.xc, dm, kpts=kpts)
kx = kmf.with_df.get_jk(dm, kpts=kpts, with_j=False, exxdiv="ewald")[1]
d = lambda m: np.einsum("mi,mn,ni->i", C[0].conj(), m, C[0]).real * eV
e = np.array(kmf.mo_energy[0]) * eV; sx = d(-0.5 * kx[0]); vx = d(vxc[0])
print("RESULT", which, nk, "AOs", cell.nao, "PBE gap at Gamma %.3f HF@PBE gap %.3f eV" % (e[n] - e[n-1], (e+sx-vx)[n] - (e+sx-vx)[n-1]))
for i in (n-1, n): print("RESULT band %d e %.3f Sx %.3f vxc %.3f" % (i+1, e[i], sx[i], vx[i]))
