# All-electron G₀W₀ band structures between the points of the k-point mesh (CP2K)

Test calculations of a CP2K pull request (https://github.com/cp2k/cp2k/pull/7542). All-electron G₀W₀ with RI-RS and `SEPARATE_CORE_VALENCE_BASIS` gave wrong energies at all k-points of a band structure that are not points of the (Γ-centred) SCF k-point mesh. On shifted meshes, GW energies at the mesh points change too, also with pseudopotentials.

![bands](bands.png)

G₀W₀<span>@</span>PBE bands, four valence and four conduction bands, `4x4x4` mesh with Γ, energies relative to the valence band maximum at Γ. The dotted line in (d)-(f) is the conduction band minimum.

The steps of up to 0.7 eV in the two lowest Si valence bands, below -7 eV, occur with pseudopotentials too. The exchange part is smooth there, the steps come from the analytic continuation of the correlation part of the self-energy; CP2K marks these levels as unreliable (`*`).

![run time and memory](run_time_and_memory.png)

Run time and memory of the all-electron calculations with 32 cores (4 MPI ranks with 8 threads), before and after at the same time on one node. The memory of equal calculations scatters: NaCl needed 1113 to 1361 MiB before (7 runs) and 1230 to 1414 MiB after (7 runs), median 1266 and 1294 MiB, see `memory_repeats/`.

The conduction bands of the two basis sets differ. Four lowest conduction bands, largest difference between all-electron and pseudopotentials: Si 0.8 eV, C 1.0, MgO 1.3, AlP 0.8, BN 0.7, NaCl 2.9 eV; in PBE it is 0.5, 0.4, 0.2, 0.8, 0.1 and 2.4 eV. The three highest valence bands agree within 0.3 eV. The sharp bend of the upper conduction bands right of K is in the PBE energies too: steep bands cross there.

## Folders

| Folder | Content |
|---|---|
| `band_structures/<crystal>/` | six crystals, path L, Γ, X, W, K, Γ with 61 k-points, larger basis sets |
| `crystals/<crystal>/` | ten crystals, path L, Γ, X with 25 k-points, small basis sets |
| `shifted_mesh/<crystal>/` | MgO, NaCl and Si with a `4x4x4` mesh without Γ |
| `regtest_run_times/` | run times in s of ten runs of the regression tests `regtest-gw-realspace-kp/25` (before: `master`, after: `final`) and `regtest-kp-hfx-ri-rs/23` (new), 2 MPI ranks with 2 threads |
| `h2_meshes/` | H₂ of the regression test `regtest-gw-realspace-kp/09` (pseudopotentials) with shifted meshes `2x2x2`, `4x4x4`, `6x6x6`: `master` before, `final` after |
| `memory_repeats/` | repeated NaCl calculations: `master` before, `final` after |
| `rpa_skewed_cell/` | all-electron RPA of LiH, face-centred cubic cell, `4x4x4` mesh without Γ, H atom at three positions: energy 0.04 meV lower with the pull request, forces agree with finite differences before and after |
| `mgo_check/` | MgO with a `3x3x3` mesh and different numbers of RI functions, and the same with PySCF |

Each crystal has the folders `all_electron_before` (current CP2K master of 29 December 2026), `all_electron_after` (with the pull request) and `pseudopotential` (GTH, with the pull request), each with input, output and bands. The crystals were chosen before the calculations.

All calculations use 24 imaginary time points. With 12, degenerate valence bands of Si with pseudopotentials split by up to 0.17 eV at Γ.

## Basis sets

- `band_structures`, all-electron: single Gaussians with the exponents of def2-TZVP. Very small exponents make the overlap matrix of a dense crystal singular: exponents below 1.3/d² (d: distance of nearest neighbours) are replaced by this value. `make_inputs.py` wrote the inputs.
- `crystals` and `shifted_mesh`, all-electron: single Gaussians with the exponents of pob-TZVP. This basis is too small for conduction bands.
- Pseudopotentials: TZV2P-MOLOPT-PBE-GTH. Above the four lowest conduction bands, this basis is not sufficient either.

The `4x4x4` mesh is not converged: the calculations compare the two versions of the code, they are not predictions of band gaps.

## MgO: difference between all-electron and pseudopotentials

At Γ, the G₀W₀ gap of MgO is 8.16 eV all-electron and 7.25 eV with pseudopotentials (7.33 eV with the same single Gaussians as in the all-electron calculation, exponents up to 15). These energies belong to a mesh point and are the same before and after the pull request (at most 1 meV difference in all crystals). Most of the difference is in the exchange. The gap with exchange instead of the PBE exchange-correlation potential (PBE orbitals, `3x3x3` mesh, `mgo_check/`) is:

| | CP2K, `RI_AO_RATIO` 3 (default) | CP2K, `RI_AO_RATIO` 7 | PySCF |
|---|---|---|---|
| all-electron (eV) | 15.93 | 15.71 | 15.67 |
| pseudopotentials (eV) | 15.20 | 15.23 | 15.47 |

With more RI functions, the all-electron gap agrees with PySCF. With pseudopotentials, a difference of 0.24 eV remains; its cause is not known yet.

## Tables and scripts

All test cases: [tables.md](tables.md). `python3 figure.py` draws the figure, `python3 table.py` writes the tables.

At Γ, the three highest valence bands still differ slightly in some crystals (up to 26 meV in C with the small basis sets). This difference comes from the correlation part of the self-energy, it is the same before and after the pull request.
