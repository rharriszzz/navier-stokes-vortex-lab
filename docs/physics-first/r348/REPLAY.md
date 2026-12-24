# Measuring the turn and flattening of an isolated ring

[Report and figure](../RING_SHAPE.md) · [Preset checks](PLAN.md) · [Input hashes](inputs.sha256) · [Geometry](../../../physics_first/ring_shape.py) · [Driver](../../../physics_first/ring_shape_check.py) · [Plotter](../../../physics_first/plot_ring_shape.py) · [Tests](../../../tests/test_ring_shape.py) · [Archive audit](../../../tests/test_ring_shape_archive.py) · [Timings and hashes](resources.txt)

## Two measurements of one shape

Use the [R340 archive and level proof](../r340/REPLAY.md) and [R342 marked paths](../r342/REPLAY.md). The isolated ring has radius 15 mm, core scale 2 mm, Γ₀ = 0.0036 m²/s and ν = 1.003395 × 10⁻⁶ m²/s. At each of the 41 times, use all 256 release labels for the marked loop. Independently intersect 256 rays from the fitted peak with the saved level enclosing the original f Γ₀. Recheck the five channels, times, marker inputs, signed velocity circulation, winding, nesting, angular and chord spacing, fan orientation, level conditioning and upper modes. At release all three sets of 256 points match exactly.

In the meridional plane use X = r − 15 mm and Y = z. The axes point radially outward and forward along the flight direction, matching the [R347 local frame](../r347/REPLAY.md). To keep the moments well scaled, temporarily subtract the mean of the rim vertices and call the resulting coordinates x, y in mm. With the vertices ordered counterclockwise,

```text
Mᵢⱼ = ∫ xⁱ yʲ dA = ∮ xⁱ⁺¹ yʲ dy / (i+1)       i+j ≤ 2
A = M₀₀                       c = (M₁₀, M₀₁) / A
C = [[M₂₀, M₁₁], [M₁₁, M₀₂]] / A − c cᵀ
```

Use Fourier differentiation in the original label or ray index. Add the vertex mean back to c to get the reported centroid. For the independent integral, take shifted polar rays about the fitted peak. Find their boundary radii ρ by periodic cubic interpolation of material radius in geometric angle or by fresh level bisections for the fixed contour. Integrate the area and first moments with weights ρ² s ds dθ for points at distance sρ. Center the points at the resulting area centroid before integrating the second moments. Use 512 angles and eight radial Gauss nodes. These methods share the archived samples.

[Moments](moments.csv) contains 246 records, with the independent results prefixed by disk. The largest absolute area difference was below 2.75 × 10⁻⁹ mm². Centroids agreed within 2.15 × 10⁻¹⁰ mm and covariance entries within 7.76 × 10⁻¹⁰ mm². Relative area differences against R340 or R342 stayed below 1.27 × 10⁻¹¹. The measured area and the product of the semiaxes are separate columns. For eigenvalues λ₁ ≤ λ₂ the semiaxes are 2√λᵢ in mm, with product 4√det C in mm². An ellipse has area π times that product. We measure the actual area independently.

## Sensitivity and orientation

[Uncertainty](uncertainty.csv) gives one row per source and measurement. Each column uses the same units as its moment. Follow the [plan](PLAN.md), summing absolute effects after recomputing the full normalized and centered values. A floor of 10⁻⁶ in each column covers numerical effects below the control tolerance. Include the two methods' discrepancy, area check, each quadrature change, both phases of alternate labels or rays (worst) and at release the difference from R347 plus its uncertainty.

- For a fixed contour, retain the [R340 variations](../r340/REPLAY.md#uncertainty-and-initial-slope). Check their areas against the archived alternatives. Move the origin by (+0.08, −0.06) mm, halve each quadrature order separately in the flux solve, change level tolerance from 10⁻¹² to 10⁻⁷, switch the spatial spline from quintic to cubic, change the stored w by one binary32 step either way and use all four phases of alternate points. Vary f up and down by the sum of the absolute flux residual and discrepancies with Green and velocity integrals, divided by Γ₀.
- Carry alternative release contours on unchanged velocities for the marked seed and initial terms. Independently change the [offline path calculation](../r342/REPLAY.md#path-identity-and-quadrature-checks) from its prescribed seed, one setting at a time. Use cubic spatial or linear time interpolation, 1 ms velocity spacing, two RK4 substeps instead of four, one binary32 step in either direction on velocity or doubled grid spacing with four phases. Never update a marked contour from later levels. The primary coordinates always come from the saved paths.
- As an additional check take the largest distance d to any of the six co-integrated markers, perimeter P and strip S = Pd + πd². Set q = S/(A−S). Let Rᵢ be the maximum sampled absolute displacement along coordinate i from the centroid plus d. Charge S to A, q Rᵢ to the centroid and q(RᵢRⱼ + |Cᵢⱼ|) + q²RᵢRⱼ to the covariance. The first part accounts for the perturbed moment and its normalization about the old center. The last part allows the center to move. The six markers supply a proxy for displacement, without bounding every label.
- Use ε = √(e₁₁² + 2e₁₂² + e₂₂²) for the covariance entry errors. This bounds each eigenvalue perturbation under those errors. Require λ₁ > ε and g = λ₂ − λ₁ > 8ε. The smallest observed g/ε exceeded 156. Charge 2ε/(√λᵢ + √(λᵢ−ε)) per length and arcsin(ε/(g−ε)) to the long axis angle, as [derived at release](../r347/REPLAY.md#error-propagation-and-nearly-equal-axes). The stored angle is in radians modulo π, positive from X toward Y. Sum shortest successive differences. Reject a step if its magnitude plus endpoint errors reaches π/2 or a two-step sum differs from the direct shortest difference. Once the branch is fixed, intermediate angles cancel. These tests cannot exclude extra rotations between samples.
- For products include the product of the absolute errors as well as both linear terms. For x/y charge (δx + |x/y|δy)/(y−δy), requiring y > δy. [Series](series.csv) gives 100 times the ratio to release minus 100 for lengths, product and area. Excess is product change minus area change in percentage points. Turn is the signed angle change in degrees. Add the errors for both ends and for both sides of every difference, including marked minus fixed. These empirical sensitivities have no statistical coverage interpretation.

At half circulation and 20 ms the two largest marked contributions to the covariance error by individual Frobenius norms were the marker strip and linear time interpolation. For the fixed contour they were spatial subsampling and cubic interpolation. The [decisions](controls.json) use the strict quarter-signal test separately on the last three outputs. The first qualifying frame is the start of the first three-output window with the shorter axis below its release value and the longer one above. No statement about instantaneous rates at those times follows.

## The first half millisecond

[R347](../r347/rates.csv) measured the free-space derivative in these same coordinates. Use the isolated 8 mm placement. The [two isolated placements](../r347/controls.json) already agree. At release w and u𝓏 are even in z and uᵣ is odd. Thus the transport and stretching contributions to the level motion are odd and the viscous contribution is even. Integrating the odd part over the symmetric rim gives zero change of the level from transport. Reflection symmetry makes the advective terms contribute only to Ċₓᵧ and the viscous terms only to Ċₓₓ and Ċᵧᵧ, including the centroid and area corrections. Marked motion at release depends on the velocity alone. Multiply just the fixed diagonal rates and errors by 1.003395/1.0034.

Use four frames spaced by h with weights (−11, 18, −9, 2)/(6h) on each covariance entry. Apply absolute weights to the corresponding errors. [Rates](rates.csv) gives coarse, middle and fine estimates at 2, 1 and 0.5 ms spacing in mm²/s. Add the absolute change from middle to fine and the adjusted R347 error to the fine sensitivity when comparing with release. The archive tests fit the cubic independently.

| Half section | Entry | Adjusted release | 2 ms | 1 ms | 0.5 ms | Comparison uncertainty |
|---|---|---:|---:|---:|---:|---:|
| Marked | XX | 0.00000 | 0.00586 | 0.00053 | 0.00006 | 0.12095 |
| Marked | XY | −3.93825 | −3.93608 | −3.93807 | −3.93823 | 0.06459 |
| Marked | YY | 0.00000 | −0.00906 | −0.00092 | −0.00011 | 0.15132 |
| Fixed | XX | 0.70180 | 0.71515 | 0.70362 | 0.70209 | 0.11117 |
| Fixed | XY | −4.72703 | −4.73248 | −4.72730 | −4.72695 | 0.01469 |
| Fixed | YY | 0.69556 | 0.68063 | 0.69354 | 0.69525 | 0.12538 |

Across all 18 comparisons the largest absolute fine discrepancy was below 0.000306 mm²/s. None has a resolved sign. These are sensitivity checks on the saved computation. The free-space instantaneous calculation and the finite-domain history can differ for other reasons.

For a symmetric two by two matrix the eigenvalue gap is √((Cₓₓ−Cᵧᵧ)² + 4Cₓᵧ²). Initially Cₓᵧ vanishes. Its change has no first-order effect on either eigenvalue at that instant. Yet hĊₓᵧ at h = 0.5 ms is already −0.763 times the initial gap at fixed half circulation and −0.635 times the gap for marked water. The squared term matters at the first sample.

[First interval](first.csv) gives signed changes after diagonalizing C₀ + hĊ₀. Propagate ε₀ + hη₀ for the matrix, where η₀ is the Frobenius norm of the adjusted derivative errors. Include the starting axis errors when subtracting, then add both saved errors for the residual. Lengths are in mm and angles in radians. The linear model omits higher time derivatives. Some observed differences exceed the numerical sensitivity alone, but none exceeds four times it. This comparison illustrates the role of the initial gap. It cannot determine an exact reversal time or establish the order of the solver.

## Reproduce from the repository root

Use fresh disk scratch and the [recorded versions](resources.txt). Adapt interpreter and library paths if needed. Stop on failure and retain partial output. This reads saved fields and repeats offline path variations only.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.shape.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in 339 340 341 342 343 344 345 346 347; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r348
sha256sum -c "$ev/inputs.sha256"
prior=$(sed -n 's/^prior="\(.*\)"$/\1/p' docs/physics-first/r347/REPLAY.md)
prior="$prior tests.test_ring_width tests.test_ring_width_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_shape
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_shape_check "$dir/r348"
for name in moments.csv uncertainty.csv series.csv rates.csv first.csv controls.json; do
    cmp "$ev/$name" "$dir/r348/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_shape "$dir/r348" "$dir/shape.png"
cmp "$ev/shape.png" "$dir/shape.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_shape tests.test_ring_shape_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
