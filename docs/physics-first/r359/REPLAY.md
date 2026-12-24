# Carrying the cubic-grid bound to six more releases

[Report](../RING_TRANSFER.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Releases and direct integrals](../../../physics_first/ring_transfer.py) · [Enclosures and checks](../../../physics_first/ring_transfer_check.py) · [Resources](resources.txt)

## What changes

Use the nine entries in the [release archive](../ring-experiment/sensitivity.csv). The nominal case fixes K. Keep the radius of 15 mm and the physical viscosity unchanged. The two gaps and nominal use the [R358 result](../r358/comparison.csv) unchanged. Each of the six other cases changes exactly one parameter from nominal. For the two circulation changes scale both rings together. For changes of core scale or tilt change both rings equally. Measure the signed half-circulation outlines on the left ring.

Verify each row of the [perfect-map comparison](../r353/comparison.csv) against its release, role, correction and [R349 effect](../r349/rates.csv). E is the total area rate on the facing side of the pair minus the corresponding isolated rate. Verify the original ideal estimate K(F−B), with F,B the facing and far outward fluxes, and the residual and signed percentage. Both components of the grid velocity are in the laboratory frame at y = 0. No out-of-plane value or viscosity observation enters the estimate.

## Enclosing the entire translation plane

Keep the [R354 contour and flux controls](../r354/REPLAY.md), the [cubic interpolant](../r355/REPLAY.md) and h = 0.5 mm. On each side reconstruct the two origins and all direct refinements. Confirm net flux against the archive, signed vorticity, component separation and convexity. For all these paths require the Fourier radius bound plus displacement from the line center plus 2h to fit in the 3 mm half width. The least clearance was 0.08228 mm rounded down. The maximum mismatch over the off-node velocity checks was below 1.03 × 10⁻¹² mm/s. [Controls](controls.json)

Recompute the [R357 velocity remainder and mixed bound](../r357/REPLAY.md#a-uniform-velocity-approximation-on-each-patch). At spatial order n the dependence of the remainder on strength Γ and core width a is proportional to Γ a⁻⁽ⁿ⁺²⁾. At n = 32 the 1.8 mm core raises the remainder to about 8.224 × 10⁻¹¹ mm/s while the 2.2 mm core reduces it to about 8.953 × 10⁻¹⁴. Reuse the verified rational cubic mode bounds. Retain both mixed sampling and four-term interaction calculations in the [312 budgets](joint_budgets.csv), [9,408 terms](joint_terms.csv), [sensitivity](joint_uncertainty.csv) and [rim results](joint_rims.csv). Only the mixed sampling allowance enters the estimate here.

For each side follow the [R358 signed response and error derivation](../r358/REPLAY.md#four-allowances-for-one-axis). Use 32,768 equally spaced knots per axis and 65,536 angular samples per fine response. Verify the bandwidth of the normal coefficients, repeat the shifted angular calculation with the independent transform and retain the same refinements. The largest one-axis allowance on one side was below 0.00006441 mm²/s. The maximum independent split-integral discrepancy at the eight common knots was below 7.04 × 10⁻⁹ mm²/s. [Charges](axis_charges.csv) · [Independent probes](axis_probes.csv) · [Budgets](axis_budgets.csv) · [Sensitivity](axis_uncertainty.csv)

For each coordinate subtract the far response from the facing response at each common knot before taking extremes. [Sectors](axis_sectors.csv) retain all minima and maxima over 256-knot blocks. The [one-axis ranges](axis_ranges.csv) convert signed changes by 100K/E, reversing endpoints because E is negative. Start with the perfect-map percentage. Add the separate signed extremes for the two axes and expand by the sum of the two axis charges and the R357 mixed allowance once. Propagate both sides’ sensitivities, the full factor and denominator intervals, product and quotient corners, and magnitude across zero. Use outward rounding for arithmetic. Subtract the larger absolute endpoint from 1. Require positive margin with maximum deviation strictly smaller than one quarter of magnitude. Use that same strict resolution test for signs and denominators. [All nine comparisons](comparison.csv)

The narrowest margin among the six new cases is at 35° tilt. Its signed interval is on the negative side of zero. At core width 2.2 mm the lower endpoint is slightly positive even after sensitivity, but its sign does not meet the quarter-signal standard. No direction is assigned to it. All nine margins meet the standard. The mathematical envelopes apply to the represented paths and velocities. The independent refinements quantify sensitivity of the link to the model. There is no claim of formal interval certification of the floating-point pipeline.

## Independent direct measurements

At all four pairs of zero and half-cell shifts, evaluate velocities directly from each Gaussian line source on the required laboratory grid. Split the angular integrals at both sets of grid lines. Compare the Fourier radius with four-point Lagrange interpolation against the 512-ray Cartesian spline with Newton interpolation. Retain the original resolution sweeps, signed circulation, area, level, drift, root and one-way closure controls. Verify integer reindexing at 128 rim points. [Grid budgets](grid_budgets.csv) · [Numerical charges](grid_uncertainty.csv) · [Rim totals](grid_rims.csv)

Independently integrate the signed mixed contribution at these placements on each side. Compare 8 and 12 Gaussian nodes per piece and both local expansions. Rebuild the measurement as exact flux plus both one-axis changes plus this signed contribution. Both methods include their own uncertainties. The largest central discrepancy over [48 rim measurements](checks.csv) was below 7.91 × 10⁻⁹ mm²/s. All [24 corrected readings](samples.csv) were within 1.56 × 10⁻⁸ mm²/s. The measured intervals fit the enclosures.

## Separate check from circulation scaling

If both strengths are multiplied by s > 0 at fixed geometry, the initial velocity and vorticity both scale by s by linearity of the release field. The vorticity level enclosing half the circulation also scales by s, keeping the locus unchanged. Every linear interpolation and fixed-outline flux scales by s. This applies also to the signed mixed contributions and to minima and maxima of signed changes at the same phase knots.

For the reference effect retain the split from [R349](../r349/rates.csv). In the initial vorticity equation the velocity contribution scales by s² and the viscous contribution by s. The circulation condition on the moving outline is linear in its level rate and in the time derivative of the field. Dividing by the normal vorticity gradient, which scales by s, gives the corresponding area-rate contributions proportional to s and independent of s, respectively. Thus E(s) = s E_flow(1) + E_viscous(1). The direct flux part follows the same scaling from its line integral. The small viscous difference at nominal is about +0.000406532 mm²/s.

Each strength gives two reference terms, two perfect-map fluxes, four one-axis extrema, eight measured grid fluxes and eight signed mixed observations. The largest of these [48 discrepancies](scaling.csv) was below 4.02 × 10⁻¹³ mm²/s. These checks use the original [nominal grid measurements](../r355/rims.csv), [mixed observations](../r357/observations.csv) and [axis ranges](../r358/ranges.csv). No physical error threshold was adjusted. Preserve the [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the recorded daisy numerical environment and disk scratch. Byte comparisons include the full tables, control report, per-array checksums and figure. Reproduction paths identify the local installations.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r359.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..358}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r359
sha256sum -c "$ev/inputs.sha256"
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius"
prior="$prior tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections"
prior="$prior tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive"
prior="$prior tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material"
prior="$prior tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive"
prior="$prior tests.test_ring_exchange tests.test_ring_exchange_archive tests.test_ring_spin"
prior="$prior tests.test_ring_spin_archive tests.test_ring_partition tests.test_ring_partition_archive"
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape"
prior="$prior tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive"
prior="$prior tests.test_ring_onset tests.test_ring_onset_archive tests.test_ring_sides"
prior="$prior tests.test_ring_sides_archive tests.test_ring_far tests.test_ring_calibration"
prior="$prior tests.test_ring_calibration_archive tests.test_ring_map tests.test_ring_map_archive"
prior="$prior tests.test_ring_grid tests.test_ring_grid_archive tests.test_ring_cubic"
prior="$prior tests.test_ring_cubic_archive tests.test_ring_phase tests.test_ring_phase_archive"
prior="$prior tests.test_ring_mixed tests.test_ring_mixed_archive tests.test_ring_offsets"
prior="$prior tests.test_ring_offsets_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_transfer_check "$dir/r359"
for name in axis_budgets.csv axis_charges.csv axis_probes.csv axis_ranges.csv axis_sectors.csv axis_uncertainty.csv checks.csv comparison.csv grid_budgets.csv grid_rims.csv grid_uncertainty.csv joint_budgets.csv joint_rims.csv joint_terms.csv joint_uncertainty.csv samples.csv scaling.csv controls.json; do
    cmp "$ev/$name" "$dir/r359/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_transfer "$dir/r359" "$dir/transfer.png"
cmp "$ev/transfer.png" "$dir/transfer.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_transfer tests.test_ring_transfer_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
