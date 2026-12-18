# Reproduce the compact correction and its acceleration error

[Scientific R315](../GRADIENT_MOMENTUM.md) is request R335. The [original task](../../../SESSION_HANDOFF.md#historical-r314-gradient-proposal-completed-by-scientific-r315) and [plan](PLAN.md) give the scope and controls. From the repository root first run [R314 and its prerequisites](../r314/REPLAY.md). Use the same shell for R308 and R309, then fresh scratch directories for R310 through R314. Stop on a failed check or a byte mismatch. The new code does not launch the earlier comparisons.

The commands below reproduce the run on PC/WSL2 daisy. Water Python 3.12.16 has NumPy 2.5.5 and a long double significand of 64 bits. The SciPy 1.17.1 directory is machine specific. Omit that export when SciPy is installed in the environment. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Exact PNG and floating-point replay depends on the environment. Use a fresh output directory in ignored checkout space.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r315.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r315
(
  ulimit -v 1572864
  timeout 120 "$wp" -m unittest -v tests.test_gradient_momentum
  /usr/bin/time -v -o "$scratch/solve.txt" timeout 120 "$wp" -m physics_first.gradient_momentum \
    "$scratch/witness.json"
  cmp "$scratch/witness.json" "$ev/witness.json"
  /usr/bin/time -v -o "$scratch/check.txt" timeout 120 "$wp" -m physics_first.gradient_momentum_check \
    "$scratch/witness.json" "$scratch/controls.json"
  cmp "$scratch/controls.json" "$ev/controls.json"
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 120 python3 \
    -m physics_first.plot_gradient_momentum "$scratch/controls.json" "$scratch/tradeoff.png"
  cmp "$scratch/tradeoff.png" "$ev/tradeoff.png"
)
```

## Reading the evidence

- [Elimination](../../../physics_first/gradient_momentum.py) checks the six-response relation before solving. The [witness](witness.json) lists scalar names in coefficient order, the six polarized derivative rows in [table order](../GRADIENT_MOMENTUM.md#a-force-error-that-every-solution-must-have), pivot counts, scalar coefficients and each nonzero term of Qₓ. Each term is [first offset, second offset, signed coefficient]. Use half spacings and exchange axes and components for Qᵧ.
- [Independent verification](../../../physics_first/gradient_momentum_check.py) also accepts the archived witness directly. It checks prerequisite digests, reads the terms without constructing the original coefficient matrix and produces [controls.json](controls.json). The block counts are distinct polynomial coefficients seen in each sum, all zero. The field budgets are for the full momentum and kinetic rates, with ρ = 3, h = 1/2. An empty torque array denotes a periodic input. The force rows are dimensionless horizontal accelerations, with error signed corrected minus exact.
- The two waves use ψ = cos(2x+y+0.37) + 0.35 cos(−x+3y−0.61) and U = (−ψᵧ,ψₓ). In each wave record, `signed` follows the four locations in `points`. Each row gives the horizontal and vertical acceleration errors, the original curl of that error and the reconstructed curl of that error. Center the faces and loops separately. The loop uses the central square in an 11 × 11 patch of cells. Even with reconstruction the maximum reach from its center is 3.5h to an input face center, plus half a face to its endpoint. No measured value uses wrapping.
- Require the [planned orders and precision bounds](PLAN.md). The [figure](tradeoff.png) uses RMS vector error and reconstructed curl error, each divided by its own n = 96 result. It also shows the h = 1 curved-flow example. The displayed reduction factors are rounded.

## Checks on daisy

The 214 prerequisite tests and [15 new tests](../../../tests/test_gradient_momentum.py) passed. R301, R302 and R304–R313 measurements, six array archives, ten figures and both R314 JSON files reproduced byte for byte. The new witness, controls and figure also replayed byte for byte. The tests check all scalar derivatives, signs, support, staggered offsets, compact and periodic identities, both force examples, wave references and orders. Negative controls cover a modified product, a scalar that passes the six responses but misses other moments, a clipped margin and a changed input digest.

[Resources](resources.txt) record 0.09 s for the elimination, 1.24 s for verification and 0.33 s for the figure. Peak RSS was 134,180 KiB with no reported swaps. The home path is abbreviated. Timings are outside the byte checks. No production solver, new vortex comparison or time integration.
