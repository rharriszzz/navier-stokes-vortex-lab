# How to measure area at fixed circulation

[Report](../RING_CONTOUR.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_contour.py) · [Driver](../../../physics_first/ring_contour_check.py) · [Tests](../../../tests/test_ring_contour.py) · [Archive checks](../../../tests/test_ring_contour_archive.py) · [Resources](resources.txt)

## Moving the boundary

Keep the [R338 geometry and orientation](../r338/REPLAY.md#signed-disk-balance). The plane y = 0 is a symmetry plane. The velocity stays in it and vorticity points along its normal **n** = +ŷ in the left core. Use w = ωᵧ. Let D be the connected region w ≥ λ around the left peak, S its area, and F the integral of w over D. Only λ adjusts to hold F = f Γ₀. The independent variable is physical time, evaluated at release. SI units apply throughout the derivation.

At a fixed point the normal vorticity rate is b. Let g be the magnitude of the in-plane gradient of w. The boundary moves at outward normal speed V. Because w decreases outwards, b − g V = λ̇. The transport theorem gives

```text
b = (ω · ∇)uᵧ − u · ∇w + ν Δw          B = ∫D b dS
0 = Ḟ = B + λ ∮ V ds                  Ṡ = −B/λ
λ̇ = (∮ b ds/g − Ṡ) / ∮ ds/g           F′(λ) = −λ ∮ ds/g
r = √(S/π)                            ṙ = Ṡ/(2πr)
```

This eliminates the level speed from Ṡ and then recovers it. Holding the level constant would generally give a different rate. Viscosity uses all three Cartesian second derivatives including ∂²w/∂y². The first two terms of b sum to minus the planar divergence of w **u** by incompressibility and symmetry. On the rim w = λ, so their contribution to Ṡ is exactly the net outward volume flow per unit depth ∮ **u** · **n**ₒᵤₜ ds. It also equals −∫D ∂ᵧuᵧ dS. This accounts for stretching once. A uniform velocity shift contributes zero around a closed boundary.

Use rays **e**(θ) in the oriented section basis, and let ρ(θ) be the first boundary distance. The area element at distance s is s ds dθ. The coarea weight dsᵣᵢₘ/g is ρ dθ/(−∂ᵣw), since the radial projection of the outward normal is −∂ᵣw/g. The origin is fixed for differentiation. Both the release peak and the geometric line serve as integration origins for the same region.

## Why one component and one level suffice

The argument is specific to these release fields. Scale all distances here by a = 2 mm. The two facing points lie D₀ = 4 or 4.5 apart. In the plane each contribution has magnitude proportional to exp(−d²) I₁ₑ(q), where d is distance from that facing point, q = 15 times the local cylindrical radius in these units and I₁ₑ(q) = exp(−q) I₁(q). The right contribution enters negatively. Use w₀ for the isolated value at the left geometric line.

Both origins are within 0.04 of that point. Out to ray distance t = 1.40 the left cylindrical radius exceeds or equals 7.5 − 1.44 = 6.06. The right radius is larger because x < 0. From the [Bessel bound in R338](../r338/REPLAY.md#why-each-radius-is-unique-here), −1/q < (log I₁ₑ)′ = I₀/I₁ − 1 − 1/q < 0. Thus each log Bessel factor changes along a unit ray at a rate of magnitude at most 1/6.06. The partner-to-left ratio is bounded by exp(−D₀² + 2D₀(t + 0.04)), at most exp(−4.48) in the search disk. Drop the partner in isolation.

- Throughout t ≤ 0.30, w/w₀ ≥ exp(−0.34² − 0.34/6.06) (1 − exp(−13.28)) > 0.84. The selected peak is inside. At t = 1.40, w/w₀ ≤ exp(−1.36² + 1.44/6.06) < 0.21.
- On 0.30 ≤ t ≤ 1.40, the derivative of w divided by the positive left contribution is bounded above by −2(0.30 − 0.04) + 1/6.06 + exp(−4.48) [2(4.5 + 1.44) + 1/6.06] < −0.21. The left contribution exceeds 0.099 w₀ there. Hence −∂ₜw/w₀ > 0.02. Each level from 0.21 to 0.81 w₀ cuts every ray just once and defines a regular closed component. The whole search stays at least 1.12 mm short of the midplane for the closer pair.
- The nested areas give strictly decreasing F(λ). The two endpoint fluxes bracket each target by at least 0.040 Γ₀ on the fine quadratures. This locates the unique level on the peak component. A distinct outer superlevel island cannot join it through the enclosing low ring. Numerically the least −λ F′/Γ₀ was 0.2498 and the smallest sampled −a ∂ᵣw/w₀ exceeded 0.587.

Use [Bessel vorticity](../../../physics_first/axis_ring.py) for the nested inversions. Sum the [line kernel](../../../physics_first/ring_strain.py) over the interior and rim to evaluate the field, velocity Jacobian J, gradient and Laplacian independently of that inversion.

## Independent change of the circulation loop

Write **p** = origin + ρ **e**. Use the increasing-angle tangent ∂θ**p** for the positive line element d**l**. Periodic Fourier differentiation of the samples gives both the tangent and the derivative of any displacement **h**. The constant-density momentum equation removes pressure and kinetic-energy gradients around the closed curve. The Eulerian loop tendency L and the first variation Q of the line integral are

```text
L = ∮ (u × ω − ν curl ω) · dl
Q(h) = ∮ (J h) · dl + ∮ u · d h
h₀ = e b/(−∂ᵣw)                       h₁ = −e/(−∂ᵣw)
λ̇ = −[L + Q(h₀)] / Q(h₁)              h = h₀ + λ̇ h₁
Ṡ = ∮ (h × dl) · n
```

Here Q(h₁) checks F′(λ). Both terms in Q matter. The loop calculation uses no interior integration. It shares the curve, velocity kernel and geometry with the first method. On the rim it differences the Bessel vorticity in three directions for the gradient, curl and Laplacian and differences the normal velocity for stretching. The formulas are fourth order. The area check uses ½ ∮ [(**p** − origin) × d**l**] · **n**. A manufactured ellipse tests both displacement terms. For the diffusing straight column the exact area is −πa² log(1−f), a² grows at 4ν and λ = (1−f)Γ₀/(πa²).

## Numerical evidence

[Budgets](budgets.csv) contains 264 rows, 24 fine determinations and ten one-setting variations per determination. Both isolated placements serve as a translation check. They agree to below 10⁻¹² mm²/s in area rate. The integrated and loop fluxes agreed with each other and the target to within 9 × 10⁻¹⁶ Γ₀. The largest relative slope discrepancy was 5.39 × 10⁻⁹. The largest edge rate discrepancy divided by the level was 7.57 × 10⁻⁷ s⁻¹ or less. Area, equivalent radius and level rates agreed between methods within 2.52 × 10⁻⁸ mm²/s, 2.90 × 10⁻⁹ mm/s and 8.06 × 10⁻⁷ s⁻². Rigid drift changed the area and level rates by at most 1.33 × 10⁻¹² mm²/s and 7.92 × 10⁻⁸ s⁻².

Maximum absolute change in **area rate**, in mm²/s across the 24 determinations. The offset row uses the independent loop rate.

| Varied | Coarse / middle / fine | Coarse to fine | Middle to fine |
|---|---|---:|---:|
| Sources per ring | 128 / 256 / 512 | 1.74 × 10⁻¹³ | 1.70 × 10⁻¹³ |
| Radial order | 8 / 12 / 16 | 1.32 × 10⁻¹⁰ | 2.50 × 10⁻¹³ |
| Angular count | 32 / 64 / 128 | 3.30 × 10⁻¹³ | 2.52 × 10⁻¹³ |
| Level tolerance in units of w₀ | 10⁻⁵ / 10⁻⁹ / 10⁻¹⁴ | 5.35 × 10⁻⁵ | 8.32 × 10⁻¹⁰ |
| Derivative offset | a/32 / a/64 / a/128 | 6.40 × 10⁻⁶ | 3.77 × 10⁻⁷ |

Changing the integration origin shifted the rate by at most 2.49 × 10⁻¹³ mm²/s. No order is claimed at roundoff. The [planned envelopes](PLAN.md) sum absolute contributions separately for each rate, including changes to its denominator. For area rate we charge the two split flux-rate discrepancies divided by λ, plus the difference between the shape rate and −L/λ. Convert those to speed using 2πr. For level rate use the direct two-method discrepancy. Add the two envelopes for pair minus isolated. These are numerical sensitivities for one model.

In the budgets, flux and loop are m²/s. Stretch, advection, diffusion and both loop contributions are m²/s². Level and its rate are s⁻¹ and s⁻². Bracket margin is normalized by Γ₀, rim error by w₀. In [comparison.csv](comparison.csv) each difference is pair minus isolated at the same nominal position. Columns minus_line and minus_peak subtract the corresponding [R338](../r338/comparison.csv) fixed-marker result from the contour speed. For each fixed choice add the archived numerical envelope to the contour envelope. R338's additional center spread is supplied separately. The quarter-signal test applies to signed rates and rate differences. Tiny differences in initial geometry are recorded for reconstruction only.

## Reproduce from the repository root

First follow the [R338 replay](../r338/REPLAY.md#reproduce-from-the-repository-root) once, including all 21 tests, three file comparisons and the figure. Keep its shell settings and fresh disk scratch directory. Then run the following in the same shell. Use equivalent interpreter paths on other machines. The R339 output directory must be new. Preserve partial output and stop on a failure.

```bash
set -eu
ev=docs/physics-first/r339
sha256sum -c "$ev/inputs.sha256"
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
timeout 420 "$wp" -m unittest -v tests.test_ring_contour
/usr/bin/time -v -o "$dir/contour.time" timeout 420 "$wp" -u -m physics_first.ring_contour_check "$dir/r339"
for name in controls.json comparison.csv budgets.csv; do cmp "$ev/$name" "$dir/r339/$name"; done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_contour "$dir/r339" "$dir/area.png"
cmp "$ev/area.png" "$dir/area.png"
timeout 420 "$wp" -m unittest -v tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration
```

The [figure script](../../../physics_first/plot_ring_contour.py) uses the signed Bessel release field for the colored slice. The contour levels and rates come from the saved comparison. The display grid is independent of the measurement. [Recorded environment and checks](resources.txt). Reproducing exact bytes can depend on platform and libraries.
