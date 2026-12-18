# Reproduce the face-rate attribution

[Scientific R309](../ELLIPTIC_FACE_RATES.md) is request R326. First run the [R308 replay block](../r308/REPLAY.md) from the repository root. Keep that shell and its fresh scratch directory. On daisy the numerical interpreter was water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and a 64-bit significand for long double. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Byte comparisons depend on the environment. Use checkout scratch space if /tmp has little room.

```bash
set -eu
"$wp" -m unittest -v tests.test_elliptic_face_rates
ev=docs/physics-first/r309
/usr/bin/time -v -o "$scratch/faces.txt" "$wp" -m physics_first.elliptic_face_rates_check "$scratch/r309"
for name in controls.json faces.npz; do cmp "$ev/$name" "$scratch/r309/$name"; done
mkdir "$scratch/r307" "$scratch/r308"
cp "$scratch/verify/core.npz" "$scratch/r307/"
cp "$scratch/moving/translation.npz" "$scratch/r308/"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_face_rates \
  "$scratch/r309" "$scratch/r309/patches.png"
cmp "$ev/patches.png" "$scratch/r309/patches.png"
```

## Reconstruct a square

The [driver](../../../physics_first/elliptic_face_rates_check.py) reruns R307 and passes its fields to the [R308 comparison](../../../physics_first/elliptic_translation_check.py). A failed prerequisite or [reference check](../../../physics_first/elliptic_face_rates.py) stops the comparison and suppresses the faces archive. Use a fresh output directory.

- Every prefix in [controls.json](controls.json) identifies one angle and spacing. Use the same prefix in [core.npz](../r307/core.npz), [translation.npz](../r308/translation.npz) and [faces.npz](faces.npz). R307 supplies the indices and positive area Γ. Each of the eight R309 arrays per prefix has that exact ordering. The two groups `true_` and `sampled_` use the perimeter and the transverse rays respectively. Each contains `loop` in m²/s, and `advection`, `translation` and `diffusion` in m²/s². Each value is the signed sum of the four integrated contributions.
- For σ = 0, +1 or −1, use U = σ × 0.08 m/s. With either group, add advection, σ times translation, diffusion and the outward flux, then divide by Γ. The flux is R307 `outward` plus σ times R308 `edge`. For the grid use R307 `R301` or `R302` and `stress` at zero, or the corresponding R308 `plus_` or `minus_` arrays for both terms in motion. R301 uses one interval and R302 uses two. The exact material rate is R307 `diffusion` divided by Γ.
- The `cases` checks include scaled area discrepancies, scalar identities, symmetry, precision and the maximum absolute residuals of each sum over the core. The `pooled` rows weight every square equally across four angles. Each frame has signed examples and norms for transport, stress and total errors, in s⁻¹. `absolute` uses that frame and `change` subtracts zero speed on each square before taking norms. Orders use log₂ of successive ratios when both norms exceed the comparison tolerance. Maximum magnitudes may occur on different squares. The cancellation amount is the smaller magnitude when contributions oppose, zero otherwise.
- In `counts.sampled`, introduced and corrected compare exact face rates at that speed to exact face rates at zero. In `counts.grid` they compare numerical rates to exact face rates **at the same speed**. Unresolved cases are excluded from paired changes. The `strongest` examples maximize the magnitude of the physical rate among retained or corrected errors. The `both` count under `opposite_speed_signs` requires a resolved flip in both diagnoses on the very same square. The [plotter](../../../physics_first/plot_elliptic_face_rates.py) reads all three archives to recover the R308 marker and the strongest shared two-interval reversal at positive speed and 0.3125 mm.

## Checks on daisy

The 134 prerequisite tests and [11 R309 tests](../../../tests/test_elliptic_face_rates.py) passed. The latter include independent velocity derivatives, polynomial integrals in both geometries, refusal cases, a synthetic signed split and reconstruction of the saved diagnoses from area transport in place of outward flux. R301, R302 and R304–R309 measurements, three field archives and six plots reproduced byte for byte. A separate area-based check confirmed the paired changes, signed examples, cancellation counts and split norms across 18 pooled frames. The [timed comparison](resources.txt) including prerequisites took 23.01 s with peak RSS 241,984 KiB and zero reported swaps. Timing is outside the byte comparisons.
