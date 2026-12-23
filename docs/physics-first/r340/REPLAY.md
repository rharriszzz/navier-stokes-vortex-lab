# Measuring the core in saved sections

[Result](../RING_SNAPSHOTS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Contour code](../../../physics_first/ring_snapshots.py) · [Driver](../../../physics_first/ring_snapshots_check.py) · [Geometry tests](../../../tests/test_ring_snapshots.py) · [Archive tests](../../../tests/test_ring_snapshots_archive.py) · [Resources](resources.txt)

## What the archive stores

The [original writer](../../../physics_first/axis_ring_run.py) recorded 41 frames at 0.5 ms intervals from 0 to 20 ms. At each time the [NPZ](../ring-evolution/n16_L80_s4_fields.npz) holds 49 radial coordinates from 9 to 21 mm and 57 axial coordinates from −6 to 8 mm. The channels are uᵣ and u𝓏 in m/s, signed ωθ and uᵣ/r in s⁻¹, and viscous vorticity tendency in s⁻². Samples are float32 at 0.25 mm. The underlying simulation used 0.125 mm in the core and a 0.125 ms step. Read coordinates and calculate in float64. See the [original history](../ring-evolution/n16_L80_s4.csv), [R291 sections](../r291/sections/n16_L80_s4.csv) and [sampling method](../r291/REPLAY.md#measurement-details).

Check time, dimensions, channels, finiteness, metadata and input hashes. The Bessel release and saved vorticity differed by at most 1.38 × 10⁻⁵ s⁻¹. The stretch channel agreed with uᵣ/r to 1.04 × 10⁻⁶ s⁻¹. The full-section circulation stayed within 2.48 × 10⁻¹² of Γ₀ in relative terms. The patch omits the tails, so do not estimate that total by summing the patch. Repeating the cubic interpolation, local ridge fit and circle integration recovered all 123 earlier sampled radii exactly. The earlier native half-radii and the original history agreed within 1.64 × 10⁻¹¹ m.

## Which contour belongs to the core?

Let w = ωθ, positive at the ridge. Use the peak component D of w ≥ λ. Its area is S and its circulation is F = ∫D w dr dz. Solve F = f Γ₀ at f = 0.25, 0.50 and 0.75 with Γ₀ = 0.0036 m²/s. Each level is independent of previous frames. Normalize levels for root finding by the largest sampled w. The flux target stays fixed.

Use an interpolating quintic tensor spline. On subcells at most 0.125 mm wide, split at every spline knot, convert each polynomial to Bernstein form by evaluation and inversion in the two coordinates. Bernstein basis weights are nonnegative and sum to one. The smallest and largest coefficients therefore bound a polynomial everywhere on that cell. These are floating-point checks with margins, without interval arithmetic.

- A rectangle of complete subcells covering ±0.35 mm around the fitted ridge must lie above 0.82 of the sampled maximum. Require a negative definite Hessian there. Bound its diagonal entries above by negative numbers and its mixed derivative in absolute value using first and second coefficient differences. Require the product of those diagonal bounds to exceed the squared mixed bound in each cell. Positive cell coordinate scalings preserve definiteness.
- Require all outer edge cells below 0.16. Outside the central rectangle wherever a cell can reach 0.16, bound (r−r₀)wᵣ + (z−z₀)w𝓏 strictly below zero. Multiplying each derivative by its coordinate restores the original polynomial degree. The intended origins lie in the rectangle. Every crossing of a bracketed level must go downwards along a ray. Each ray starts above and ends below, so it crosses once. A second high peak outside the rectangle would violate that derivative bound. Strict concavity gives only one maximum inside. The check imposes no identity on weak structure below the search band.
- Bracket the flux independently at both ends of the level range. Nested regions and positive rim vorticity give strict decrease. Check the entire 4.5 mm ray search fits in the patch before evaluating it. Use 40 bisections per ray and a bracketed scalar level solve. Apply the geometry checks to the interpolation and sampling variations too.

For the primary 123 contours the smallest normalized central lower bound was 0.8835, the greatest outer bound was below 0.000262 and the normalized radial derivative margin exceeded 0.045. The minimum scaled outward descent on the rim exceeded 0.457. The minimum −λ F′/Γ₀ exceeded 0.248. Here F′ = −λ ∫ ρ/(−∂ρw) dθ, where ρ is the boundary distance. This is the same [level sensitivity](../r339/REPLAY.md#moving-the-boundary) as at release.

## Independent area and flux

Integrate in polar coordinates with Jacobian s on 0 ≤ s ≤ ρ(θ). Use 24 Gauss nodes and 128 equispaced directions. Independently retrace the same level on 256 angles offset by half a sample. Differentiate the periodic rim by Fourier modes. For increasing angle in the plotted (r,z) plane use

```text
S = ∮ (r−r₀) dz             F = ∮ P(r,z) dz            ∂ᵣP = w
Γloop = −∮ (uᵣ dr + u𝓏 dz)                            w = ∂𝓏uᵣ − ∂ᵣu𝓏
```

Integrate the spline coefficients in r to form P. This second area and flux method shares the vorticity interpolant and the chosen level. The velocity loop uses the two separately archived velocity fields. The minus sign gives the +θ normal. A translating Gaussian ellipse with known area, level sensitivity and circulation checks the convention. A reversed velocity, second peak, edge contact, missing flux and short patch each trigger refusal in the tests.

| Maximum absolute discrepancy across 123 boundaries | Value below |
|---|---:|
| Rim value divided by peak scale | 1.09 × 10⁻¹² |
| Polar target residual / Γ₀ | 2.70 × 10⁻¹³ |
| Relative area difference | 1.22 × 10⁻¹¹ |
| Green flux minus polar flux, divided by Γ₀ | 3.36 × 10⁻¹¹ |
| Velocity loop minus polar flux, divided by Γ₀ | 1.73 × 10⁻⁶ |

The [checks](checks.csv) give area in mm², level in s⁻¹ and the three circulations in m²/s. Columns from origin through level are alternative **areas in mm²**. The last column varies the root tolerance. The four coarse columns retain alternate r and z indices starting at the two indicated offsets. The [series](series.csv) includes percent changes of four R291 circle radii and the whole-section effective area, each with its own release denominator. The figure aligns the two archived native peak coordinates for display. Only the illustration uses its dense plotting grid.

## Uncertainty and initial slope

Compare with direct evaluation of the analytic Gaussian-convolved ring at 0, 10 and 20 ms of heat diffusion, using a² + 4νt in the Bessel kernel. The direct reference uses 32 radial nodes and 192 angles. Sample to float32 on the patch and with r, z or both shifted by 0.125 mm. The worst relative area discrepancy across 36 tests was 3.08 × 10⁻⁸ or less. This checks the sampling of a smooth known solution. It does not reproduce the dynamics of the saved ring.

Follow the [fixed plan](PLAN.md). For p = 1 and ½ let R = (S(t)/S(0))ᵖ. For each variation charge 100 times its absolute change in R. For checks on individual areas, convert the absolute circulation residual to area by dividing by λ, since dF/dS = λ. Use the resulting relative area error e to form the relative observable error 1−(1−e)ᵖ. For errors a at release and b at the later frame charge 100 R (a+b)/(1−a) points. This adds both ends even when their errors might cancel. Apply it separately to each independent check. Add all contributions. These are empirical sensitivities. The one-spacing float32 perturbations check coherent rounding in either direction. They do not bound every possible error in the stored fields.

| Half-area contribution at 20 ms | Percentage points |
|---|---:|
| Velocity versus vorticity | 0.00094773 |
| Four phases of 0.50 mm sampling, worst | 0.00050454 |
| Numerical floor | 0.00010000 |
| Cubic versus quintic | 0.00009651 |
| All other checks together | 0.00000325 |
| **Total before rounding** | **0.00165202** |

[All 246 uncertainty rows](uncertainty.csv) include the independent quadrature, level, origin, precision and Gaussian contributions. Compare with one quarter of **each actual change**. The conditional 8 and 9 mm scale checks use the same isolated half-area uncertainty only. No solver error estimate transfers from [R291](../r291/ring_summary.json) to this new observable.

For the initial rate compare with the [isolated R339 budget](../r339/budgets.csv) after multiplying its viscous contribution by 1.003395/1.0034. At output interval h use the first four areas with weights (−11, 18, −9, 2)/(6h). For measurement sensitivity apply absolute weights to the three release-relative envelopes scaled by the analytic release area and add the effect of using the sampled release area. Sample interval and underlying solution errors are separate.

| Share | Adjusted R339 | Cubic, 2 ms | 1 ms | 0.5 ms | Measurement sensitivity at 0.5 ms |
|---|---:|---:|---:|---:|---:|
| 25% | 3.64386 | 3.64844 | 3.64452 | 3.64381 | 0.44043 |
| 50% | 8.77977 | 8.78215 | 8.78017 | 8.77991 | 0.82244 |
| 75% | 17.56012 | 17.55750 | 17.55986 | 17.56021 | 0.84322 |

All rates in mm²/s. At half circulation the first 0.5 ms secant gave 8.68835, the quadratic estimate 8.77958. The cubic estimates at the finest interval agree with the adjusted reference within 0.0017% for all three fractions. The much larger propagated sensitivities leave the small differences unresolved. [All intervals, controls and decisions](controls.json).

## Reproduce from the repository root

Use equivalent local paths on other systems. Exact bytes can depend on libraries. This driver loads saved fields only. Use a new directory, preserve partial results and stop on failure.

```bash
set -eu
dir=$(mktemp -d "$PWD/.snapshots.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
ev=docs/physics-first/r340
sha256sum -c docs/physics-first/r339/inputs.sha256
sha256sum -c "$ev/inputs.sha256"
for file in docs/physics-first/{r339,r340}/resources.txt; do
    grep -E '^[0-9a-f]{64}  ' "$file" | sha256sum -c -
done
suite="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration"
timeout 420 "$wp" -m unittest -v $suite tests.test_ring_snapshots tests.test_ring_snapshots_archive
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_snapshots_check "$dir/r340"
for name in controls.json checks.csv series.csv uncertainty.csv; do cmp "$ev/$name" "$dir/r340/$name"; done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_snapshots "$dir/r340" "$dir/area.png"
cmp "$ev/area.png" "$dir/area.png"
```
