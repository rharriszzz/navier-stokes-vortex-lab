# Can a compact momentum correction keep all three balances?

**Scientific R314 · Request R334 · 18 December 2026.**

**No.** For a correction using velocities within two grid spacings of each face, exact force, torque and kinetic work balance require a weighted sum of six acceleration responses to be **zero**. Matching the water's acceleration through order h² requires the same sum to be **one**. Both numbers are exact. No choice of coefficients in the specified family can do both.

This explains a limit of the [previous integrated check](TRANSPORT_BALANCES.md). There we put smooth divergence-free water velocities into the leading error formulas and integrated. Here the grid must balance **every** assignment of face velocities, including compressing flows. That requirement ties together the forces it can produce on different smooth flows. The six pairs of divergence-free flows below expose the conflict.

**Decision.** Stop before designing transfers for the full acceleration target. This leaves open whether the leading error could be a gradient, which would preserve circulation to this order while still changing the acceleration. No water comparison or time step ran.

[Plan fixed before solving](r314/PLAN.md) · [Exact contradiction](r314/certificate.json) · [Independent check](r314/controls.json) · [Replay](r314/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Six responses that cannot agree

Work at one instant with uniform density ρ, uniform pressure and no change to stress. For a stream function p take velocities U[p] = (−pᵧ,pₓ). The stored horizontal velocity u averages the first component along a vertical face, and v averages the second along a horizontal face. Use the [one-interval rule R301](FLUX_WORK.md#an-unexpected-identity-with-r297) as the reference. It has zero torque at this density, even on [divergent inputs](ISOLATED_TORQUE.md#when-the-two-contributions-cancel).

At an x face centered at zero, denote a quadratic response by G. Use the cross term

```text
G[p,q] = G(p+q) − G(p) − G(q).
```

This includes both orders of the product. Take the exact response to be the **transverse mean** of −(U · ∇)Uₓ. The required addition to R301 is the difference between the next two columns. Use grid units h = 1 to read the Taylor coefficients. Each coefficient in the stencil is a fixed dimensionless number. The first row sets the leading acceleration and the remaining five set coefficients of h².

| Streams p, q | Exact | R301 | Required addition | Weight | Weighted addition |
|:---|---:|---:|---:|---:|---:|
| y, xy | −1 | −1 | 0 | −1/4 | 0 |
| y, xy³ | −1/4 | −1/4 | 0 | 1 | 0 |
| x, y⁴ | 1 | 5 | −4 | 1/4 | −1 |
| x, x⁴ | 0 | 0 | 0 | −1/4 | 0 |
| y², xy² | −1/6 | 1/2 | −2/3 | −3/2 | +1 |
| y², x³ | 0 | 2 | −2 | −1/2 | +1 |

For example, x gives a uniform upward velocity of one. The stream y⁴ gives horizontal speed −4y³. Transport by the upward velocity gives horizontal acceleration 12y², whose mean on [−1/2,1/2] is one. The horizontal velocity means one row above and below are −5 and +5. The centered R301 rate is five. Fixing just this cross term contributes −1 to the weighted sum. The two mixed flows in the last rows require +1 each. The total is **+1**.

These polynomials specify local Taylor data. They need no outer boundary condition. One may cut off the stream smoothly outside the neighborhood without changing the test. We use compact-support identities on independent face variables, never a torque integral over an unbounded polynomial.

## What conservation requires

Keep the [face mass derivative and kinetic sum](FLUX_WORK.md#predictions-before-measurement). Let W denote stored velocities and add ρQᵢ(W)/h to the conservative momentum rate at face i. The acceleration increment is Qᵢ/h. In the power derivative Wᵢṁᵢ − Wᵢ²ṙᵢ/2 the density term stays the same, including on divergent inputs. Hence after common factors drop out the new terms must satisfy

```text
Σ Qₓ = Σ Qᵧ = 0                 component forces
Σ (x Qᵧ − y Qₓ) = 0             moment of forces on finite supports
Σ (u Qₓ + v Qᵧ) = 0             added kinetic work.
```

Each sum uses the corresponding staggered output locations. Every quadratic product in the first two lines and every cubic product in the third must have coefficient zero because we can set finitely many velocities independently. Collect equal products up to translation. For each input pair the force coefficients vanish separately, so the torque origin may be chosen separately for that pair. For force and work, translation cancellation also holds on a periodic grid, including when short periods identify samples. No periodic lever arm is used.

The [longer transfers](TWO_INTERVAL.md#what-crosses-each-interface) give one example of how local kinetic exchange implies a global identity. Here we ask only for the global identities. Any local flux construction realizing this family and these balances would have to pass them too.

## A direct check of the zero

Call the weighted sum in the table applied to Qₓ **Lₓ**. Form Lᵧ by exchanging axes and components. The stream changes sign under this exchange, which drops out of a quadratic response. The square symmetry requires Lᵧ = Lₓ. We show **Lₓ + Lᵧ = 0** by writing its coefficients as weights on the three vanishing sums above.

Set the output at zero. Let the two inputs be at r = (a,b) and s = (c,d) in **whole grid spacings**, with the u input first for a mixed pair. A single coefficient in Qₓ makes the following contribution per unit coefficient to Lₓ. These expressions follow by inserting the six pairs of face means. For example, xy³ has means (−x(3y²+1/4), y³) at the corresponding face centers.

| Input components | Multiplier in Lₓ |
|:---|:---|
| u, u | 3[ab² + cd² − 2bd(a+c)] |
| u, v | d/4 − d³ − b³ + 3bd² + 3bc² |
| v, v | −a³ − c³ − (a+c)/4 |

Write (X,Y) = s−r, m = (r+s)/2 and k = 3(X²+Y²)/2 + 1/4. For that input pair take the following force and torque weights.

| Inputs | Force weight f = (fₓ,fᵧ) | Torque weight t |
|:---|:---|:---|
| u, u | (0,0) | −6XY |
| u, v | (−kY,kX) | 3(X²−Y²) |
| v, v | (0,0) | +6XY |

Subtract fᵢ + t ℓᵢ from the multiplier for output i, where ℓₓ = mᵧ and ℓᵧ = −mₓ are its torque arms about the midpoint of the two inputs. For each fixed input pair these subtractions, weighted by the corresponding stencil coefficients and summed over the possible outputs, give zero by force and torque balance. What remains is a single symmetric weight on the **three** sites in the work product, independent of which site supplied the output.

- **Three u sites.** With coordinates (xⱼ,yⱼ), the remainder is
  `3 Σⱼ xⱼ [(yⱼ−yₖ)² + (yⱼ−yₗ)² − 2(yₖ−yₗ)²]`, where k and l are the other two indices. The brackets sum to zero, so translation leaves it unchanged. For three v sites exchange x and y.
- **Two u sites and one v site.** Measure the two u sites from the v site, calling their coordinates (A,B) and (C,D). The remainder is
  `H = −B³ − D³ − (B+D)/4 − 3(C−A)(D−B)(A+C)`.
  For a v output this follows from the v,v multiplier with axes exchanged. For a u output at zero with inputs u(r), v(s), substitute (A,B) = (−c,−d) and (C,D) = (a−c,b−d). This gives the u,v multiplier minus (fₓ + t ℓₓ). H is unchanged by exchanging the two u sites. For two v sites exchange axes and components.

Group all translated copies of the same triple together. Its remaining terms give the symmetric weight times the coefficient of that triple in the work sum, which is zero. Repeated sites count with the multiplicity of the actual polynomial product. This proves Lₓ = Lᵧ = 0. The [independent check](../../physics_first/compact_momentum_check.py) evaluates the decomposition on all 861 raw products. Together with the table it gives the contradiction **0 = 1** without a rank estimate.

## How the exact calculation found the six pairs

The [basis and limits](r314/PLAN.md) were fixed first. The [solver](../../physics_first/compact_momentum.py) uses **half spacings** for integer site labels. Relative to an x face, u offsets are even-even, v offsets odd-odd. The closed square [−4,4]² has 25 u and 16 v faces. Every unordered pair, including squares, has one coefficient. The 861 products include 49 forced to zero by a sign-reversing symmetry. For a reflection with signs (sₓ,sᵧ), the coefficient transforms by sₓ times the two input signs. The 812 surviving products reduce to 210 independent coefficients. Exchanging axes gives the y output. These transformations generate all square rotations and reflections.

For accuracy, take all local stream monomials of degrees 1 through 4. Total velocity degree n in a product contributes hⁿ to Q and hⁿ⁻¹ to acceleration. Half-turn symmetry makes the even n coefficients vanish. Requiring the exact transverse acceleration through h² therefore uses n = 1 and 3, leaving O(h⁴) on smooth solenoidal data. These stream terms span the divergence-free velocity Taylor coefficients in two dimensions. They give six linear-by-constant cross terms and 22 cubic-by-constant or quadratic-by-linear terms. No exact sampled power condition is imposed at finite h.

The face means come from endpoint differences of the stream. For p = xᵃyᵇ and q = xᶜyᵈ, the ordered continuum contribution −(U[p] · ∇)Uₓ[q] is d[a(d−1)−bc] xᵃ⁺ᶜ⁻¹ yᵇ⁺ᵈ⁻², with zero derivative terms omitted. At the x face only a+c = 1 survives. Average the remaining even power n of y as 1/[(n+1)2ⁿ] and odd powers as zero. Add both orders and subtract the R301 response. The [tests](../../tests/test_compact_momentum.py) verify all 28 targets against separate integration and the actual R301 rates.

| Constraint | Rows built | Rows used through first contradiction | Added pivots | Nonzero weights in contradiction |
|:---|---:|---:|---:|---:|
| Work | 1,004 | 1,004 | 131 | 123 |
| Force | 128 | 128 | 4 | 4 |
| Torque | 112 | 112 | 5 | 5 |
| Degree 1 | 6 | 6 | 2 | 1 |
| Degree 3 | 22 | 14 | 6 | 5 |

Elimination stopped at row 1,264 of 1,272. Those rows have coefficient rank 148 and augmented rank 149. Eight unused equations cannot restore consistency. The [138 signed weights](r314/certificate.json) cancel every column and leave one on the right. An independent calculation placed the named monomials at explicit sites, enumerated possible output faces and recomputed the response targets on both axes. It verified the same contradiction without importing the solver. The shorter proof above was obtained from those six responses after elimination.

## What remains open

[R313](TRANSPORT_BALANCES.md) showed that the two leading errors can cancel in the integrated balances on smooth divergence-free data. This calculation requires exact grid identities for arbitrary inputs and agreement of the **whole acceleration vector** on smooth solenoidal inputs. It rules out that combination for the specified family. It does not establish that a particular circulation sign must be wrong or set an error floor on a given vortex.

The [R315 follow-up](GRADIENT_MOMENTUM.md) found that the same exact balances allow the leading error to be a gradient. This protects the leading curl while leaving a real force error that needs [separate scrutiny](../../SESSION_HANDOFF.md#next-task). Pressure, viscosity, the mass equation and the solver remain unchanged. No new transfer, fitted repair, wider family, vortex comparison or time evolution was attempted.
