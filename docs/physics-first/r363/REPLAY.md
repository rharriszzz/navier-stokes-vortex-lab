# A mixed bound for continuously varying square width and grid translation

[Report](../RING_MEAN_BOUND.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Exact mode calculation](../../../physics_first/ring_mean_modes.py) · [Spatial decomposition](../../../physics_first/ring_mean_bound.py) · [Verification](../../../physics_first/ring_mean_bound_check.py) · [Resources](resources.txt)

## One-coordinate error polynomials

Keep the [R362 inverse of the square mean](../r362/REPLAY.md#invert-averaging-on-the-cubic-space). Write λ = (w/h)² for a common full square width w from zero to the grid spacing h = 0.5 mm. Let t be the fraction into one cell. The four corrected weights are Wⱼ(t,λ) = Lⱼ(t) − λLⱼ″(t)/24 at integer centers j = −1,0,1,2. Each uses the normalized mean at the corresponding center. Uniform offsets s along the chosen axis in units of h run from −√λ/2 to √λ/2. At λ = 0 use s = 0. The largest possible distance from the evaluation point is 2.5h in either direction.

Keep [R360’s enlarged Gaussian-source patch](../r360/REPLAY.md#a-polynomial-over-the-entire-footprint) with half width 3.25 mm around the geometric line. Check that the radius upper bound plus the shift of the origin and 2.5h fit on every rim. The original source polynomial has n = 32 coefficients per coordinate. Use local coordinates at each rim point in units of 2.5h. Write vₖ = Tₖ(0). The error on a local Chebyshev mode is

    mₖ(t,λ) = Σⱼ Wⱼ(t,λ) E[Tₖ((j−t+s)/2.5)] − vₖ.

The expectation is a polynomial. Start with the coefficients pᵢ of Tₖ((j−t)/2.5) in powers of t by the three-term recurrence. Replace t by t−s. For each i and r ≤ i/2 add

    pᵢ binom(i,2r) tⁱ⁻²ʳ λʳ / [(2r+1) 4ʳ].

This uses the even moments of a centered uniform distribution. Multiply by the two weight terms, sum over j and subtract vₖ. The degree in t is at most k+3 ≤ 34. The degree in λ is at most floor(k/2)+1 ≤ 16. All coefficients so far are rational. The first four mode errors vanish identically. At either end of a cell the contributing means and weights align after relabeling, so mₖ(1,λ) = mₖ(0,λ). For a nonzero width that value need not vanish. The errors at zero width reduce to the four-point rule on the same local scale.

For a fourth power in grid units let p(t) = (1+t)t(1−t)(2−t). The interpolating cubic differs from the fourth power by −p. The mean adds λ times the square divided by two and λ²/80. Subtract λ/24 times the second derivative of the interpolant. The resulting error on the fourth power at the rim point is

    e(t,λ) = −p(t) + λp″(t)/24 + λ²(1/80 − 1/24).

Then m₄ = 8e/2.5⁴ by cubic reproduction. Its envelope is [−0.16384, 0] before floating-point conversion. The maximum magnitude is attained at t = 1/2, λ = 1.

## Exact simultaneous bounds

The [archived coefficients](coefficients.csv) are the exact rational Bernstein control net at degrees 34 in t and 16 in λ. For each mode, each row gives a width index and the 35 integer numerators in increasing cell index with their common denominator. If aᵢᵣ is a power coefficient, its contribution to the control at cell index s and width index q is

    aᵢᵣ binom(s,i) binom(q,r) / [binom(34,i) binom(16,r)].

Only i ≤ s and r ≤ q contribute. This follows by degree elevation of a monomial on [0,1]. At every λ the basis is nonnegative and sums to one, so it is sufficient to bound each of the 17 cell polynomials. This will also allow common width indices to be kept when comparing the two sides.

Subdivide each cell polynomial at the midpoint twice by exact de Casteljau averaging, updating the common denominator. The coefficient hull on the four subintervals encloses all values. For first and second derivatives use the first and second forward differences of the subdivision controls multiplied respectively by 4·34 and 16·34·33. The periodic derivative jump follows from the difference of the endpoint first differences of the original controls times 34. The [mode table](modes.csv) contains these uniform bounds. Convert endpoints outward. Let dₖ be the nearest representable midpoint and aₖ the maximum distance to either exact endpoint rounded up, accounting for the rounding of dₖ itself. Define Aₖ as the uncentered absolute maximum bound. Independently verify the polynomial kernels by integrating the Chebyshev modes over the four displaced intervals by Gauss quadrature. [Tests of the rational representation](../../../tests/test_ring_mean_bound_archive.py)

## Centered decomposition on the rim

Use the signed [R357 normal N and flux](../r357/REPLAY.md#a-decomposition-on-the-same-rim). At each angle let C be the matrix of the local tensor Chebyshev coefficients of the velocity polynomial dotted with N. Translate both coordinates by recurrence. Check independently via local evaluation and cosine projection. With X and Z the vectors of mₖ for the x and z positions at a common width, the reconstructed value minus the ideal polynomial value is

    (v+X)ᵀ C (v+Z) − vᵀ C v
      = −dᵀ C d + Xᵀ C (v+d) + (v+d)ᵀ C Z + (X−d)ᵀ C (Z−d).

The first term is independent of phase and width. The middle two depend each on one phase and on λ. The last is the centered mixed term. Expanding the last product cancels the extra terms of the first three. No physical change is made and no term is omitted. Choosing d = 0 gives the corresponding uncentered calculation.

With radius bandwidth m the coefficient bandwidth is at most (2n−1)(m+1). Use 16,384 angles, more than twice the maximum 4,095. This integrates both the coefficient means and mean squares exactly for the representation in exact arithmetic. Compare 8,192 and the independent expansion on shifted angles. Let μᵢⱼ and Rᵢⱼ denote the mean and RMS of each Cᵢⱼ. The signed integrated constant is −2π Σ μᵢⱼ dᵢ dⱼ. Bound the integrated centered product by 2π Σ Rᵢⱼ aᵢ aⱼ via Cauchy–Schwarz. Replace a by A for the uncentered bound. [All 4,704 contributions](terms.csv)

Charge the spatial velocity approximation once to the **entire difference of reconstruction and identity**, before splitting the represented polynomial. The tensor mean reconstruction has norm bounded by (17/12)². Thus Λ [1+(17/12)²] εₙ covers the spatial remainder using the [R360 derivative estimate](../r360/REPLAY.md#a-polynomial-over-the-entire-footprint) and the perimeter upper bound Λ. Include this term with each of the two alternative allowances. Use only one allowance in a total error estimate. Neither a second velocity charge nor a sum of the two alternatives is warranted.

## Controls and comparison

[Controls](controls.json) check the low modes, direct quadrature, displaced disk and x⁴z⁴ field. For that monomial the signed interpolation change before projection is eₓ z⁴ + e_z x⁴ + eₓ e_z with each quartic error scaled by h⁴. The two local expansions must agree term by term as well. Verify R353 direct nets, off-node velocities, both origins and patch coverage for each release. [Budgets](budgets.csv) vary the four release axes, spatial order 24, 28, 32 and angular sampling separately. For each bound and constant add absolute final changes and independent discrepancy to the 0.00002 mm²/s floor. Use the larger subtotal plus the origin shift. These [numerical sensitivity checks](uncertainty.csv) are distinct from the analytic bounds for the representation.

For every R362 placement and width, split the integral at grid lines. Evaluate all four signed terms on the two rims at both origins with 8 and 12 Gaussian points, and with the independent projection and direct mean quadrature. [Term checks](probes.csv) · [Measurements by side](observations.csv). Rebuilding the full measurement agrees within 1.78 × 10⁻¹³ mm²/s by side and 1.28 × 10⁻¹³ after the [corrected difference](checks.csv). Keep every uncertainty even for repeated values.

For each gap take the minimum of the 16 previously observed margins including point controls. Use K and 100/E on the signed difference of constants and 100K/|E| on the sum of each pair of positive [side allowances](rims.csv). Use all interval corners and outward arithmetic. The [comparison](comparison.csv) subtracts the centered allowance from the observed margin. Keep a sign or divisor only with maximum deviation strictly below one quarter of magnitude. The remaining positive room is a diagnostic on the scale of the mixed allowance. A full decision over the continuum requires the two centered one-axis responses as well as the constant. Preserve [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the recorded daisy environment and disk scratch for byte comparisons of ten CSVs, control data and the figure.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r363.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..362}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r363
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
prior="$prior tests.test_ring_windows_archive tests.test_ring_reconstruct tests.test_ring_reconstruct_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_mean_bound_check "$dir/r363"
for name in budgets.csv checks.csv coefficients.csv comparison.csv modes.csv observations.csv probes.csv rims.csv terms.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r363/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_mean_bound "$dir/r363" "$dir/mean_bound.png"
cmp "$ev/mean_bound.png" "$dir/mean_bound.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_mean_bound tests.test_ring_mean_bound_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
