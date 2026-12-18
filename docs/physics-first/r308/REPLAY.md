# Reproduce the uniform translation comparison

[Scientific R308](../ELLIPTIC_TRANSLATION.md) is request R325. Run from the repository root on the [R307 environment](../r307/REPLAY.md). PC/WSL2 daisy used the water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Omit the PYTHONPATH line if SciPy is installed there. Long double must have more significant bits than binary64. This host provided 64. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Byte comparisons depend on the environment. Use a fresh output directory. Ignored checkout space supplies temporary storage because the local temporary filesystem was nearly full.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d "$PWD/.r308.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r307
"$wp" -m unittest -v tests.test_elliptic_translation tests.test_elliptic_circulation tests.test_elliptic_enstrophy \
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
ev=docs/physics-first/r308
/usr/bin/time -v -o "$scratch/translation.txt" "$wp" -m physics_first.elliptic_translation_check "$scratch/moving"
for name in controls.json translation.npz; do cmp "$ev/$name" "$scratch/moving/$name"; done
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_translation \
  "$scratch/moving" "$scratch/verify" "$scratch/moving/translation.png"
cmp "$ev/translation.png" "$scratch/moving/translation.png"
```

## How to read the evidence

- The [driver](../../../physics_first/elliptic_translation_check.py) reruns [R307](../r307/REPLAY.md) and its prerequisites before the translated comparison. It requires a new output directory. A failed control stops the calculation and suppresses the patch archive. The [operator and reference](../../../physics_first/elliptic_translation.py) use the [fixed controls](../ELLIPTIC_TRANSLATION.md#checks-set-before-the-translated-comparison). The [ten tests](../../../tests/test_elliptic_translation.py) include exact rational translation with nonzero density derivative, polynomial moments and fifth derivatives, signed fluxes, a compact flow, margins, uniform flow, paired sign counts and control refusals.
- In [controls.json](controls.json) each case represents one spacing, tilt and rule, with both speeds. R301 uses one interval, R302 uses two. The baseline rows come from R307. Pooled rows give equal weight to each square across four orientations within a spacing. The change is m(U) − m(0), the total error is m(U) − d and the remainder is the change minus the signed leading term. Orders use base-two logarithms of successive ratios. The worst examples maximize absolute change among all squares or among newly reversed signs. Positions are in mm, angles in degrees and rates in s⁻¹.
- For each prefix in [translation.npz](translation.npz), use the identical prefix in [R307 core.npz](../r307/core.npz) for the row and column indices, Γ, D, F and the three zero-speed grid terms. No reordering is necessary. The new arrays `area` and `edge` are ΔA and ΔF at +0.08 m/s in m²/s². Change their signs for −0.08 m/s. The arrays `sampling` and `derivative` are −U h⁴ ∂ₓBₗ/Γ and −U h⁴ ∂ₓ³ω/Γ in s⁻¹ at positive speed. Add the first to (1/6 + λ) times the second for the signed leading change.
- The six remaining arrays per prefix are `plus_R301`, `plus_R302`, `plus_stress` and the three corresponding `minus_` fields. These are the **full** fixed grid transport and viscous contributions at the indicated velocity in m²/s². For example m(+) = (plus_R302 + F + edge + plus_stress)/Γ for two intervals. Reconstruct independently with −A − area in place of F + edge. The [plotter](../../../physics_first/plot_elliptic_translation.py) reads both archives, checks sign counts and marks the patch with the greatest change among new two-interval reversals at the original spacing.

All 134 targeted tests passed on daisy. The replay reproduced R301, R302 and R304–R308 measurements, both patch archives and five figures byte for byte. An independent check used the area terms to reconstruct the rates and confirmed the paired and pooled counts, norms, extrema and signed examples. The [timed run](resources.txt) including prerequisites took 20.29 s with peak RSS 241,928 KiB and zero reported swaps. Timings are outside the byte comparisons.
