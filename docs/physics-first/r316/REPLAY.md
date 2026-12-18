# Reproduce the force and circulation comparison

[Scientific R316](../ELLIPTIC_GRADIENT.md) is request R336. The [task](../../../SESSION_HANDOFF.md#historical-r315-water-comparison-completed-by-scientific-r316) and [plan](PLAN.md) fix the comparison. From the repository root, first complete [R315 and its prerequisites](../r315/REPLAY.md). Run the R308 and R309 blocks together, then each block from R310 to R315 in order. Stop on a failed check or byte mismatch. The [new driver](../../../physics_first/elliptic_gradient_check.py) checks its input digests but does not launch those replays.

PC/WSL2 daisy used water Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and 64 significand bits in long double. Omit the machine-specific PYTHONPATH export if SciPy is available in the environment. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Byte comparisons are environment dependent. Use a fresh ignored directory on disk.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r316.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r316
(
  ulimit -v 1572864
  timeout 180 "$wp" -m unittest -v tests.test_elliptic_gradient
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 180 "$wp" -m physics_first.elliptic_gradient_check \
    "$scratch/r316"
  for f in controls.json errors.npz; do cmp "$ev/$f" "$scratch/r316/$f"; done
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 180 python3 \
    -m physics_first.plot_elliptic_gradient "$scratch/r316" docs/physics-first/r307/core.npz \
    "$scratch/r316/comparison.png"
  cmp "$ev/comparison.png" "$scratch/r316/comparison.png"
)
```

## Read the signed fields

Use each case prefix in [controls.json](controls.json) with [errors.npz](errors.npz) and the earlier archives. For example, `h1_a0_` is 0.3125 mm at 0°. Each prefix has 19 arrays. Frame names are `zero`, `plus` and `minus` for U = 0, +0.08 and −0.08 m/s.

**Squares.** Six arrays give the corrected transport circulation rate in m²/s², indexed by loop and frame, such as `reconstructed_plus`. Keep the order of [R307 core](../r307/core.npz). For frame sign σ the outward flux is F = `outward` + σ × [R308](../r308/translation.npz) `edge`. The true rate d is `diffusion` / `gamma`. For the original loop take the exact transverse terms from [R309](../r309/faces.npz) and the numerical terms from R307 at rest or R308 in motion. For reconstruction take both from [R311](../r311/loops.npz).

- Add `sampled_advection` and σ × `sampled_translation` to obtain A. Use `sampled_diffusion` for V. The exact-face result is (A + V + F)/Γ.
- For numerical transport G use the R316 array or the earlier R301 or R302 array. For numerical stress S use the earlier stress array. The earlier numerical keys have no speed prefix at rest and use `plus_` or `minus_` in motion. Compute (G + S + F)/Γ, (G − A)/Γ and (S − V)/Γ. The [archive tests](../../../tests/test_elliptic_gradient.py) substitute the negative area transport for F.
- In the pooled rows `signs` compares each diagnosis with truth. In `replacement` the named diagnosis is replaced by the corrected one. `opposite_speeds` goes from negative to positive travel. Sum introduced and corrected for the number of resolved flips. Unpaired comparisons include an unresolved value on either side. Rates and positions of the largest reversals are under `strongest`.

**Faces.** The other 13 arrays are in m/s². `prediction` is the signed h² gradient. Each frame has `R301`, `R302` and `corrected` transport errors, plus the common `stress` error, all signed numerical minus exact. For instance the full error at positive speed is `plus_corrected` + `plus_stress`. Subtract `prediction` from transport alone for the remainder. In the JSON face examples, `exact` and `diffusion` are the two reference acceleration components at that site. Add the indicated full error to their sum for the numerical value.

Use the union of (j,i) and (j+1,i) from R307 for component 0, then the union of (j,i) and (j,i+1) for component 1. Within each component sort by row then column and take each site once. For row r, column c and component k the coordinates in mm are ((c+(1−k)/2)h−35, (r+k/2)h−35) with h in mm. [The plot](../../../physics_first/plot_elliptic_gradient.py) uses the second group at x = 0. The independent acceleration check uses 18-point quadrature in principal axes.

## Recorded checks

The 229 prerequisite tests and 16 R316 tests passed. Reproduced R301, R302 and R304–R313 measurements, six array archives, ten plots, both R314 JSON files and the R315 witness, controls and plot. The new JSON, signed archive and plot replayed byte for byte. The first comparison recorded the planned norms and circulation signs. A supplementary check classified the **full face component** using the existing face precision bound. The second evaluation reproduced the entire signed archive byte for byte and all earlier JSON values unchanged. The [timed driver and plot](resources.txt) took 20.35 s and 0.35 s. Peak resident memory was 442,472 KiB with zero reported swaps. Home and scratch paths are abbreviated. Timings are outside byte comparisons.
