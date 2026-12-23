# Initial change in the two principal widths

[Report and figure](../RING_WIDTH.md) · [Preset tests and numerical floors](PLAN.md) · [Inputs](inputs.sha256) · [Measurement](../../../physics_first/ring_width.py) · [Driver](../../../physics_first/ring_width_check.py) · [Plot](../../../physics_first/plot_ring_width.py) · [Tests](../../../tests/test_ring_width.py) · [Archive checks](../../../tests/test_ring_width_archive.py) · [Timings and evidence hashes](resources.txt)

## Two ways of measuring motion

Use the [R339 signed level and left peak component](../r339/REPLAY.md#why-one-component-and-one-level-suffice) in y = 0. Let q = (X,Y) denote position relative to the geometric line at release, with X radially outward and Y forward. Use the negative of the second section coordinate for Y. Compute orientations in three dimensions with the +ŷ normal. The integration origin for the polar quadrature can move from the peak to the line without changing the origin of q. Positions, moments and velocities in the tables use mm and s. Kernel evaluations use SI units.

Let φ run over 1, X, Y, X², XY, Y² with respective degrees k = 0, 1, 1, 2, 2, 2. These six raw integrals give area A, first moment p and symmetric second moment H. With outward normal n in the section,

```text
I(φ) = ∫ᴅ φ dA = ∮ φ (q·n) ds / (2+k)
İᴍ(φ) = ∮ φ U ds                   U = u·n
İꜰ(φ) = İᴍ(φ) + ∮ φ c ds            c = (w ∂ᵧuᵧ + ν Δw − λ̇)/|∇w|
```

The first equality with the line integral follows from div(qφ) = (2+k)φ. Compute n ds for that integral by Fourier differentiation of the rim and crossing the tangent with +ŷ. For motion use [R344](../r344/REPLAY.md) with n = −∇w/|∇w|, d = −e·∇w and ds/|∇w| = ρ dθ/d. Here ρ is the rim radius along ray e. Use the line-source velocity, Jacobian and full spatial Laplacian, including off-plane curvature. The changing level rate λ̇ comes from the matched R339 integral budget. M follows the marked water. F keeps signed circulation fixed.

Independently integrate the moments over the initial interior by polar Gauss quadrature. Each marked element changes position and area. For the fixed contour differentiate the upper limit of each radial integral with ray angle and origin fixed.

```text
İᴍ(φ) = ∫ᴅ [∇φ·u + φ(∂ₓuₓ + ∂zu_z)] dA
İꜰ(φ) = ∫ φ(qrim) ρ ρ̇ dθ
ρ̇ = (b − λ̇loop)/d                  b = w ∂ᵧuᵧ − u·∇w + ν Δw
```

Use fourth-order Cartesian differences of Bessel vorticity and normal velocity in the polar derivative and the separate [R339 loop level rate](../r339/REPLAY.md#independent-change-of-the-circulation-loop). Subtract the interior result to check the relative term. The two methods share the initial contour and velocity kernel. The archive test also integrates the saved R344 normal speeds against the monomials using a sixth-order periodic tangent from positions alone.

Across 24 fine rims the largest area rate discrepancy was below 4.2 × 10⁻¹³ mm²/s against [R345](../r345/budgets.csv) and 1.1 × 10⁻¹³ against [R339](../r339/budgets.csv). Both archived speed profiles agree within 1.5 × 10⁻¹⁴ mm/s. Flux and loop residuals stay below 10⁻¹⁵ Γ₀. [Checks](checks.csv) gives signed area and normalized flux residuals, maximum absolute speed discrepancies and levels in s⁻¹.

## Centering and diagonalization

Differentiate separately for each of the two motions. All products of vectors below are outer products.

```text
z = p/A                        ż = (ṗ − z Ȧ)/A
C = H/A − z zᵀ                 Ċ = (Ḣ − (H/A) Ȧ)/A − ż zᵀ − z żᵀ
```

A uniform ellipse of semiaxes a and b has covariance eigenvalues a²/4 and b²/4. Thus, for normalized eigenvectors vᵢ and distinct eigenvalues λᵢ of C (unrelated to the vorticity level λ),

```text
lᵢ = 2√λᵢ           λ̇ᵢ = vᵢᵀ Ċ vᵢ           l̇ᵢ = 2 λ̇ᵢ/lᵢ
l̇₁/l₁ + l̇₂/l₂ = (d/dt) log(4√det C) = (d/dt det C)/(2 det C)
```

Compute det C = C₁₁ C₂₂ − C₁₂² with its full derivative. The eigenvector sum and determinant derivative agree within 3 × 10⁻¹⁵ s⁻¹. The tests additionally evaluate half the trace of the solution of C B = Ċ. Keep the difference from Ȧ/A. For a rectangle [−2,2] × [−1,1] whose right edge moves at Y² in mm and s units, the fractional area rate is 1/12 and the excess of the product rate is 1/30 per second. This exercises the distinction without using the ring field.

## Error propagation and nearly equal axes

Use the [preset floors](PLAN.md). [Moments](moments.csv) gives all 264 determinations and both methods. Initial terms have units mm to the power 2+k. Water and relative terms have those units per second. The prefixes alt_initial, alt_water and alt_relative give the independent determinations. [Uncertainty](uncertainty.csv) gives one row for each moment, contribution and origin. Sum absolute charges before forming the centered moments.

- Include the fine discrepancy between methods and area residuals against earlier rates. For each refinement charge both methods' absolute changes between middle and fine. Use both origins. Add their absolute difference to the larger subtotal. Include the drift residual after subtracting the exact first and second moment contributions of a translation (+0.25, 0, −0.125) m/s. In the independent fixed derivative transform b by subtracting the drift dotted with ∇w.
- Re-solve the rim at λ plus and minus the [R345 level error](../r345/rates.csv). Charge the larger absolute change at fixed λ̇. Separately add the [R339 level-rate error](../r339/comparison.csv) times the largest ∮ |φ| ds/|∇w| across all three rims. This last contribution is only for relative motion. These are numerical sensitivities at fixed release inputs.
- Add absolute errors in sums and differences, including both contributions to F and both releases for pair minus isolation. Include δx δy in product errors. Use (δx + |x/y|δy)/(y − δy) for a positive divisor and refuse a nonpositive lower bound. Propagate through z, ż, C and Ċ. Use the Frobenius norm of the entry errors, counting the off-diagonal twice in the squared norm, to bound spectral perturbations ε and η for the two matrices.
- Each eigenvalue error is at most ε. The smallest gap g exceeded 0.00128 mm² and the largest 2ε was below 1.69 × 10⁻⁷ mm². Require g > 8ε. Projecting a perturbed eigenvector equation onto the other original eigenvector gives |sin δθ| ≤ ε/(g−ε). The difference of two rank-one projectors has eigenvalues ±|sin δθ|. Consequently the projected rate error is at most η plus the spectral range of Ċ times that sine bound. Propagate 2ε/(√λᵢ + √(λᵢ−ε)) for the length, then divide to get the speed and fractional rate. For the product use the determinant directly, avoiding two charges for a common rotation.
- At a known exact disk use the eigenvalues of Ċ for the two ordered right derivatives. If a gap cannot be resolved and degeneracy is unknown, enclose both projections in the spectral interval of Ċ widened by η. Withhold the angle and stop the physical comparison there. The [controls](controls.json) exercise this branch, a disk with shear, an inclined ellipse under translation, rigid rotation and affine strain, and a straight Gaussian column at all three fractions. For the latter both marked speeds vanish and both fixed speeds are 2νl/a² with core scale a = 2 mm.
- [Rates](rates.csv) gives the centroid (cx, cy) in mm, its velocity (dcx, dcy), covariance (cxx, cxy, cyy) in mm², its derivative (dxx, dxy, dyy), gap in mm² and major direction angle in radians from X toward Y modulo π. Minor and major are semiaxes in mm, speeds in mm/s. Product, excess and fractional rates are in s⁻¹. Every sign requires error strictly below one quarter of the magnitude, including for differences. At 9 mm the marked half-section excess is −0.00017118 s⁻¹ with error 0.00004257 s⁻¹, just inside that rule. Use unrounded values for decisions.

## Reproduce from the repository root

Use fresh disk scratch, one numerical thread and the recorded [versions](resources.txt). Adapt local paths if needed. Stop at any failed control and keep partial outputs. No time history is needed.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.width.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in 339 340 341 342 343 344 345 346 347; do
    ev=docs/physics-first/r$r
    sha256sum -c "$ev/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
done
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive tests.test_ring_exchange tests.test_ring_exchange_archive tests.test_ring_spin tests.test_ring_spin_archive tests.test_ring_partition tests.test_ring_partition_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_width
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_width_check "$dir/r347"
for name in moments.csv checks.csv uncertainty.csv rates.csv controls.json; do
    cmp "$ev/$name" "$dir/r347/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_width "$dir/r347" "$dir/width.png"
cmp "$ev/width.png" "$dir/width.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_width tests.test_ring_width_archive
```
