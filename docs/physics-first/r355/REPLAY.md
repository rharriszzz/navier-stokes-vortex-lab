# Cubic velocity sampling at the same positions

[Report and figure](../RING_CUBIC.md) · [Preset checks](PLAN.md) · [Inputs](inputs.sha256) · [Cubic rule](../../../physics_first/ring_cubic.py) · [Integration](../../../physics_first/ring_grid.py) · [Measurement](../../../physics_first/ring_grid_check.py) · [Resources](resources.txt)

## Interpolating at a rim point

Retain the [R354 grids and geometry](../r354/REPLAY.md) and the [R353 direct controls](../r353/REPLAY.md). In one axis let t in [0,1] denote fractional position in the cell. The four Lagrange weights for the two bracketing samples and their immediate neighbors, in order −1, 0, 1, 2, are

    −t(t−1)(t−2)/6,   (t+1)(t−1)(t−2)/2,   −(t+1)t(t−2)/2,   (t+1)t(t−1)/6.

Use products of x and z weights on the 16 two-component node velocities. The [independent Cartesian estimate](../r354/REPLAY.md#integrating-through-the-edges) locates each cell by ordered search on the physical axes. It evaluates Newton differences along x then z. With A the first sample, the one-dimensional value is

    A + (t+1)[ΔA + t(Δ²A/2 + (t−1)Δ³A/6)].

On each arc between cell cuts and spline knots the coordinates are cubic in angle. The tensor cubic has degree at most 18 there. Multiplication by a Cartesian derivative gives degree at most 20. Use 12 Gauss nodes for the independent integral and 4, 8 and 12 for the trigonometric geometry. Retain the [R354 numerical tests](../r354/PLAN.md), both ray origins and one-at-a-time changes in source count, radial order, angular order and level tolerance. Record circulation changes from 1,800 mm²/s separately. For either sign, both origins agree on the grid crossing count for each rim. Counts range from 24 to 108. Each rim has two flow reversals.

The sum of absolute weights is 1 + t(1−t) ≤ 5/4. To bound changes between nodes, express the t derivative as a linear combination of the three adjacent first differences. Its coefficients are (3t²−6t+2)/6, 5/6+t−t² and (3t²−1)/6. Their absolute sum is at most 1/3 + 13/12 + 1/3 = 7/4. Thus use (5/4)² times the largest nodal speed and (5/4)(7/4) times the R354 bound from the differences per mm. These supply the derivative bound in the charge for shifts of the zero crossings. The weights can be negative.

## Independent polynomial controls

The [control file](controls.json) checks all sixteen local monomials xⁱzʲ with i,j = 0 through 3 at 228 positions. The maximum discrepancy was below 1.43 × 10⁻¹⁴. Use a displaced ellipse with semiaxes a = 2 and b = 1.5 mm. In coordinates X,Z relative to its center let P = X³Z², Q = X²Z³ and T = X³Z³. Take the planar field (2P−Q+T, 3P+4Q−T). The only even contribution to the divergence is 18 X²Z². In ∂zuₓ−∂xu_z it is −12 X²Z². The area moment of X²Z² is πab (ab)²/24 by scaling the unit disk. Both methods must match 18 times this moment in net and −12σ times it in circulation.

The common factor X²Z² produces multiple zeros at the axes. Evaluate both integrals directly there and after adding (60, −40) mm/s. The shifted field has simple crossings and also tests the one-way integration and drift. All release fields retain the original simple-crossing gates. The largest independent differences on release fields were below 8.10 × 10⁻¹⁰ mm²/s in net, 7.97 × 10⁻⁸ in circulation and 3.18 × 10⁻⁸ in one-way flows. Net numerical sensitivity stayed below 0.000020001 mm²/s. [All settings](budgets.csv) · [Sensitivity](uncertainty.csv)

## What the gains measure

Keep the [signed decomposition](../r354/REPLAY.md#decision-and-cross-checks) with the unaltered correction K and total effect E. The original four-point results supply the old columns of [gains.csv](gains.csv), the [cubic comparison](comparison.csv) the new ones. Let M₀, M₄ and M₁₆ denote the ideal, bilinear and cubic estimates. Compute two gains in percentage points.

    Sampling gain = |100(M₄−M₀)/E| − |100(M₁₆−M₀)/E|
    Final gain    = |100(M₄−E)/E|  − |100(M₁₆−E)/E|

A positive resolved gain favors the cubic rule. Use the full intervals of both terms even when they share inputs. Preserve zero as a possible magnitude if an interval straddles it. Apply the strict quarter-signal test to the gain itself. For [individual rims](rims.csv) the [side gains](side_gains.csv) compare absolute flux errors in mm²/s and absolute percentage errors in circulation. These gains refer only to the stated comparisons. The [R291 restrictions](../r291/PROTOCOL.md) on interpreting contraction still apply.

## Reproduce from the repository root

Use the [recorded versions](resources.txt) and adjust the local interpreter paths for the installation. Keep disk scratch and preserve partial outputs on failure. Exact bytes can vary across platforms. Prior results need only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r355.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..354}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r355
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
prior="$prior tests.test_ring_grid tests.test_ring_grid_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_cubic "$dir/r355"
for name in budgets.csv comparison.csv controls.json rims.csv uncertainty.csv gains.csv side_gains.csv; do
    cmp "$ev/$name" "$dir/r355/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_cubic "$dir/r355" "$dir/cubic.png"
cmp "$ev/cubic.png" "$dir/cubic.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_cubic tests.test_ring_cubic_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
