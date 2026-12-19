# Reproduce the moving temperature wave

[Scientific R320](../WATER_TRANSLATION.md) is request R340. From the repository root replay [R319 and its prerequisites](../r319/REPLAY.md) first. Run the R308 and R309 shell blocks together and then R310 through R319 in sequence, each in its own scratch directory. Stop on a failed control, mismatch or resource limit. The new driver checks input digests and runs the [fixed comparison](PLAN.md). It does not launch earlier experiments.

On PC/WSL2 daisy the water interpreter used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Long double had 64 significand bits. System Python 3.14.4 with Matplotlib 3.10.7 produced the figure. Omit the daisy-specific PYTHONPATH export if SciPy is installed directly. Byte comparisons depend on the environment. Use ignored disk space because /tmp is nearly full. Use a fresh output directory.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r320.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r320
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/tests.txt" timeout 180 "$wp" -m unittest -v tests.test_water_translation
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 180 "$wp" -m physics_first.water_translation_check \
    "$scratch/r320"
  for file in controls.json isobar.csv rates.npz; do cmp "$ev/$file" "$scratch/r320/$file"; done
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 180 python3 \
    -m physics_first.plot_water_translation "$scratch/r320" "$scratch/r320/drift.png"
  cmp "$ev/drift.png" "$scratch/r320/drift.png"
)
```

## Reading the evidence

- The [water table](isobar.csv) has phase indices 0 through 128. For cell [j,i] use k = (i+2j) mod n and row min(k,n−k) × (256/n), counting from zero after the header. T is in K, rho in kg/m³ and s in J/kg relative to the decimal ambient energy. The pr and pe columns are pressure derivatives in Pa per kg/m³ and Pa per J/kg respectively, with the other variable held constant. Slope is the derivative of shifted energy density with respect to density at constant pressure in J/kg. The midpoint column is the R293 pressure increment in Pa evaluated on the perturbations. Extra digits retain arithmetic precision for differencing. They carry no claim about the accuracy of physical water properties.
- The [water reference](../../../physics_first/water_isobar.py) samples cosines in extended precision with exact ambient at phase 64. It calls the [decimal Helmholtz evaluator](../../../physics_first/liquid_helmholtz_check.py) for p and e at (ρ,T). The Jacobian gives pₑ = p_T|ρ / cᵥ and pᵣ = p_ρ|T − pₑ e_ρ|T. Independent isobaric solves at temperatures shifted by ±10⁻⁶ K give the tangent. The CoolProp check uses separate pressure-temperature states, analytic pressure derivatives and slope s + p/ρ − cₚ/α, where α is the isobaric expansion coefficient. A density-energy inversion checks the decimal states converted to binary64. The midpoint approximation uses increments relative to the independent ambient state. Only the prescribed pressure enters the comparison.
- The [driver](../../../physics_first/water_translation_check.py) starts with the rational controls and calls the [diagnostic](../../../physics_first/water_translation.py) for each grid. In [controls.json](controls.json), exact results use algebraic units. Origin is [0,0] and peak is an absolute maximum. In grids, rates are in Pa/s and orders are base-two logarithms of consecutive norm ratios. Each [signed array](rates.npz) has a key such as volume_256, rows increasing in y and columns in x. Original, specific and volume are total pressure rates. Volume is also the curvature part. Interpolation adds to volume to give specific. Pressure adds to specific to give original. The [figure](drift.png) closes the y = 0 row by repeating its first sample at 10 cm.
- Scaled checks divide local rate errors, mean rates and differences of patch sums by peak flux with floor one divided by h. Velocity checks use the momentum residual after subtracting speed times face mass rate. Means are signed rates per volume. Seam is the integral over cells with both indices in {−1,0}, per depth, including area. The solver comparison calls R294 slow and fluxes with zero pressure perturbation, viscosity and conductivity, substituting matched kinetic work in both directions. It checks the returned mass, momentum and enthalpy-based energy rates and separately differences both split choices. The largest normalized difference was 4.16 × 10⁻¹⁶ or less.
- Tangent, pressure_difference, reversal, datum, flash and flash_pressure_term are maximum absolute differences in Pa/s. The reference datum shift adds 65536 J/kg to s. The largest change was below 3.33 × 10⁻¹⁰ Pa/s. Pressure_difference compares direct subtraction of two pressure rates with the jump formula. Flash_pressure_term compares jump products using the two independent sets of states. The [archive test](../../../tests/test_water_translation.py) reconstructs all 15 fields from the CSV with 48-digit arithmetic, using only internal energy transfers and the tabulated tangent.

## Arithmetic corrections and verification

Two implementation issues surfaced before evaluating any water rates. The first invocation passed a Fraction scale to NumPy isfinite, which raised TypeError. Kept the exact difference check and converted only the scale for the secondary floating comparison. The standalone rational test then reported a nonzero specific energy balance. Arithmetic means of Python integers in object arrays had used floating division. The peak discrepancy was 2.74 × 10⁻¹¹, and the origin gave 1.757952008942084. Supplying the identical pressure as a Fraction restored the exact result 12601/7168 and zero discrepancy. The regression test checks the scalar types as well as the value. All three rational cases passed before the water calculation. Thresholds and physical inputs stayed fixed.

The 293 prerequisite tests passed. All 22 JSON files, nine array archives and 15 plots through R319 reproduced byte for byte. The [20 new tests](../../../tests/test_water_translation.py) passed. The CSV, JSON, arrays and plot reproduced byte for byte. The final tests took 1.98 s, the driver 16.49 s and plotting 0.35 s. Peak resident memory among the recorded commands was 222364 KiB with zero reported swaps. [Resource records](resources.txt) abbreviate paths and include the two initial exits, the corrected controls and independent archive audit. The audit was incorporated into the final tests. No full historical suite or new time evolution.
