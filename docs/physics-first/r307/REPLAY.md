# Reproduce the local circulation comparison

[Scientific R307](../ELLIPTIC_CIRCULATION.md) is request R324. Run from the repository root. PC/WSL2 daisy used the water environment with Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Omit the PYTHONPATH line if SciPy is installed. The plots used system Python 3.14.4 and Matplotlib 3.10.7. Byte comparisons depend on the environment. This check needs NumPy long double with more precision than binary64. The PC provided 64 significant bits.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d "$PWD/.r307.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r307
"$wp" -m unittest -v tests.test_elliptic_circulation tests.test_elliptic_enstrophy \
  tests.test_elliptic_torque tests.test_isolated_torque \
  tests.test_circular_transfer tests.test_two_interval tests.test_flux_work \
  tests.test_split_work tests.test_tilted_shear tests.test_disk_kinetic \
  tests.test_disk_circulation tests.test_disk_spokes tests.test_disk_staggered \
  tests.test_disk_mass_balance tests.test_rotating_disk tests.test_liquid_imex_2d \
  tests.test_water_shear tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.flux_work_check "$scratch/r301.json"
cmp docs/physics-first/r301/controls.json "$scratch/r301.json"
"$wp" -m physics_first.flux_work_check --two-interval "$scratch/r302.json"
cmp docs/physics-first/r302/controls.json "$scratch/r302.json"
"$wp" -m physics_first.isolated_torque_check "$scratch/r304.json"
cmp docs/physics-first/r304/controls.json "$scratch/r304.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_isolated_torque \
  "$scratch/r304.json" "$scratch/r304.png"
cmp docs/physics-first/r304/torque.png "$scratch/r304.png"
"$wp" -m physics_first.elliptic_torque_check "$scratch/r305.json"
cmp docs/physics-first/r305/controls.json "$scratch/r305.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_torque \
  "$scratch/r305.json" "$scratch/r305.png"
cmp docs/physics-first/r305/torque.png "$scratch/r305.png"
"$wp" -m physics_first.elliptic_enstrophy_check "$scratch/controls.json"
cmp "docs/physics-first/r306/controls.json" "$scratch/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_enstrophy \
  "$scratch/controls.json" "$scratch/enstrophy.png"
cmp "docs/physics-first/r306/enstrophy.png" "$scratch/enstrophy.png"
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.elliptic_circulation_check "$scratch/verify"
for name in controls.json core.npz; do cmp "$ev/$name" "$scratch/verify/$name"; done
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_circulation \
  "$scratch/verify" "$scratch/verify/signs.png"
cmp "$ev/signs.png" "$scratch/verify/signs.png"
```

## Reading the measurements

- The [driver](../../../physics_first/elliptic_circulation_check.py) runs [R306](../r306/REPLAY.md) with its earlier gates first. Its grid [fields](../../../physics_first/elliptic_enstrophy.py) include the discarded-face and margin checks, momentum and face density rates, and the same finite stress. A failed prerequisite or local control stops the comparison. Only a complete result exits 0 and writes the patch archive. Use a fresh output directory.
- The [integrals and diagnostics](../../../physics_first/elliptic_circulation.py) use SI units. The [reference derivation](../ELLIPTIC_CIRCULATION.md#independent-integrations) and [control limits](../ELLIPTIC_CIRCULATION.md#checks-fixed-before-measurement) apply to all cases. The [nine tests](../../../tests/test_elliptic_circulation.py) cover the center limit, outward flux sign, support, normalization, unresolved signs, paired outcomes, reflection, the discrete stream function Laplacian, higher precision and early stops.
- In [controls.json](controls.json), each case specifies its grid spacing, angle, method and array prefix. R301 uses one interval and R302 uses two. The `pooled` rows count each orientation once per rule and combine all selected squares with equal weights. Fractions use all selected squares. The per-case orders use base-two logarithms of successive error ratios. The loop errors and bias are dimensionless. The other errors in the precision and reflection checks are in s⁻¹. Quadrature errors use the separate scales in the report.
- The [archive](core.npz) contains arrays indexed by each case's prefix plus a field name. Indices `j`, `i` are the row and column of the lower-left vertex, zero-based. Use x = (i + ½ − round(0.035/h)) h and likewise for y with j. Both rules use the same arrays for `gamma` and `loop` (true and measured initial circulation in m²/s), `advection` (A), `outward` (F), `diffusion` (D) and `stress` (Dₕ). The arrays `R301` and `R302` hold Aₕ. All five integrated rates are in m²/s². Recover the material diagnostic as (Aₕ + F + Dₕ)/Γ. The [plotter](../../../physics_first/plot_elliptic_circulation.py) recomputes these signs and checks the counts before drawing the [map](signs.png).
- In each example, `fixed_exact`, `fixed_grid` and `outward` are A/Γ, Aₕ/Γ and F/Γ. The `stress`, `exact` and `material` entries are Dₕ/Γ, D/Γ and the diagnosed material rate. The `worst` entry maximizes the absolute error, `worst_growth` and `worst_decay` do this within the two kinds of reversal, and `strongest_reversal` maximizes the absolute physical rate among them. Absent examples are null. Symmetry can tie locations up to roundoff.

All 124 targeted tests passed on daisy. The commands above reproduced the R301, R302 and R304 through R307 measurements, R307 arrays and four figures byte for byte. The [timed comparison](resources.txt) including prerequisites took 18.26 s with peak RSS 227,260 KiB and zero reported swaps. Timings are outside the byte comparisons. The scratch directory uses ignored checkout space because the local temporary filesystem was nearly full.
