# Reproduce the stationary transport attribution

[Scientific R312](../ELLIPTIC_TRANSPORT.md) is request R331. Start at the repository root. Reproduce the [R311 checks](../r311/REPLAY.md) and the linked earlier replays first. Use separate scratch directories for R310 and R311. Export the scratch variable if invoking a child shell. The [R312 driver](../../../physics_first/elliptic_transport_check.py) verifies the SHA-256 digests of the R307 core and both R311 data files, runs the independent controls and recomputes the stationary subset in both precisions. It uses the saved R307 integrals. It does not launch the earlier comparisons itself.

On daisy the water interpreter was Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and a 64-bit significand for long double. The SciPy path below is host-specific. Omit the PYTHONPATH export if SciPy is in the environment. Plotting used system Python 3.14.4 with Matplotlib 3.10.7. Byte equality depends on the environment.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r312.XXXXXXXX.out")
export scratch TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r312
"$wp" -m unittest -v tests.test_elliptic_transport
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.elliptic_transport_check "$scratch/r312"
for file in controls.json terms.npz; do cmp "$ev/$file" "$scratch/r312/$file"; done
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_transport \
  "$scratch/r312" "$scratch/r312/signs.png"
cmp "$ev/signs.png" "$scratch/r312/signs.png"
```

The driver requires a fresh output directory. A failed prerequisite or control suppresses the terms archive. The [polynomial and wave controls](../../../physics_first/transport_moments.py) evaluate the actual momentum rule. The [prediction](../../../physics_first/elliptic_transport.py) uses derivatives of the stream function without reading measured transport errors.

## Rebuild one patch

Use the prefix in [controls.json](controls.json) to select matching arrays in [core.npz](../r307/core.npz), [loops.npz](../r311/loops.npz) and [terms.npz](terms.npz). Retain the R307 order within each case. For example, `h1_a3_` gives the 0.3125 mm case at 45°. The core arrays i, j give the lower left grid indices. The center in mm is ((i + ½)h − 35, (j + ½)h − 35) for h in mm.

- From the core use Γ = `gamma`, d = `diffusion` / Γ and F = `outward`. The independent area check uses −`advection` instead of F.
- From loops use A = `sampled_advection`, D = `sampled_diffusion`, G = `R301` or `R302` and V = `stress`. The exact-face diagnosis is (A + D + F)/Γ and the grid result is (G + V + F)/Γ. T = (G − A)/Γ and S = (V − D)/Γ. The measurement error M is the exact-face diagnosis minus d.
- All eight arrays per prefix in terms are **already divided by Γ**, with units s⁻¹. P₁ = `averaging` + `interpolation` + `short` = `R301`. P₂ = P₁ + `long` = `curvature` + `covariance` = `R302`. These are signed leading predictions. Subtract the chosen P from T for the remainder. The forecast is (A + V + F)/Γ + P.
- Within `signs`, the grid is the baseline for every comparison. For `forecast`, retained means a hit, corrected means a missed grid reversal and introduced means a false alarm. The `leading_only` comparison uses d + P. The `with_transport` and `with_stress` comparisons add only T or S to the exact-face diagnosis. The `without_measurement` comparison uses d + T + S. Unresolved pairs are excluded. The separate `transport_signs` compares T to P directly.
- The `terms` summary compares curvature and covariance and evaluates each by itself in place of P₂ in the forecast. Its opposition count excludes terms within 10⁻⁶ s⁻¹ of zero. Comparisons of absolute magnitude use the unrounded values. The `per_s` and `face_m_s2` sections give norms and refinement orders for each angle and pooled over like spacings. Orders use log₂ of successive ratios. Face statistics count distinct bordering faces. The [plotter](../../../physics_first/plot_elliptic_transport.py) reconstructs the map from the archives and checks its marked rates against the pooled examples.

## Checks on daisy

The 170 previous tests and 15 [new tests](../../../tests/test_elliptic_transport.py) passed. Rebuilt all pooled rates and paired counts with area transport. The earlier measurement files for R301, R302 and R304–R311, five array archives and eight plots replayed byte for byte. The two R312 data files and plot also replayed byte for byte. The [timed attribution](resources.txt) took 12.46 s with peak RSS 317,848 KiB and zero reported swaps. Timing is outside the comparisons. Scratch space was in the ignored checkout directory because /tmp was nearly full.

The initial replay shell lacked the exported scratch variable after the first 134 tests. The stationary caller initially omitted the zero-speed area and edge inputs required by R309. The plotter originally matched coordinates by exact equality after a change of units. Supplied the missing inputs and matched within 10⁻¹⁰ mm while requiring a unique patch. A review of component cancellation found that tiny symmetry residuals could appear to oppose each other. Applied the existing sign resolution to this secondary tally and checked it in wider precision. The signed fields, reversal counts and figure stayed unchanged. No threshold was relaxed.
