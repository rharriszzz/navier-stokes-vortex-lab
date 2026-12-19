# R329 · Record of the midpoint pressure check

[Scientific R329](../WATER_MIDPOINT.md) is request R352. **Stopped with exit 1 on the 128² pressure check.** The [plan](PLAN.md) and the limits in the [driver](../../../physics_first/water_midpoint_check.py) remain fixed. The [next task](../../../SESSION_HANDOFF.md#next-task) is a separate investigation of this discrepancy. Do not start another full run as a prerequisite for that investigation.

[First preflight](preflight.txt) · [Successful preflight, 64² output and failure](failure.txt) · [Resources and exit statuses](resources.txt) · [Calculation](../../../physics_first/water_midpoint.py) · [Tests](../../../tests/test_water_midpoint.py)

## Run history

On PC/WSL2 daisy the water interpreter was Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Extended precision for the R294 square has a 64-bit significand. System Python 3.14.4 and Matplotlib 3.10.7 produced the earlier plots. The services used disk scratch because /tmp was nearly full.

1. Replayed [R328 and prerequisites](../r328/REPLAY.md) once in order, including R308 and R309 in the same shell. All 480 targeted tests passed. All 71 earlier outputs matched byte for byte, comparing the R324 reference uncompressed. R325 through R328 each produced `verified 0` with successful commands, timings and peak RSS. The prerequisite service exited zero in 10 min 18.691 s.
2. An initial preflight stopped before measuring the wave. See the [preflight record](#preflight-record). A fresh service ran the corrected preflight, then the wave driver. The 64² mechanical checks finished. Its console line records the combined acceleration RMS in m/s² for full, added, midpoint, the leading prediction, added minus prediction and midpoint minus prediction, in that order.
3. In the next grid the [pressure comparison](../../../physics_first/water_midpoint_check.py#L189) reached the maximum absolute difference between the two binary64 readings. This check follows the full inversion, path, derivative, precision and direct conversion checks. It raised at 1.2390082702040672 × 10⁻⁵ Pa. The driver exited 1 after 15.69 s at 139212 KiB peak RSS. The failed service reported main PID 0 after exit. Inspection found no remaining task process or driver output directory. No numerical rerun followed.
4. The 128² force comparison, 256² mean-state calculation, combined data files, figure and R329 byte replay are absent. The earlier point control uses 129 distinct R320 states on a 256-phase wave. It is separate from the unrun 256² comparison on cell averages.

## What the check compares

Let fl denote conversion to binary64 and let R, J be mean density and shifted internal energy per volume from [R325](../r325/phases.csv). Take ρ₀, e₀ from the decimal ambient solve and compute the following inputs. The direct energy calculation also adds and removes the precise mean kinetic term.

```text
a  = fl(R − ρ₀)                  b  = fl(J/R)
ra = fl(R) − fl(ρ₀)              ea = fl(e₀ + J/R) − fl(e₀)
actual = Liquid.thermo(a, b)[0]
packed = Liquid.thermo(ra, ea)[0]
test   = max |packed − actual|   over all phases
```

Both calls use the same HEOS reference. The outputs are converted back to the exact decimal values of the floats before subtraction. The [absolute maximum routine](../../../physics_first/cell_energy_check.py#L39) reports no index. The last completed check directly before this failure compared actual with the decimal midpoint on unrounded increments. The two differences are separate. Passing one cannot certify the other.

## Reproduction details

These are the commands for the measured preflight and driver inside the user service after the successful prerequisite replay. They document the failed run. A future investigation should preserve the first failure and its limits. The R325–R328 wrapper expects finished archives and has no R329 mode. Running in a new directory with the recorded environment is necessary for a deliberate reproduction.

```bash
set -eu
dir=$(mktemp -d "$PWD/.r329.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
exec >"$dir/run.log" 2>&1
/usr/bin/time -v -o "$dir/preflight.txt" timeout 420 "$wp" -m unittest -v tests.test_water_midpoint.MidpointTests
/usr/bin/time -v -o "$dir/driver.txt" timeout 420 "$wp" -m physics_first.water_midpoint_check "$dir/r329"
```

The [calculation](../../../physics_first/water_midpoint.py) and [checker](../../../physics_first/water_midpoint_check.py) have SHA-256 digests `3a15dc8e2dc688e41f5e3f6e6971f39ea065847078f08c1c1e76859ed1555c62` and `fbecf9e1c9f6fe2c674e257ad8c80621a33b0e6da137eaddffc567ce6c34abbc`. The driver verifies the plan, earlier source and data digests. Console transcripts omit the local checkout prefix. Timings abbreviate the home and scratch paths. The published tests retain the exact preflight class. Unrun archive tests and plotting drafts are excluded.

## Independent checks

* At each distinct mean, re-invert the decimal liquid state. Compare specific energy, pressure and the saved temperature as the starting estimate. Check a compensated 65536 J/kg energy shift and the exact kinetic split.
* Evaluate the [R293 formula](../LIQUID_IMEX.md#recovering-a-small-pressure-change) with centered differences of decimal pressure and energy. Repeat with higher precision and smaller differences. Compare with [Helmholtz series derivatives](../../../physics_first/isobar_curvature.py) at ambient and at midpoint phases 0, n/8, n/4 and n/2. Evaluate the formula separately on rounded relative inputs to isolate direct conversion.
* At the tangent midpoint compare with native HEOS pressure derivatives at fixed specific energy and at fixed density. Independently integrate their contraction with (dr,de) at eight Gauss–Legendre nodes along the straight segment. Recover the temperature at every node from density and energy. Check absolute endpoint pressure and temperature, liquid phase, heat capacity and isothermal compressibility. The implementations share the water model and coefficients.
* On 64² apply the [R328 mechanical checks](../r328/REPLAY.md#independent-checks) to each of the three pressures. Compare with R294 on a full extended-precision square including both seams. Check the force loop, recentered reciprocal density loop, offset invariance, reflection, periodic force and work, local kinetic power, signed addition, mean square budget and the R328 baseline.

## Preflight record

An input inventory check found a 62-character transcription of the R328 phase checksum in the draft driver. Compared the file with the published 326a6f7 version, copied its complete digest and checked all bindings before the first preflight.

The first `tests.test_water_midpoint.MidpointTests` command exited 1 after 1.38 s at 142356 KiB peak RSS. It ran 17 tests with one error and one assertion failure. The service stopped with no active child and no wave driver or grid output. The [timing record](resources.txt) preserves the exit separately.

* The quadratic example with x = −1, y = −1 has p_T = 11 + 6(−2) = −1 at its midpoint. The numerical routine correctly refused that value for liquid water. Use the exact polynomial derivatives at the same tangent location for all six manufactured cases. A regression checks both the refusal and the signed polynomial reading of −2. The liquid positivity requirement and the manufactured inputs are unchanged.
* On uniform water the path integral is zero. The check recorded its distance to the full inversion, which was 1.815868781020842 × 10⁻³³ Pa from ambient. The test had mistaken this distance for the integral itself. Verify exact equality of the path discrepancy, inversion discrepancy and ambient solve residual. Require exact zero from both midpoint readings and the mechanics.

All 18 corrected preflight tests passed before the wave measurement. No tolerance changed.
