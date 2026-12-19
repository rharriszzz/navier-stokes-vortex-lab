# Reproduce the pressure budget on identical cell averages

[Scientific R326](../WATER_TRANSPORT.md) is request R348. Start at the repository root. Follow [R325 and its prerequisites](../r325/REPLAY.md) first, from R308 through R325 in order with R308 and R309 in the same shell. Then run R326 below. Stop at the first failed prerequisite, independent control, unresolved contradiction or resource limit. Check the owner and any open workload before starting. Neither diagnostic runs a time step.

## Keeping the completion record

In R347 the outer shell returned 143 while the R325 driver and its timeout were still active. The [original evidence](../r325/resources.txt) records an empty timing file and subsequent matching outputs. The status is consistent with termination by SIGTERM. The evidence does not identify a sender or establish what happened in the chat client. No historical exit or timing value can be reconstructed from those matching files.

The [replay script](../../../physics_first/replay_water.sh) runs tests, driver, data comparisons, plot and image comparison in a fresh directory. Each measured command retains the original 420 s timeout and 1,536 MiB address space ceiling. GNU time must report elapsed time, peak RSS and exit zero for each. The script atomically renames a final result file after checking the figure. Only `verified 0` in the fresh directory means success. An earlier failure records the stage and status when the shell can still write. A missing record is inconclusive. Check the service, its processes and logs before any further action.

On PC/WSL2 daisy a transient systemd user service owns the shell, timer and children independently of the waiting terminal. No automatic restart or scheduling is involved. An interrupted waiting client can reconnect to the evidence in the printed directory. Inspect the unit with `systemctl --user status UNIT` while active. A finished unit can disappear. Use the saved result and timing files. Do not start another copy on a lost connection.

The [wrapper tests](../../../tests/test_replay_water.py) use stand-ins, including a driver that creates both expected files and exits 143. They also check bad data, a bad figure, success and refusal to reuse a directory. A separate disconnect exercise terminated only the waiting client during a three-second pause in a stand-in driver. Its user service completed the three measured stages and comparisons independently.

## Commands on daisy

Water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0 measured the rates. System Python 3.14.4 with Matplotlib 3.10.7 generated figures. Use the host's water interpreter and omit the extra SciPy path if already installed there. Byte comparisons depend on this environment. Use disk scratch because /tmp was nearly full on daisy.

```bash
set -eu
scratch=$(mktemp -d "$PWD/.r326.XXXXXXXX.out")
export TMPDIR="$scratch"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
scipy="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
(ulimit -v 1572864; timeout 420 "$wp" -m unittest -v tests.test_replay_water)
unit="water-${scratch##*/}.service"
echo "$unit $scratch"
systemd-run --user --wait --unit="$unit" --working-directory="$PWD" \
  --setenv=PYTHONPATH="$scipy" --setenv=WATER_PYTHON="$wp" \
  /bin/bash physics_first/replay_water.sh r326 "$scratch/run"
grep -Fx 'verified 0' "$scratch/run/result"
```

For a foreground shell with GNU time and timeout and no user service, substitute `PYTHONPATH="$scipy" WATER_PYTHON="$wp" bash physics_first/replay_water.sh r326 "$scratch/run"` for the systemd-run command. Keep that shell connected and check the same result file.

## Read the fields

The [driver](../../../physics_first/water_transport_check.py) checks the [plan](PLAN.md), earlier source and data by digest. The [calculation](../../../physics_first/water_transport.py) and [tests](../../../tests/test_water_transport.py) use the same row ordering as the [R325 input](../r325/phases.csv). A phase k represents the n cells with (i+2j) mod n = k. Join [phases.csv](phases.csv) on n and phase. No R320 pressure rate is read into the budget.

* `reference`, `centered`, `transport` are the exact motion of the means, the centered estimate, and centered minus exact. All are inferred pressure rates in Pa/s. Suffixes `_x` and `_y` give signed contributions. Prefix `leading_` gives the prediction and suffix `_gap` the measurement minus that prediction.
* `p_R` and `p_J` are pressure derivatives at fixed J and fixed R in the R325 energy datum. Multiply them by `rho_rate_x` in kg/m³/s and `I_rate_x` in W/m³ respectively and add for the horizontal centered pressure rate. Repeat for y. For the reference use half of each R325 rate for each direction. Columns `density` and `energy` give these two products for the total transport error. The sum survives a change in the energy datum. The two individual terms can change.
* In [controls.json](controls.json) extrema, signs and indices count phases. Orders use log₂ of consecutive RMS ratios when both magnitudes exceed 10⁻⁵ Pa/s. A null denotes an unavailable order. The same floor applies to sign comparisons. Values in `relative` divide the RMS gap by the measured RMS. The cross term is twice the phase mean of reference times transport in (Pa/s)². For each projected share, divide the mean product of that contribution and the centered rate by the mean square of the centered rate.

## Independent calculations

For each scalar, [R325](../r325/REPLAY.md#integrals-over-one-square) obtained the exact rates by integrating both pairs of faces. Equal directional rates here follow from the plane wave and u = 2v. Recheck both using Fourier coefficients of the independent R320 table. A mode of index ℓ has square factor Aℓ = sinc(πℓ/n) sinc(2πℓ/n). Differentiate it analytically for the reference. For the leading error, project the two **unfiltered** third derivatives at the center using R320's pressure derivatives. This checks the chain rule calculation using higher derivatives of Helmholtz energy.

The manufactured isobar is G(r) = 3r+5+cr² and the pressure law is p₀+J−G(R). Use r = 4+cos θ, c = 0 or −2. In direction m = 1 or 2, write α = 2πm/n. The independent predictions follow by applying the exact and discrete differentiation factors to cos θ and cos 2θ. With speed w, the common factor is cw sin(2θ)/h.

```text
reference / common factor = α (A₂ − A₁²)
centered  / common factor = A₂ sin(2α)/2 − A₁² sin α
```

Multiply through at zeros. The affine case gives zero pressure rate with either rule. Also check a constant state, uniform water, a literal two-dimensional square including both seams, direct neighbor differences and opposite deposits at each face. Check the kinetic split with constant physical pressure work and all periodic inventories. Changing the energy variable by 65536 R and reversing velocity test two different invariances.

At each distinct mean use the R325 liquid inversion and pressure derivatives. Check phase, temperature, pressure and partial derivatives by independent HEOS flashes. Compare centered rates with their binary64 projections. Separately invert pressure at the mean plus and minus 10⁻¹⁰ s times each of four rate vectors, the centered total, the two directional errors and their sum. These are symmetric derivative probes at a single instant. Both implementations use the same liquid parameters. Discrepancies check the computations and do not quantify property uncertainty.

## Reflection check during development

The first R326 driver exited 1 after 6.42 s during the input symmetry check, before any grid pressure budget was produced. The index min(k, (−k) mod n) maps a phase into the first half of the wave. Using it as the opposite phase compared every rate in the first half with its own negative. With half the saved R325 energy rate, that mistake gives the reported 65,473,113.01451371 W/m³ residual on 64². A separate decimal sum directly from the CSV gave zero for every pair k, −k on all three grids.

The corrected check compares k with (−k) mod n on the full wave before reusing a thermodynamic derivative for equal states. A regression exercises a nonzero odd rate and detects isolated corruptions on either side and at the midpoint. All 16 initial transport tests passed with this change. No input, prediction, tolerance or resource limit changed. The [timing record](resources.txt) preserves the failure.

## Precision across the three grids

| Independent comparison | Largest absolute difference, rounded up |
|:---|---:|
| Uniform, affine and quadratic pressure rates | 3.18 × 10⁻¹⁷ |
| Mean density and energy against Fourier integration | 3.12 × 10⁻¹⁹ kg/m³ and 5.75 × 10⁻¹² J/m³ |
| Reference rates against Fourier derivatives | 8.28 × 10⁻¹⁸ kg/m³/s and 1.80 × 10⁻¹⁰ W/m³ |
| Pressure budget closure in either direction or their sum | 2.51 × 10⁻⁴⁹ Pa/s |
| Change in any pressure rate after the datum shift | 1.57 × 10⁻⁴⁶ Pa/s |
| Centered rate against symmetric inversions | 1.09 × 10⁻¹⁵ Pa/s |
| Transport error against symmetric inversions, including both directions | 2.75 × 10⁻²² Pa/s |
| Leading transport term against Fourier third derivatives | 1.63 × 10⁻¹¹ Pa/s |
| HEOS pressure and centered rate | 0.000130 Pa and 0.000060 Pa/s |

The 448 phases include 227 distinct mean states counting each grid separately. The 56-digit calculation recovered all saved pressures and temperatures at working precision. The largest relative difference between HEOS and decimal pressure derivatives was below 1.04 × 10⁻¹¹. Direct differences, opposing face receipts, periodic totals and the kinetic split agreed to within 3 × 10⁻⁴⁶ in their SI units. Reversal negated all pressure rates. A separate [archive check](../../../tests/test_water_transport.py) recomputes signed rates in both directions with the saved pressure derivatives, both scalar rates, and the R325 data.

## Completed runs

All 411 prerequisite tests, four completion tests and 21 transport tests passed. All 62 prerequisite outputs and three R326 outputs matched byte for byte, comparing the R324 reference JSON after decompression. The [timing records](resources.txt) show a clean R325 driver exit after 144.06 s at 139280 KiB peak RSS. The corrected R326 driver took 84.08 s at 139452 KiB. Its repeat took 83.60 s. Both replay scripts reached `verified 0`. The original R347 gap remains documented separately.
