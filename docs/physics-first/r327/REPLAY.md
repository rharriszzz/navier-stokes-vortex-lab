# Reproduce the energy transport comparison

[Scientific R327](../WATER_ENERGY.md) is request R349. Start at the repository root and follow [R326 and its prerequisites](../r326/REPLAY.md) once in order. Keep the R308 and R309 commands together. Require each comparison and both R325 and R326 completion records. If a record is missing or a check fails, preserve the directory, inspect the service and its logs and stop before the next calculation. The [driver](../../../physics_first/water_energy_check.py) verifies the [plan](PLAN.md) and the bound inputs. It does not run the prerequisites.

## Replay on daisy

Numerical checks use Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. The plot uses system Python 3.14.4 and Matplotlib 3.10.7. Byte matches depend on that environment. Use disk scratch on daisy because /tmp is nearly full. Use the local water interpreter and set scipy to an empty string if it already has SciPy.

```bash
set -eu
scratch=$(mktemp -d "$PWD/.r327.XXXXXXXX.out")
export TMPDIR="$scratch"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
scipy="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
unit="water-${scratch##*/}.service"
echo "$unit $scratch"
systemd-run --user --wait --unit="$unit" --working-directory="$PWD" \
  --setenv=PYTHONPATH="$scipy" --setenv=WATER_PYTHON="$wp" \
  /bin/bash physics_first/replay_water.sh r327 "$scratch/run"
grep -Fx 'verified 0' "$scratch/run/result"
```

The [replay script](../../../physics_first/replay_water.sh) refuses to reuse a directory. It times the [tests](../../../tests/test_water_energy.py), calculation and [plot](../../../physics_first/plot_water_energy.py) separately, checks status and counters and compares both data files and the figure. A lost waiting client can reconnect to the running service and the printed directory. Follow the [R326 recovery procedure](../r326/REPLAY.md#keeping-the-completion-record). For a connected foreground shell without a service manager, use `PYTHONPATH="$scipy" WATER_PYTHON="$wp" bash physics_first/replay_water.sh r327 "$scratch/run"` in place of systemd-run. Require the same result file.

## Reading the evidence

Join [phases.csv](phases.csv) to [R325](../r325/phases.csv) and [R326](../r326/phases.csv) on n and phase. Each row represents n cells of the periodic square. At center (ih,jh) the phase index is (i+2j) mod n. The section y = 0 visits every phase once. The [calculation](../../../physics_first/water_energy.py) retains signed fields in SI units.

* The prefixes `volume_` and `specific_` identify numerical minus exact rates. The prefix `change_` gives specific minus volume. The quantities `power`, `pressure` and `per_kg` are the errors in the rates of J (W/m³), inferred pressure (Pa/s) and J/R (W/kg). The pressure reference includes the [motion of the means](../WATER_AVERAGES.md).
* Suffixes `_x` and `_y` give the two directions. Unsuffixed errors are their sums. Prefix `leading_` gives the order h² prediction and suffix `_gap` gives measured minus predicted. The `density_term` and two `energy_term` columns give the pressure contributions in the original datum.
* Each `flux_change` is the signed energy flux difference in W/m² across the positive face, including speed. Each `mass_error` is the shared density rate error in kg/m³/s. Each `specific_rate` is the actual internal power per volume with the specific rule. For the volume rate use R326's `I_rate` columns. The exact directional powers are each half of R325's `I_rate`.
* [controls.json](controls.json) gives RMS, extrema, indices, signs and orders. Orders use log₂ of consecutive RMS ratios. Null indicates an unresolved order. The relative discrepancy divides the RMS of the signed gap by the measured RMS. In a comparison of two fields, smaller and larger count where the second magnitude falls below or exceeds the first by more than the floor. Ties and unresolved signs are separate counts. The indices in `worse_with_better_pressure` locate reductions in absolute pressure error that coincide with increases in absolute energy error.
* The three `pressure_ms` entries give changes in mean square added pressure rate, in (Pa/s)². The energy entry is the change in mean square of the energy contribution, the cross entry the change in twice its mean product with the density contribution. The common density square cancels.

## Independent checks

A literal periodic square checks the two-dimensional fluxes. On the phase array, deposit each face flux with opposite signs in the two cells and compare with the local divergence. Independently difference the product of the density and specific energy jumps. Reverse both speeds. Recompute in 72 digits from the same saved means to check arithmetic separately from property uncertainty. Adding 65536 R to J changes A by −65536 B. It leaves the flux difference, the error in the rate of J/R and the added pressure rate unchanged.

For the analytic controls take r = 4 + d cos θ and I = 3r + b + cr² with p = p₀ + J − (3R + b + cR²). Write Fₗ for the [square average factor](../r325/REPLAY.md#integrals-over-one-square) of harmonic ℓ. Then R = 4 + dF₁ cos θ and

```text
V = d² [(1 + F₂ cos 2θ)/2 − (F₁ cos θ)²]
S = 3 + cR + (b + cV)/R.
```

Use this closed form independently of the quadrature and face products. For c = 0 the volume pressure error vanishes. A nonzero intercept b makes the specific flux differ from it by w b (ΔR)²/(4RₗRᵣ). This also checks the sign convention. Both fluxes agree for constant S and for uniform states.

Use the R320 isobar table to expand r, I and s in three cosine series. Apply the square average factors to r and I to check R325 means and rates. Use unfiltered derivatives for the leading terms. Check the derivative of s independently by differentiating I = rs twice. Check the volume pressure prediction against the R326 isobar chain rule.

The R326 replay checks the differential by symmetric liquid inversions along the volume transport directions. R327 isolates the change with two more inversions at each distinct mean, holding R fixed and perturbing J by ±10⁻¹⁰ s times the energy rate difference. These are derivative probes at one instant. Independently recover the liquid state and the specific rule's pressure rate with HEOS. The two implementations share the water model.

## Verification across all three grids

| Independent comparison | Maximum absolute difference, rounded up |
|:---|---:|
| Manufactured pressure change | 1.37 × 10⁻¹⁹ |
| Jump formula for the face flux difference | 4.90 × 10⁻⁵⁰ W/m² |
| Incoming minus outgoing jump products for the rate difference | 1.64 × 10⁻⁴⁶ W/m³ |
| Pressure budget versus R326 | 5.01 × 10⁻⁴⁹ Pa/s |
| Pressure rate after shifting the energy datum | 1.44 × 10⁻⁴⁶ Pa/s |
| Rate per kilogram after shifting the datum | 1.23 × 10⁻⁴⁸ W/kg |
| Fourier reference, density rate and energy rate | 8.28 × 10⁻¹⁸ kg/m³/s and 1.80 × 10⁻¹⁰ W/m³ |
| Pressure rate change versus symmetric inversions | 5.11 × 10⁻²³ Pa/s |
| Independent leading power change | 3.34 × 10⁻²⁰ W/m³ |
| Volume pressure prediction versus R326 | 1.30 × 10⁻¹¹ Pa/s |
| HEOS pressure and specific rule's pressure rate | 0.000130 Pa and 0.000060 Pa/s |

All 227 distinct mean states, counting each grid separately, remained on the liquid branch. Relative derivative discrepancies were below 1.04 × 10⁻¹¹. Across the 448 phases the 72-digit repeat differed by less than 1.78 × 10⁻⁴⁴ in the checked SI quantities. Reversal negated the rates. The largest residual for deposits, kinetic subtraction and periodic inventories was below 2.69 × 10⁻⁴⁶.

All 436 earlier and 23 new tests passed. The 65 prerequisite outputs and three R327 outputs matched byte for byte, comparing the R324 water table uncompressed. The R325, R326 and R327 replays each recorded `verified 0`. The [timing summary](resources.txt) gives GNU time measurements for the original R327 calculation and the independent repeat. The four wrapper tests also passed again after adding R327 to the command mapping.
