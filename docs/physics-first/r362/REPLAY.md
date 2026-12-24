# From four means per coordinate to a continuous reconstruction

[Report](../RING_RECONSTRUCT.md) · [Preset plan](PLAN.md) · [Inputs](inputs.sha256) · [Reconstruction](../../../physics_first/ring_reconstruct.py) · [Survey and accounting](../../../physics_first/ring_reconstruct_check.py) · [Resources](resources.txt)

## Invert averaging on the cubic space

Keep the [R361 laboratory grids](../r361/REPLAY.md), including orientation, h = 0.5 mm, offsets, release, both signed rims and K. In one dimension let t be position in grid spacings relative to the left end of a cell. The four centers are j = −1,0,1,2. The full reading width is w, ρ = w/h and c = ρ²/24. For a cubic P the mean over the interval of width ρ centered on t is

    Q(t) = P(t) + c P″(t).

This follows from integrating the Taylor polynomial symmetrically about t. If ρ = 0 take the point value. The fourth derivative vanishes, so the inverse is P = Q − c Q″. The four given means specify a unique cubic Q through the four centers. If Lⱼ are the [R355 Lagrange basis functions](../r355/REPLAY.md#interpolating-at-a-rim-point), the weights to recover the value of P are

    Wⱼ(t) = Lⱼ(t) − c Lⱼ″(t)
    (L₋₁″, L₀″, L₁″, L₂″) = (1−t, 3t−2, 1−3t, t).

The second derivative is with respect to t. In physical coordinates c times that derivative is w²/24 times the physical second derivative. Averaging in x and z commutes. The tensor weights Wᵢ Wⱼ therefore invert the square means for every polynomial of degree at most three in each coordinate, including the term cubic in both. This reconstructs a local polynomial for each cell and each component separately.

For an independent solution assemble the four columns of interval means for powers 1, t, t², t³. The rows at each j are (1, j, j²+ρ²/12, j³+jρ²/4). The determinant is the original Vandermonde determinant 12 because the added terms come from earlier columns. Construct the matrix numerically by a two-node Gaussian rule and solve for the inverse. Locate cells by searching the stored physical axes. For node array U and moment matrix M, evaluate the polynomial with coefficient matrix M⁻¹ U M⁻ᵀ. This path uses the [Cartesian spline](../r354/REPLAY.md) for the geometry.

## Continuity and stability

At t = 0 the four weights are (−c,1+2c,−c,0). At t = 1 they are (0,−c,1+2c,−c). The same three physical nodes carry the same weights on the two sides of a join, for arbitrary data. Tensor application preserves continuity in each coordinate. Slopes can jump, so integrals still split at every grid crossing.

The second-derivative weights interpolate linearly between the two adjacent second differences. Their absolute sum is at most four. The one-axis value norm is at most A = 5/4 + 4c. For the derivative of the correction the difference is a third forward difference, a combination of the three first differences with weights (1,−2,1). Thus the bound in terms of first differences per physical spacing changes from 7/4 to B = 7/4 + 4c. The two-axis velocity bound uses A² times the maximum node speed. The gradient bound uses AB times the Euclidean norm of the two maximum first differences per spacing. Use these bounds for the [root strips and drift checks](../r355/REPLAY.md). At full width A = 17/12 and B = 23/12. The larger bound for A means that correcting the footprint can increase sensitivity to node errors.

Use the same numerical and analytic [R361 node charges](../r361/REPLAY.md#controls-at-every-node) with A² replacing (5/4)². The largest sum was below 5.36 × 10⁻⁸ mm²/s. Add both charges to each [integrated quantity](rims.csv) before using the [charged intervals](charged.csv). The R354 sensitivity calculation repeats both origins, all source, geometry, level and quadrature settings, the independent calculation, root refinement, sign and drift tests. [Budgets](budgets.csv) · [Sensitivity](uncertainty.csv)

## Identity and independent checks

Recreate every node via the unchanged R361 calculation and require the [node table](nodes.csv) to match the earlier bytes. Pass each original data array to the new interpolant without copying. Save the SHA-256 digest of both coordinate axes followed by the velocity array, each in little-endian binary64 row-major order. [Identity checks](identity.csv) also include integral repeats with the original interpolant, integrating the signed densities without subdividing at their zeros. The largest repeat discrepancies were below 1.03 × 10⁻¹³ mm²/s for net flow and 3.87 × 10⁻¹² for circulation. Reindex the corrected grid by integer periods and compare the signed evaluations. At zero width every original central flux, circulation and estimate is unchanged. The numerical charges retain both independent comparisons.

[Polynomial controls](controls.json) check all 16 tensor monomials at four widths and four placements and the analytic flow and circulation of a cubic field across both orientations of a displaced circle. Additional tests use arbitrary arrays, joins, drift and first-difference bounds. These checks do not require independent samples from the modeled experiment.

## Comparing before and after

For each trial repeat [the R354 estimate](../r354/REPLAY.md), with both sides’ errors, the original K and the effect E against isolation. Keep the full outward intervals, every product and ratio corner and the magnitude across zero. Subtract the absolute error from 1% and retain a decision only when the maximum endpoint deviation is strictly below one quarter of the central margin magnitude. This rule also applies to signs, denominators and gains. [Full measurements](comparison.csv)

Define each gain as old absolute error minus new absolute error. [Sampling and final gains](gains.csv) use respectively the corrected estimate’s difference from the ideal point-map result and its difference from E, both as percentages of E. [Side gains](side_gains.csv) use deviation from direct flux and percentage deviation from the target circulation, separately. Compare with the [original averages treated as point values](../r361/comparison.csv). At 7 mm and p = 0, q = 1/2 with 0.5 mm squares, the new signed error interval runs from 0.9720226% to 0.9750282% approximately. Its margin 0.0264746 points has maximum deviation about 0.0015028. All 36 finite placements and widths passed. Intermediate placements are a separate question. Preserve the [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the recorded installations on daisy and disk scratch. Compare the nine CSV files, control data and figure byte for byte including numerical and rendering details.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r362.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..361}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r362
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
prior="$prior tests.test_ring_offsets_archive tests.test_ring_transfer tests.test_ring_transfer_archive"
prior="$prior tests.test_ring_average tests.test_ring_average_archive tests.test_ring_windows"
prior="$prior tests.test_ring_windows_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_reconstruct_check "$dir/r362"
for name in budgets.csv charged.csv comparison.csv gains.csv identity.csv nodes.csv rims.csv side_gains.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r362/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_reconstruct "$dir/r362" "$dir/reconstruct.png"
cmp "$ev/reconstruct.png" "$dir/reconstruct.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_reconstruct tests.test_ring_reconstruct_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
