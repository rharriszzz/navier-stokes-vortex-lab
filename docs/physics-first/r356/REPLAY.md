# Translating a common grid across the known rims

[Report and figure](../RING_PHASE.md) · [Preset rules](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_phase.py) · [Plot](../../../physics_first/plot_ring_phase.py) · [Resources](resources.txt)

## Inputs, units and periodicity

Use the [R355 cubic interpolation and derivative bounds](../r355/REPLAY.md), [R354 geometry and quadrature](../r354/REPLAY.md), [R353 direct map](../r353/REPLAY.md) and the same three releases. The two rims on the paired left ring at y = 0 have opposite normals. Each encloses half the original 3,600 mm²/s. At spacing h = 0.5 mm, nodes have coordinates h(m+p,n+q) in laboratory x,z for integers m,n. Use p = i/8, q = j/8 with i,j from 0 through 7. Replacing p,q by p+3,q−2 and m,n by m−3,n+2 leaves every node unchanged. Check this explicitly and compare the Lagrange and Newton readings at 128 rim points on each of the 24 repeated rims. The largest discrepancy was below 1.14 × 10⁻¹³ mm/s.

In [budgets.csv](budgets.csv) and [rims.csv](rims.csv), repeat identifies the original offsets in {0,0.5} on each axis. Added means one or both lie between those positions. The larger set includes the earlier observations. To save work, cache the intersections for a single coordinate grid on a given curve. For a fixed rim the x crossings depend only on p and the z crossings only on q. Merge both lists at each placement. For each origin and both integration methods compare the cached list against solving both coordinates together at zero shift. Every angular difference was zero.

## Independent checks

Repeat the [direct controls](controls.json) on each sign and origin. Check both velocity interpolation methods on grids with known polynomial fields. For every new and repeated placement retain the two independent integrations at the cell cuts, both origins, signed area, level at quadrature, true and interpolated circulation, one-way flows, drift and changes in source count, radial order, angles, level tolerance and Gauss order. The [numerical charges](uncertainty.csv) and thresholds are unchanged. For each earlier placement check both nets, circulation and one-way flows within their floors and combined sensitivities, then the corrected estimate, decision and reference intervals. All shared numbers on the 12 repeated comparisons and 24 repeated rims matched exactly.

There are 384 measured rims and 768 fine determinations. The maximum signed level discrepancy relative to the level at integration points was below 1.10 × 10⁻¹⁴. The independent grid and flow crossing shifts stayed below 5.71 × 10⁻¹⁰ and 7.73 × 10⁻⁸ rad respectively. Net, circulation and one-way differences were below 8.10 × 10⁻¹⁰, 7.97 × 10⁻⁸ and 3.18 × 10⁻⁸ mm²/s. Drift changed net and circulation by less than 1.14 × 10⁻¹² mm²/s. The maximum net sensitivity was below 0.000020001 mm²/s.

## Is one axis enough to predict the other?

Keep the [signed percentages and margin rules](../r354/REPLAY.md#decision-and-cross-checks). Use the full interval of each corrected estimate, including the uncertainty in K. At each position compare the x change at that z position with the x change at zero z offset.

    I(p,q) = [M(p,q) − M(p,0)] − [M(0,q) − M(0,0)]

The [comparison](comparison.csv) stores interaction in mm²/s and interaction_pct = 100 I/E in percentage points. E is the negative change in the total facing area rate relative to the isolated ring. Include all four errors even if some estimates recur. Keep all quotient endpoints. A resolved sign needs numerical sensitivity strictly below one quarter of the magnitude. The largest absolute central interaction was 0.00008024 points after rounding upward. All 192 interaction signs are unresolved, including the exact zero identities when one axis stays at the origin. The largest magnitude including both endpoints is below 0.00545 points. Retain the [R291 limits](../r291/PROTOCOL.md). The discrete table has no information about extrema between positions without additional analysis.

## Reproduce from the repository root

Use [these versions](resources.txt), adjusting interpreter paths locally. Keep disk scratch and preserve partial outputs on failure. Exact bytes can vary across platforms. Prior studies need only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r356.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..355}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r356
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
prior="$prior tests.test_ring_cubic_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_phase "$dir/r356"
for name in budgets.csv comparison.csv controls.json rims.csv uncertainty.csv; do
    cmp "$ev/$name" "$dir/r356/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_phase "$dir/r356" "$dir/phase.png"
cmp "$ev/phase.png" "$dir/phase.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_phase tests.test_ring_phase_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
