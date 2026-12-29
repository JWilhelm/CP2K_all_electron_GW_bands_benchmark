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
