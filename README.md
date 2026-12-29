# All-electron G0W0 band structures between the points of the k-point mesh (CP2K)

Test calculations of a CP2K pull request. All-electron G₀W₀ with RI-RS and `SEPARATE_CORE_VALENCE_BASIS` gave valence bands several eV too high at all k-points of a band structure that are not points of the SCF k-point mesh.

![bands](bands.png)

(a), (b): highest valence band of MgO and Si, G₀W₀<span>@</span>PBE, `4x4x4` mesh (mesh points at the vertical dotted lines), energies relative to the value at Γ. (c): run times of the all-electron calculations with 32 cores (AMD EPYC, 4 MPI ranks with 8 threads, before and after on the same node).

## Folders

| Folder | Content |
|---|---|
| `crystals/<crystal>/` | ten crystals, `4x4x4` mesh with Γ, 25 k-points from L over Γ to X |
| `shifted_mesh/<crystal>/` | MgO, NaCl and Si with a `4x4x4` mesh without Γ |
| `denser_mesh/<crystal>_<N>/` | Si and C with `6x6x6` and `8x8x8` meshes (128 cores) |
| `regtest_run_times/` | ten runs of the regression test `regtest-gw-realspace-kp/25` before and after (2 MPI ranks with 2 threads) |

Each crystal has the folders `all_electron_before` (current CP2K master of 29 December 2026), `all_electron_after` (with the pull request) and `pseudopotential` (GTH), each with input, output and bands. The ten crystals were chosen before the calculations.

The all-electron calculations use single Gaussians with the exponents of the basis sets pob-TZVP, the calculations with pseudopotentials TZV2P-MOLOPT-PBE-GTH. Because the basis sets differ, small differences between the two remain at all k-points.

The first all-electron SCF runs of AlP did not converge in either version. The runs here use Broyden mixing with `GMIX_P T`, `ALPHA 0.2` and `BETA 0.5`.

## All crystals

Highest valence band. "Difference to pseudopotentials": largest absolute difference on the path, both bands relative to their value at Γ.

| Crystal | mesh points: largest change (meV) | between: change, smallest to largest (eV) | largest difference to pseudopotentials, before (eV) | after (eV) | run time before (s) | after (s) |
|---|---|---|---|---|---|---|
| LiH | 0 | 2.68 to 3.07 | 3.24 | 0.27 | 18 | 18 |
| LiF | 0 | 6.38 to 14.91 | 14.91 | 0.03 | 40 | 41 |
| NaF | 0 | 6.12 to 13.59 | 13.58 | 0.02 | 62 | 61 |
| NaCl | 2 | 2.20 to 2.38 | 2.36 | 0.08 | 55 | 54 |
| MgO | 2 | 3.41 to 4.28 | 4.25 | 0.08 | 60 | 59 |
| MgS | 1 | 2.39 to 2.58 | 2.59 | 0.07 | 55 | 54 |
| C | 0 | 3.79 to 4.07 | 3.89 | 0.44 | 107 | 107 |
| Si | 0 | 2.35 to 2.53 | 2.44 | 0.33 | 58 | 58 |
| BN | 0 | 3.75 to 4.07 | 3.89 | 0.26 | 73 | 73 |
| AlP | 0 | 2.29 to 2.50 | 2.40 | 0.22 | 49 | 48 |

Peak memory per MPI process (MiB, `Estimated peak process memory` in the outputs):

| Crystal | before | after |
|---|---|---|
| LiH | 583 | 589 |
| LiF | 677 | 667 |
| NaF | 720 | 765 |
| NaCl | 750 | 762 |
| MgO | 705 | 727 |
| MgS | 727 | 726 |
| C | 736 | 791 |
| Si | 770 | 723 |
| BN | 713 | 682 |
| AlP | 785 | 775 |

Denser k-point meshes, largest difference of the all-electron band after the change to the band with pseudopotentials (Si: same mesh; C: `4x4x4` mesh of the pseudopotentials):

| Crystal | 4x4x4 (eV) | 6x6x6 (eV) | 8x8x8 (eV) |
|---|---|---|---|
| Si | 0.33 | 0.13 | 0.12 |
| C | 0.44 | 0.19 | 0.09 |

The differences that remain for C and Si decrease with a denser k-point mesh (last table, `denser_mesh/`).

`python3 figure.py` draws the figure, `python3 table.py` writes the table.
