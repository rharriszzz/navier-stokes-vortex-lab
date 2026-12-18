# Reproduce the compact momentum contradiction

[Scientific R314](../COMPACT_MOMENTUM.md) is request R334. The [original question](../../../SESSION_HANDOFF.md#historical-r313-compact-correction-proposal-completed-by-scientific-r314) and [plan](PLAN.md) fix the family, scope and independent checks. Start at the project root. First repeat the [R313 replay](../r313/REPLAY.md) and its linked prerequisites. Run the R308 and R309 blocks together, then the blocks for R310 through R313. Stop on any mismatch. The R314 tests check digests of the plan and R313 measurements. The elimination and independent verifier do not run the earlier experiments.

The commands below are for PC/WSL2 daisy with water Python 3.12.16, NumPy 2.5.5 and SciPy 1.17.1. The SciPy directory is machine specific. Omit that export with SciPy in the environment. Use a fresh directory. Both programs refuse to overwrite outputs. Resource bounds apply separately to each new command.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r314.XXXXXXXX.out")
export TMPDIR="$scratch"
ev=docs/physics-first/r314
(
  ulimit -v 1572864
  timeout 120 "$wp" -m unittest -v tests.test_compact_momentum
  /usr/bin/time -v -o "$scratch/solve.txt" timeout 120 "$wp" -m physics_first.compact_momentum \
    "$scratch/certificate.json"
  cmp "$scratch/certificate.json" "$ev/certificate.json"
  /usr/bin/time -v -o "$scratch/check.txt" timeout 120 "$wp" -m physics_first.compact_momentum_check \
    "$scratch/certificate.json" "$scratch/controls.json"
  cmp "$scratch/controls.json" "$ev/controls.json"
)
```

Exit zero on both commands means the incompatibility was reproduced. A failed calculation or failed check is not evidence of incompatibility.

## Check the result independently

The [elimination](../../../physics_first/compact_momentum.py) uses the Python standard library. The [checker](../../../physics_first/compact_momentum_check.py) can also take the saved [certificate](certificate.json) directly. It does not import the elimination code. For a manual check see the [six responses](../COMPACT_MOMENTUM.md#six-responses-that-cannot-agree) and [zero identity](../COMPACT_MOMENTUM.md#a-direct-check-of-the-zero).

Each entry of `weights` is [signed rational multiplier, equation label]. The solver multiplies the original equations by these weights and adds them. No rounding is used.

- A site is [component, x, y] with component 0 for u and 1 for v. Coordinates are **half spacings** from the first labeled site. Products are unordered. Repeated sites represent powers. For work the label is the three sites of the cubic monomial. Try each distinct site as the output of Q, then take the other two as the inputs.
- For force the label is [output component, pair]. For torque it is a pair. Place the inputs at the given sites and enumerate all output faces within the allowed square of both inputs. The torque multiplier for an x force is −y, and for a y force it is +x, about the first input in half spacings. The shorter proof uses a different origin and whole spacings. Force cancellation permits either origin.
- For degrees one and three, each label gives two stream monomials as [x exponent, y exponent]. For their sum and the individual inputs the checker integrates the velocity and acceleration using [R312 polynomial integrals](../../../physics_first/transport_moments.py), then calls [R301](../../../physics_first/flux_work.py) on a 5 × 5 patch with h = 1 and ρ = 3. Only the central rate enters. Repeat with axes exchanged, including face locations. The right side is the weighted sum of exact minus R301 cross terms.
- The checker combines the left sides on each raw product and applies all four signed reflections with multiplicity. Each nonzero projection spans one of the permitted coefficient directions. This tests all 210 directions without the solver's orbit representatives. The [controls](controls.json) also count 861 exact comparisons against the short proof and give the six signed contributions before weighting. The contradiction is zero on the left and one on the right.

## Verification on daisy

All 201 prerequisite tests and [13 new tests](../../../tests/test_compact_momentum.py) passed. R301, R302 and R304–R313 measurements, six array archives and ten figures replayed byte for byte. Both R314 JSON files reproduced byte for byte. The tests check all 28 polynomial targets, reflection coverage, signs, repeated sites, moment arms, sparse elimination, the original equations, and rejection of missing work, force or torque rows, an altered target weight and an altered prerequisite digest.

[Resource measurements](resources.txt) show 0.08 s and 15,920 KiB peak RSS for elimination, 0.82 s and 133,224 KiB for verification, with zero reported swaps. The command lines abbreviate the home and scratch paths. Timings are outside the byte comparisons. No feasible witness exists, so the witness-only compact and periodic experiments in the plan do not apply. No pressure or stress change, new vortex comparison, solver change or time integration.
