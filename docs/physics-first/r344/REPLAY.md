# Relative motion of the circulation contour at release

[Result and figure](../RING_EXCHANGE.md) · [Plan before comparison](PLAN.md) · [Input hashes](inputs.sha256) · [Rates and roots](../../../physics_first/ring_exchange.py) · [Driver](../../../physics_first/ring_exchange_check.py) · [Plot](../../../physics_first/plot_ring_exchange.py) · [Controls](../../../tests/test_ring_exchange.py) · [Archive checks](../../../tests/test_ring_exchange_archive.py) · [Resources and evidence hashes](resources.txt)

## From a moving level to two different areas

Use exactly the [R339 peak component](../r339/REPLAY.md#why-one-component-and-one-level-suffice) at release in the plane y = 0. The left ring points along +ŷ at its facing point. The local fluid velocity **u** remains in the symmetry plane. The vorticity is normal there and w = ωᵧ is signed. Let F be the region w ≥ λ selected to enclose f Γ₀, with Γ₀ = 0.0036 m²/s. Let M contain the water marked in F at release. At that instant both regions equal D. Their subsequent definitions differ. Use SI units here.

On the rim write **n** = −∇w/g for the outward unit normal in the plane, with g = |∇w|. Let V be the outward speed of the contour in the lab and U = **u** · **n**. Differentiation along the contour gives b − g V = λ̇, where b is the local Eulerian rate. [R339](../r339/REPLAY.md#moving-the-boundary) integrates b over D to find the fixed-circulation area rate and then recovers λ̇.

```text
b = (ω · ∇)uᵧ − u · ∇w + ν Δw                     ν = 1.0034 × 10⁻⁶ m²/s
Ȧ(F) = −(∫ᴅ b dA)/λ                                λ̇ = (∮ b ds/g − Ȧ(F))/∮ ds/g
c = V − U = [(ω · ∇)uᵧ + ν Δw − λ̇]/g
```

The advective term cancels the water velocity. Stretching remains and the spatial Laplacian includes ∂²w/∂y². Positive c means the contour overtakes water on its outside. For a short positive interval h, the local strips have widths h max(c,0) and h max(−c,0) to first order. Curvature and tangential motion change the area only at higher order for a regular rim. Dividing by h and taking the right limit gives

```text
entry = d⁺A(F ∖ M)/dt = ∮ max( c, 0) ds
exit  = d⁺A(M ∖ F)/dt = ∮ max(−c, 0) ds
water = Ȧ(M) = ∮ U ds = −∫ᴅ ∂ᵧuᵧ dA
net   = entry − exit = −(ν/λ) ∫ᴅ Δw dA
fixed = Ȧ(F) = water + net
```

The water identity follows from planar divergence and three-dimensional incompressibility. The inviscid terms in b combine into −divₚₗₐₙₑ(w **u**). On the rim w = λ, so their area contribution is precisely water. This explains why the **difference** of directional rates equals the viscous term even though stretching affects their local signs and both magnitudes. Reporting either direction from that difference alone would discard information.

## Independent measurements

The [264 saved budgets](../r339/budgets.csv) supply matched levels and their two time derivatives. For every setting re-solve the signed flux constraint with Bessel vorticity and check against the saved level and area. Use the original geometric line and the fitted peak as separate origins. With ρ the radius on the ray **e** and d = −∇w · **e**, the arc weight is ds/dθ = ρ g/d. Evaluate the line-source Jacobian, gradient and Laplacian at the resulting rim points. The density q to integrate is ρ [(ω · ∇)uᵧ + ν Δw − λ̇]/d. Compute the water term separately. On fine rows check level, Stokes flux, area and arc orientation, and integrate the normal strain over the interior. The first method shares its level rate with the R339 integral, so reconstructing that total is an algebraic check.

For the second method use [the velocity-loop rate of the level](../r339/REPLAY.md#independent-change-of-the-circulation-loop), fourth-order Cartesian differences of Bessel vorticity and normal velocity including off-plane evaluations, and the tangent **p**′ from Fourier differentiation of the Cartesian rim. The motion at a fixed ray angle is **e** (b − λ̇)/d. Subtract **u** and dot the result with **p**′ × ŷ. This measures the relative motion in the lab construction with the arc weight already included. It shares the geometry and the velocity kernel with the first method. A uniform shift of (+0.25, 0, −0.125) m/s changes b by −∇w · shift. Apply that shift to both the lab rate and velocity at fixed λ̇. R339 separately checks the recomputed level drift.

For a straight diffusing Gaussian column, ρ = a √[−log(1−f)] and c = 2νρ/a² everywhere. Entry is −4πν log(1−f) and exit is zero. For the opposing-motion control integrate q = 3[sin(2θ + φ) + b₀] over the two positive and two negative arcs. At zero bias the two rates are both 6 mm²/s. [Controls](controls.json) also cover near cancellation, nonzero bias, constant signs, tangency and near contact.

## Sign changes and sensitivity

Interpolate the **signed** q before taking its positive and negative parts. For a Fourier sum Re Σ cₖ exp(ikθ), bounds on the first and second derivatives are Bⱼ = Σ kʲ |cₖ|. On each angular interval with half-width h, require either |q(mid)| > h B₁ or |q′(mid)| > h B₂ with a numerical margin. The former excludes a root and the latter ensures monotonicity. Find every simple crossing including the periodic seam. Integrate by the Fourier primitive over the arcs. For the independent profile solve a periodic piecewise cubic for all its polynomial roots and integrate by its own primitive. Match by cyclic order and slope sign. These checks apply to interpolants. Refinement and direct evaluation at the recovered zeros check sampling.

Two zeros occurred on every physical rim. The smallest absolute fine slope exceeded 14.16 mm²/s per radian squared. The largest angular disagreement between the two methods was below 5.02 × 10⁻⁸ rad. A shift ε from a zero reassigns at most B₁ ε²/2 of the integral per root. Include the method shift, the last two root tolerance bounds and the last actual rate change. The maximum resulting charge was below 3.26 × 10⁻¹¹ mm²/s. Tests use a third, quintic interpolation with 48-point Gauss quadrature on each arc and re-evaluate the physical rate at both sets of zeros.

| Setting varied | Coarse / middle / fine | Largest coarse change | Largest middle change |
|---|---|---:|---:|
| Sources per ring | 128 / 256 / 512 | 1.71 × 10⁻¹³ | 2.56 × 10⁻¹³ |
| Radial Gauss order | 8 / 12 / 16 | 7.53 × 10⁻¹¹ | 1.28 × 10⁻¹³ |
| Angles | 32 / 64 / 128 | 4.35 × 10⁻⁹ | 1.57 × 10⁻¹³ |
| Relative level tolerance | 10⁻⁵ / 10⁻⁹ / 10⁻¹⁴ | 8.07 × 10⁻⁵ | 1.26 × 10⁻⁹ |
| Difference offset | a/32 / a/64 / a/128 | 5.38 × 10⁻⁵ | 3.17 × 10⁻⁶ |
| Zero brackets and tolerances | 128, 512, 2048 at 10⁻³, 10⁻⁶, 10⁻¹² rad | 5.59 × 10⁻⁷ | 6.40 × 10⁻¹³ |

Values bound the observed absolute changes from fine in mm²/s over both directions and the water term at both origins. The difference offset uses the second method. For zeros only the directional rates vary. On fine rows the largest local speed discrepancy was below 6.35 × 10⁻⁷ mm/s. The two directional calculations agreed within 6.91 × 10⁻⁷ mm²/s. The second reconstruction of the total agreed with R339 within 2.52 × 10⁻⁸ mm²/s. Moving the isolated ring between the two positions changed any rate by less than 3 × 10⁻¹⁴ mm²/s.

Follow the [preset plan](PLAN.md). Add the 0.0001 mm²/s floor, last changes, independent discrepancies, drift and zero sensitivities. For water also include the interior strain and R339 transport checks. A level-rate change δ affects each directional rate by at most |δ| ∮ ds/g at fixed geometry because the positive part is Lipschitz with constant one. Charge the full [R339 level-rate envelope](../r339/comparison.csv) to each direction. This intentionally counts some shared errors twice. Use the larger origin subtotal plus the absolute origin shift. Add uncertainties for every sum and difference, including pair minus isolated and the residual against R339. A sign requires uncertainty strictly below a quarter of the magnitude. These are numerical sensitivities at fixed inputs, without a model of errors in physical preparation.

## Data guide

- [Profiles](profiles.csv) store 128 samples per fine rim. Coordinates x,z are global mm. Angles in radians turn from the left ring’s outward radial direction toward ŷ crossed with that direction, opposite flight. The peak and line use their own origins. Arc weights are mm/rad, stretching and diffusion s⁻², gradient magnitude s⁻¹/m, speeds mm/s and signed densities mm²/s/rad.
- [Crossings](crossings.csv) list both methods, angles in radians and signed density slopes in mm²/s/rad². [Zero trials](zeros.csv) include the bracket counts, angular shifts and integral bounds. [Changes](changes.csv) contains the actual determinations at each resolution. [Checks](checks.csv) gives the two fine budgets, drift and residuals. Coarea is 10⁶ ∮ ds/g, level is s⁻¹ and level rate s⁻². The prefix alt denotes the second method.
- [Uncertainties](uncertainty.csv) contain the absolute charges in mm²/s. [Rates](rates.csv) contains the two isolated placements, the pairs and their differences. The two nonnegative rates have positive magnitudes in the isolated and paired rows. Differences are signed. Residual means reconstructed fixed minus the earlier direct rate. The plot rounds the unresolved isolated water rate to approximately zero and uses arrows proportional to relative normal speed at selected points.

## Reproduce from the repository root

Use a fresh disk directory, a single numerical thread and the [recorded environment](resources.txt). Substitute equivalent local interpreter and package paths if necessary. Exact bytes can depend on library versions. Start with the hashes and 75 tests. There is no time-history replay. Preserve partial output and stop on failure.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.exchange.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in 339 340 341 342 343 344; do
    ev=docs/physics-first/r$r
    sha256sum -c "$ev/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
done
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_exchange
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_exchange_check "$dir/r344"
for name in checks.csv rates.csv profiles.csv crossings.csv changes.csv zeros.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r344/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_exchange "$dir/r344" "$dir/exchange.png"
cmp "$ev/exchange.png" "$dir/exchange.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_exchange tests.test_ring_exchange_archive
```
