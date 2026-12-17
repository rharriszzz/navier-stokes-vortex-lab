# The longer transfers can turn a flow without an applied torque

**Scientific R304 · Request R321 · 17 December 2026.** Two small clockwise loops give R302 an exact angular momentum rate of **−1/12**. Reflect the flow and the rate becomes **+1/12**. Both should be zero. These are dimensionless rates per unit depth at one instant. The mass balance holds in every cell, and the total linear momentum and kinetic energy have zero rate of change.

A pair of equal and opposite forces can turn an object if they act along different lines. The same issue arises when the grid moves vertical momentum horizontally. The horizontal momentum moving vertically must provide the opposite turning effect. The [one-interval rule](FLUX_WORK.md) balances these effects at each corner for uniform density. The [longer transfers](TWO_INTERVAL.md) can upset the balance even when each component of momentum is conserved.

![Two unequal clockwise loops and their mirror image. Two corners contribute −1/24 each on the left and +1/24 each on the right.](r304/torque.png)

Arrow length gives speed. The larger loop is twice as fast. The zero surrounding flow extends beyond the crop. The two orange dots mark the entire imbalance. Both come from vertical momentum crossing in the x direction.

[Exact measurements](r304/controls.json) · [Tests and replay](r304/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Two ways to measure the turning effect

Use a square grid of spacing h with uniform density ρ, constant pressure and no stress. The face momenta mₓ and mᵧ sit at (x+h/2, y) and (x, y+h/2) for a cell centered at (x, y). Positive moment is counterclockwise. The face offsets are parallel to their own momentum components, so the perpendicular lever arms are y and x. About (a, b), the direct rate is

```text
T = h² [Σ (x−a) ṁᵧ − Σ (y−b) ṁₓ].
```

Use conservative momentum rates. With divergent velocity the face density changes, so multiplying acceleration by the initial density alone would omit part of the load. The total component loads vanish, which removes the dependence on a and b.

Independently, let Pᵢⱼ carry momentum component i across a cut normal to j. A transfer q from face k to face k+d transports momentum flux p = q(wₖ + wₖ₊d)/2 for the carried velocity w. Its two endpoint rates are −p/h and +p/h. For y momentum moving along x their lever arms differ by d h, giving +d h² p. For x momentum moving along y the sign reverses. Parallel transfers have equal lever arms. With all transfers inside the grid, summing over the intervening cuts gives

```text
T = h² Σ (Pᵧₓ − Pₓᵧ).
```

Each two-interval link appears **twice**. For the clockwise pair the short links contribute +1/12, and the long links contribute −1/12 at each of their two crossings. Counting each long link only once would incorrectly give zero. The [independent tally](../../physics_first/isolated_torque.py) uses finite slices and deposits each link on every intervening interface. It also reproduces the mass, momentum and kinetic rates in every momentum volume.

## When the two contributions cancel

Let Bⱼ denote a forward two-point mean, and let U = Bᵧ u and V = Bₓ v be the velocities averaged to each upper-right corner. At λ = 0 both cross fluxes equal ρUV pointwise. This proves zero torque for every compact velocity field at uniform density, including divergent fields.

For arbitrary λ, fix one component and direction. Write Fₖ for the original dual mass flux, Jₖ = λ(Fₖ+Fₖ₊₁)/2 for the long link and Sₖ = Fₖ−Jₖ₋₁−Jₖ for the short link. Sum over all cuts and subtract the zero-weight result. The two short contributions displaced by each long link give

```text
Σ δP = Σ Jₖ [(wₖ+wₖ₊₂) − (wₖ+wₖ₊₁)/2 − (wₖ₊₁+wₖ₊₂)/2]
     = ½ Σ Jₖ (wₖ₊₂−2wₖ₊₁+wₖ)
     = (λ/2) Σ Fₖ Δⱼ (Bⱼ w)ₖ .
```

Here Δⱼ is the centered second difference **without** division by h². The last line shifts one index in the sum. For y momentum crossing x, F = ρU and Bₓ w = V. The other direction exchanges U and V. Thus the exact prediction is

```text
T = (ρ h² λ/2) [Σ U Δₓ V − Σ V Δᵧ U].
```

The second differences act along different axes. Zero divergence does not make their sums equal. The formula holds for sums over the isolated patch. Individual corner contributions in the figure use the actual fluxes before any index shifts.

## A counterexample by hand

Use h = ρ = 1. Give the corner stream function ψ values A and B at relative indices (0, 0) and (2, 1), and zero elsewhere. Set u = −Dᵧ ψ and v = Dₓ ψ with backward differences. The cell divergence is exactly zero because the two differences commute. At corners, U is minus the centered y derivative and V is the centered x derivative.

Only two products in Σ U Δₓ V survive. At (0, 1), U = A/2 and the neighbor V at (1, 1) is B/2. At (2, 0), U = −B/2 and the neighbor V at (1, 0) is −A/2. There is no corresponding y overlap in Σ V Δᵧ U. This gives **T = λ A B/4**. Taking A = 1 and B = 2 yields −1/12 for λ = −1/6. This one example excludes exact angular momentum conservation for every nonzero constant weight in this particular family.

For the general field set u(0, 0) = 1, v(0, 0) = 1 and v(2, 0) = 2 with all other faces at rest. The peak absolute divergence is 2. Momentum contributes −1/2 to kinetic power and changing face density contributes +1/2. Both rules give zero net power.

| Input | λ | h² Σ Pᵧₓ | h² Σ Pₓᵧ | T from rates | T from cuts | Reflected T |
|---|---:|---:|---:|---:|---:|---:|
| Clockwise pair | 0 | 0 | 0 | 0 | 0 | 0 |
| Clockwise pair | −1/6 | −1/12 | 0 | −1/12 | −1/12 | +1/12 |
| General | 0 | 1/4 | 1/4 | 0 | 0 | 0 |
| General | −1/6 | 11/48 | 13/48 | −1/24 | −1/24 | +1/24 |

All eight cases agreed exactly with the prediction. Moving the origin to (7/3, −5/4) left every rate unchanged. Both [earlier control suites](r302/REPLAY.md) passed with their original limits.

## Decision

**R302 fails exact angular momentum conservation in the interior.** The defect is independent of the [earlier wall geometry error](DISK_SPOKES.md#outer-mesh-and-wall-torque). There is no wall here. The improved [circular vortex rates](CIRCULAR_TRANSFER.md) do not measure this integral error on asymmetric data.

Stop for review. The two loops occupy just a few cells. They establish a failure of the identity and give no estimate of its importance for resolved water flow. The [next proposed check](../../SESSION_HANDOFF.md#next-task) measures the false torque on a smooth tilted elliptical vortex at fixed physical size under grid refinement. No repair, time step or water release was attempted.
