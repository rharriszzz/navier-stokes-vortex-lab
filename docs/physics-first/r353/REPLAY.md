# Measuring the partner’s effect from two known rims

[Report and figure](../RING_MAP.md) · [Preset tests](PLAN.md) · [Inputs](inputs.sha256) · [Flux measurement](../../../physics_first/ring_map.py) · [Comparison](../../../physics_first/ring_map_check.py) · [Plot](../../../physics_first/plot_ring_map.py) · [Resources and hashes](resources.txt)

## What the velocity map contributes

At the release instant the symmetry plane y = 0 carries no normal velocity. The left ring cuts it twice. Use section normal **N** = σŷ with σ = +1 facing the partner and −1 on the far side. In each cut choose the positive signed component w = σωᵧ, bounded by w = λ. Its area D encloses f Γ, where Γ is the per-ring strength of the [current release](../ring-experiment/sensitivity.csv). The same f applies on both sides. Level, length and velocity have units s⁻¹, m and m/s below.

Mark the water inside D. The initial rate W of change of its planar area is the integral of outward velocity along the stationary rim. Write a point on it as **p** = **c** + r **e**, where **e** is the ray direction, **t** = **N** × **e** and θ increases from **e** toward **t**. The tangent derivative is r′ **e** + r **t**. Its cross product with **N** points outward, so

    W = ∮ u · n ds = ∫ u · (r e − r′ t) dθ = σ ∮ (u_z dx − u_x dz).

This formula needs only the rim and the two in-plane velocity components there. Differentiate r by Fourier modes, form the integrand in laboratory x and z and integrate by the periodic trapezoidal rule. Independently apply the centered stencil with weights (4/5, −1/5, 4/105, −1/280) to the forward minus backward Cartesian offsets at distances one through four angular steps. Divide by one step and evaluate the last line integral directly. Both estimates share positions and velocities. The [linear controls](controls.json) give W = 2d times the area for a dilation of rate d, and zero for pure rotation. A constant velocity contributes zero since the rim closes. Test both methods with the shift (+0.25, 0, −0.125) m/s.

The planar divergence theorem gives W = −∫ᴅ ∂ᵧuᵧ dA by incompressibility. In the [fixed-circulation area budget](../r344/REPLAY.md#from-a-moving-level-to-two-different-areas), stretching and advection combine into −divₚₗₐₙₑ(w **u**). Since w = λ along the rim, their area contribution is W. The full rate is W + Dν with Dν = −(ν/λ) ∫ᴅ Δw dA, including the out-of-plane second derivative. Thus W tracks the area of marked water at this instant. The area enclosing f Γ also responds to diffusion.

## Reconstructing the known geometry

Take R = 15 mm, ν = 1.0034 × 10⁻⁶ m²/s, and use the archived gap, Gaussian scale a, tilt and Γ. Apply the [facing](../r349/REPLAY.md#why-the-closest-release-still-separates) and [far](../r352/REPLAY.md#why-the-far-side-stays-separate) separation bounds. They give a regular, unique crossing between 0.30a and 1.40a along every ray from either origin, for levels between 0.21 and 0.81 times the single-ring line value. Check each signed bracket and the positive interior. Use 49 ray bisections with the Bessel field. The [R352 rotation](../r351/REPLAY.md#orientation) locates the far peak and basis. Return both to lab coordinates before evaluating the rays, signed field or velocities.

Take the level of each matched setting from the [R349](../r349/budgets.csv) and [R352](../r352/budgets.csv) archives. Check the saved endpoint circulation brackets and area. For a radial descent h = −∂ᵣw require h a divided by the line value above 0.02 and λ² ∫ (r/h) dθ / Γ above 0.1 on fine rows. Check both ∫ᴅ w dA and ∮ **u** · d**p** against f Γ. The measurement function receives only offsets, velocities, orientation and the switch for fine checks. The calibration uses no new fit.

[Budgets](budgets.csv) records both origins on 54 rims with nine settings each. Vary the source count per ring (128, 256, 512), interior Gauss order (8, 12, 16), angular samples (32, 64, 128) and archived level solve tolerance relative to the line value (10⁻⁵, 10⁻⁹, 10⁻¹⁴) one at a time. The angular samples also set the Cartesian stencil spacing. The Gauss order affects the circulation check and the archived level. Circulation and interior are in m²/s, net, outward and inward rates and their errors in mm²/s. Blank checks apply to fine rows only. The independent Cartesian results use the alt prefix.

## Cancellation around the rim

In the original lab frame integrate the positive and negative parts of the signed outward integrand separately. Use the [R344 Fourier and periodic cubic constructions](../r344/REPLAY.md#sign-changes-and-sensitivity) on the polar and Cartesian estimates respectively. Integrate each interpolant between simple zeros, including the periodic seam. Require matching crossings and verify that outward minus inward equals the integrated net. These are flows across a stationary outline. A translation can change each one-way rate while leaving the net unchanged. The [R344 entry and exit](../RING_EXCHANGE.md) instead involve a moving contour.

For the net, add the preset floor, disagreement with the Cartesian method, maximum drift effect and four absolute middle-to-fine changes. For either one-way rate replace drift with the root charge. With B the Fourier derivative bound and n crossings, the latter includes n B δ²/2 where δ is the largest matched root shift plus the fine tolerance, the two tolerance charges and the last change at 512 and 2,048 brackets with 10⁻⁶ and 10⁻¹² rad tolerance. Use the larger subtotal over origins and add the origin shift. [Uncertainty](uncertainty.csv) records these charges. [Rims](rims.csv) gives the peak-centered values and divides the sum of the one-way magnitudes by the magnitude of the independently integrated net. For the half contour the ratios span 16.37 to 31.90 facing and 510.70 to 835.48 far. They describe cancellation in this frame, without predicting errors from a camera.

## Signed errors and decisions

Use Wf and Wb for the measured facing and far fluxes. Freeze K and its exact interval from the nominal half-circulation [R352 row](../r352/comparison.csv). The estimate M uses nothing from the isolated control. Evaluate it against E, the [paired minus isolated total facing rate](../r349/rates.csv). Let V be the R352 corrected residual for the full area rates. Use the difference L of the facing and [far](../r352/far.csv) viscous terms to check the residual independently.

    M = K (Wf − Wb)                  L = Dν,f − Dν,b
    V = K (Wf − Wb + L) − E          M − E = V − K L

The [comparison](comparison.csv) stores omitted = K L, reconstructed = V − K L and closure = (M − E) − reconstructed. The signed error in mm²/s is negative for too much slowing. Dividing it by the negative E reverses that convention. The percentage columns give 100 V/E, −100 K L/E and 100 (M−E)/E. At 7 mm and 75% the first two contributions are +0.91675 and +0.43956 percentage points, rounded independently. Their sum agrees with the direct +1.35630% to the precision of the unrounded calculation.

Carry the [R352 interval rules](../r352/REPLAY.md#what-counts-as-improvement) through every comparison, keeping both errors at each difference, even when terms recur. Use all product and ratio corners and outward rounding. For the absolute error include zero if the signed interval crosses zero. A sign or divisor is resolved only if the maximum endpoint deviation is strictly below a quarter of its magnitude. Decide using the sign of 1 − 100 |M−E|/|E| in percentage points. The 7 mm outer margin is −0.35630 with sensitivity below 0.00117 points. The smallest passing margin is +0.06181 with sensitivity below 0.00151 points. No margin is unresolved. The direction of the viscosity contribution is unresolved in nine rows.

## Numerical checks

The smallest measured scaled descent exceeded 0.586 and the least flux sensitivity exceeded 0.247. The rightmost sample stayed more than 1.20 mm left of x = 0. Across 108 fine determinations the following bounds hold.

| Absolute discrepancy | Upper bound |
|---|---:|
| Signed level relative to λ | 1.22 × 10⁻¹⁴ |
| Circulation versus target or other method, divided by Γ | 8.12 × 10⁻¹⁴ |
| Oriented versus polar area, mm² | 1.07 × 10⁻¹⁴ |
| Net drift effect, mm²/s | 2.28 × 10⁻¹³ |
| Independent net, mm²/s | 4.55 × 10⁻¹² |
| Independent one-way rate, mm²/s | 0.0000216 |
| Independent crossing shift, rad | 9.04 × 10⁻⁷ |
| Last net change on any refinement axis, mm²/s | 1.48 × 10⁻⁹ |

The 54 central fluxes differed from the archived flow terms by less than 6.83 × 10⁻¹³ mm²/s. The 27 residual identities closed within 7.55 × 10⁻¹³ mm²/s. The largest net sensitivity was below 0.000020002 mm²/s. The largest percentage sensitivity was below 0.00330 points. These are numerical checks with known geometry. Preserve the [R291 restrictions](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the [recorded versions](resources.txt) and adjust interpreter and package paths for the local installation. Use disk scratch. Keep partial outputs and stop on failure. Platform differences can affect exact bytes. Prior studies need only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.rim.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..352}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r353
sha256sum -c "$ev/inputs.sha256"
prior=$(sed -n 's/^prior="\(.*\)"$/\1/p' docs/physics-first/r347/REPLAY.md)
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive tests.test_ring_onset tests.test_ring_onset_archive tests.test_ring_sides tests.test_ring_sides_archive tests.test_ring_far tests.test_ring_calibration tests.test_ring_calibration_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_map
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_map_check "$dir/r353"
for name in budgets.csv controls.json uncertainty.csv rims.csv comparison.csv; do
    cmp "$ev/$name" "$dir/r353/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_map "$dir/r353" "$dir/map.png"
cmp "$ev/map.png" "$dir/map.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_map tests.test_ring_map_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
