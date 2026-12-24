# Bilinear velocity sampling on two signed contours

[Report](../RING_GRID.md) · [Preset rules](PLAN.md) · [Inputs](inputs.sha256) · [Geometry and integration](../../../physics_first/ring_grid.py) · [Study](../../../physics_first/ring_grid_check.py) · [Figure](../../../physics_first/plot_ring_grid.py) · [Resources](resources.txt)

## A single grid in the laboratory

Use the archived 7, 8 and 9 mm releases with the left ring and y = 0. The paired contours enclose half the release circulation, with signs σ = +1 facing and −1 far. Retain the [facing](../r349/REPLAY.md#why-the-closest-release-still-separates) and [far](../r352/REPLAY.md#why-the-far-side-stays-separate) separation bounds, validated for either origin. Repeat the [direct measurements](../r353/REPLAY.md) including the level brackets, positive interior, true signed circulation, area, descent, condition, Cartesian differences, origin shift, root splits, drift and four independent refinements. Check the signed direct nets and sensitivities against the archive before comparing the interpolated velocities.

Use length in mm and time in s. In the [tables](budgets.csv) h_mm is grid spacing. The phases p and q are offsets in units of h, in laboratory x and z. Grid nodes are h(i+p,j+q) for integers i,j. In each of the two disjoint patches take all the nodes bounding the rim and one extra layer. The patch bounds only select integer ranges. They do not change the phases, even when the origin for tracing the rim changes. Compute the free-space velocities there from the two Gaussian rings using 512 locations per ring in batches of at most 96 target points. Require out-of-plane velocity below 10⁻¹² m/s. Keep only the x,z components. With s,t the fractional positions in the enclosing cell, use

    u = (1−s)[(1−t)u₀₀ + t u₀₁] + s[(1−t)u₁₀ + t u₁₁].

Use this same formula on velocities with a fixed (+250, −125) mm/s shift for the drift check. A displaced ellipse with semiaxes 2 and 1.5 mm checks both orientations on dilation, contraction, rotation and the field (d x + Ω z + a xz, d z − Ω x + b xz). The last has net flux A(2d + a z₀ + b x₀) and signed circulation σ A(2Ω + a x₀ − b z₀) at area A and center (x₀,z₀). [Analytic and direct controls](controls.json)

## Integrating through the edges

For the given level solve the Bessel field by 49 bisections along laboratory rays e = (cos θ, −σ sin θ) from the peak and the geometric line. Construct the real trigonometric interpolant of the radius r from 128 rays including the real Nyquist mode. With p = c + r e, define

    q = σ (u_z x′ − u_x z′)       g = u_x x′ + u_z z′
    W = ∫ q dθ                     C = ∫ g dθ.

Primes mean angular derivatives. W is the net outward rate for marked water and C measures circulation. The true loop has C = 1,800 mm²/s. The sampled loop can change C. Keep the outline fixed and record that change separately in [rims.csv](rims.csv).

The curvature numerator is r² + 2r′² − r r″. Bound r below by its mean minus the sum of the other absolute harmonic amplitudes. For r−r″ take the smallest of 1,024 samples and subtract half a sample step times the sum of the absolute derivative amplitudes. Both lower bounds are positive, so each Cartesian coordinate has just two extrema. Bracket each extremum from cardinal directions, then bisect each grid line on the monotone arcs. Check residuals, ordered cuts and cell membership of quadrature points. Split again at the sign changes of q and at 32 uniform panels. Compare eight subdivisions per smooth piece and 10⁻¹² rad root tolerance with two subdivisions and 10⁻⁶ rad. Integrate by Gauss quadrature on each piece with 4, 8 and 12 nodes.

For the independent estimate solve 512 laboratory rays afresh. Fit periodic cubics to x and z, use their polynomial roots for all grid intersections, and integrate with separate line elements and SciPy regular grid interpolation. Merge repeated roots at shared knots and the periodic seam within 2 × 10⁻¹³ rad on the same grid line. Retain separate x and z events at a corner. Within a cell and spline interval both velocity components have degree at most six in θ. Multiplying by a quadratic derivative gives at most degree eight, so six Gauss nodes suffice. Compare both one-way flows, net and circulation. The methods share node data and signed contour definitions.

The [numerical charges](uncertainty.csv) include the preset floor, absolute independent discrepancy, drift or root sensitivity and the last absolute change of source count, archived radial order, angular order, level tolerance and cell quadrature. Use the larger origin subtotal and add the origin shift. For the root charge use n B δ²/2 with n crossings and δ the larger of the independent and refinement shifts plus 10⁻¹². The integrand is continuous through cell edges. Bound its piecewise derivative by B = J |p′|² + U |p″|. Use Fourier coefficient sums for the path derivative bounds, the maximum nodal speed U and the Euclidean norm J of the two largest directional velocity differences per mm. These charges measure numerical sensitivity. They are separate from the effect of changing h or the grid origin.

## Decision and cross-checks

With F, B the sampled facing and far nets, F₀, B₀ the [direct nets](../r353/rims.csv), K the [fixed correction](../r352/comparison.csv) and E the [total paired minus isolated effect](../r349/rates.csv), check

    M = K(F−B)
    M−E = [K(F₀−B₀)−E] + K(F−F₀) − K(B−B₀).

The [comparison](comparison.csv) stores the three right-hand terms as base, front and back. Change is M minus the exact map. Positive contributions after multiplying by 100/E mean too much slowing since E is negative. Propagate both errors even for repeated terms, using outward rounding and all endpoint products and quotients. The margin is 1−100 |M−E|/|E|. Keep a sign, denominator or margin only if its maximum endpoint deviation is strictly less than one quarter of its magnitude. An unresolved direction can coexist with a passing margin.

Twelve direct fine determinations and 144 sampled fine determinations passed the controls. The largest relative signed level discrepancy at quadrature was below 1.14 × 10⁻¹⁴. The two integrations differed by less than 8.38 × 10⁻¹⁰ mm²/s on net, 8.17 × 10⁻⁸ on circulation and 3.18 × 10⁻⁸ on either one-way flow. The largest independent grid crossing shift was below 5.71 × 10⁻¹⁰ rad. Flow crossing shifts were below 1.09 × 10⁻⁷ rad. Net sensitivity stayed below 0.000020001 mm²/s. The 36 identities closed within 1.74 × 10⁻¹⁵ mm²/s. No result changes the [R291 requirements](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the [recorded versions](resources.txt) and adjust the two local paths for the installation. Use disk scratch and preserve partial results on failure. Exact bytes can vary across platforms. Earlier studies need only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r354.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..353}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r354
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
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_grid_check "$dir/r354"
for name in budgets.csv comparison.csv controls.json rims.csv uncertainty.csv; do
    cmp "$ev/$name" "$dir/r354/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_grid "$dir/r354" "$dir/grid.png"
cmp "$ev/grid.png" "$dir/grid.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_grid tests.test_ring_grid_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
