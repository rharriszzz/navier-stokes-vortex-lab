# Two line integrals with identical square means

**Scientific R439 · Request R461 · 2 January 2027 UTC**

[Report and figure](../RING_SQUARE_FLUX.md) · [Frozen plan](PLAN.md) · [Inputs](inputs.sha256)
· [Checks and timings](resources.txt) · [Clean replay](#clean-replay) · [Reader](#reader)

## The one observation

Reopen [R375](../r375/direct_observations.csv) and [R379](../r379/REPLAY.md#recover-the-measurement-first)
at `gap_high,lower,0.5`. The gap is 9 mm, core scale 2 mm,
circulation 3,600 mm²/s per ring and tilt 30° per ring. Use laboratory
x,z at y = 0. Keep the two known sections on the left ring. Each
encloses half its initial circulation in its own positive sense.
The facing curve has σ = +1 and runs clockwise in x,z. The far curve
has σ = −1 and runs counterclockwise. On both curves the **outward**
normal times arclength is σ(−dz, dx). The subtraction of the two
outward flows is a separate sign.

Grid centers are w(i+p,j+q), where w = 0.500 mm and
(p,q) = (17082,32254)/32768. The pitch, actual square width and
assumed width are all w. The [recovery code](../../../physics_first/ring_square_reading.py)
reproduces the 512-source velocity and the original 8 × 8 quadrature
at the [110 centers per side](../r375/direct_nodes.csv). It compares
both coordinates and [both velocity components](../r379/velocities.csv)
at all 220 addresses. The patches do not share addresses. Each is
a complete 10 × 11 rectangle of centers on the same infinite lattice.

The full-square inverse corrects each cubic basis polynomial H by
H − H″/24 in grid units before the two axes are multiplied. Retain
its [signed coefficients](../r379/weights.csv), including zeros.
The [eight products](recovery.csv) use two origins (vorticity peak
and reference centerline), two sides and both angular integration
and an independent spline construction. The two sets of 26 cuts
per curve serve different purposes. Reconstruction changes stencil
on **center lines**. The nearest square changes at **halfway lines**.
For the original observations compare the signed contrast and its
percentage with exact products of the stored binary64 coefficients
and velocities. Preserve the [direct intervals](reference.csv), including
all previous numerical charges. See [R379](../r379/REPLAY.md#from-an-outline-integral-to-weights)
for the two inverses and original error checks.

| Quantity | Central value | Lower limit | Upper limit |
|---|---:|---:|---:|
| F, facing reconstruction (mm²/s) | −8.278988598024767 | −8.279008598686131 | −8.278968597363404 |
| B, far reconstruction (mm²/s) | −0.6081946106775842 | −0.6082146107916564 | −0.608174610563512 |
| K, factor from the 8 mm case | 1.069494664134831 | 1.0694857751794182 | 1.069503553166605 |
| E, paired minus isolated rate (mm²/s) | −8.281259801078473 | −8.281300604204105 | −8.281218997952841 |
| P, signed discrepancy (%) | −0.934478132458031 | −0.9363154226929364 | −0.9326408446679023 |
| S, points per mm²/s | −12.914637263228357 | −12.914808235731865 | −12.914466293331753 |

    P = 100 [K(F−B)−E]/E                 S = 100 K/E

Reproduce the archived order of operations and directed interval
rounding first. For each of 1+P and 1−P, use the rational center m
obtained from the stored P and the saved outward endpoints l,u.
The original test requires m to exceed four times **both** numerical
deviations. The two remaining amounts in percentage points are

    t₁ = 4l−3m             t₂ = 5m−4u             r = min(t₁,t₂).

| Direction | t₁ | t₂ |
|---|---:|---:|
| Lower, 1+P | 0.0581727066023472 | 0.0581727163814541 |
| Upper, 1−P | 1.92712898129752 | 1.92712897151841 |

These are display values. Compare [all four fractions](decisions.csv)
with the [original conditions](../r379/conditions.csv). Never substitute
the printed percentage, the point limit or an all-position margin.

## The unknown quantity

For two possible fields let e(x,z) be the **difference** of their
in-plane velocities, in mm/s. Its two components have exact zero
mean over every original square. Write C₊ and C₋ for the fixed
facing and far outlines. We ask about the true line integrals

    J = ∮C₊ e·n ds − ∮C₋ e·n ds            (mm²/s).

Assume ‖e(x)−e(y)‖₂ ≤ L ‖x−y‖₂ with L ≥ 0 in s⁻¹, at least for
each point of the curves and points in its nearest square. Our
examples satisfy the bound on the whole plane. L requires independent
evidence. If only separate slope bounds for the two fields are known,
their sum bounds the difference.

The reconstruction sees no change, so F, B and P stay fixed.
Compare S J to the two amounts of room as a **reference**. Positive J
gives negative S J and spends the lower room. Negative J spends the
upper room. This is a test on the line integrals. Another snapshot
could have another E and another relation between a line integral
and the motion of an area. Nothing here updates the old estimate or
supplies a new paired minus isolated rate.

## An upper bound on hidden flow

Take Y uniform on a measured square centered at c. Its vector mean
of e vanishes. For x on either outline,

    ‖e(x)‖₂ ≤ E‖e(x)−e(Y)‖₂ ≤ L E‖x−Y‖₂ ≤ L d,
    d² = E‖x−Y‖₂² = ‖x−c‖₂² + w²/6.

Each coordinate contributes variance w²/12. Use the minimum d
over all measured centers. As the widths are equal, it is attained
at a nearest center. A covering square on this lattice supplies one,
even when an edge gives a tie. [Support](support.csv) and the
[ordered walks](arcs.csv) certify coverage. The integral of d ds
has units of mm². From the two [side calculations](sides.csv) the
peak values are 2.9675676075211563 and 2.961937009984724 mm²,
for a total C of 5.92950461750588 mm². Thus |J| ≤ C L with
the upper endpoint of C used for a bound. No cancellation between
sides was assumed.

### An improvement from the same square

For R = ‖x−Y‖₂ and u = ‖x−c‖₂²/w² on a covering square,
0 ≤ u ≤ 1/2 and d² = w²(u+1/6). The farthest-corner bound gives

    R ≤ w(√u + 1/√2) ≤ 2d.

Indeed, 4d²/w² − (√u + 1/√2)² = 3(√u−√2/6)². Each
centered uniform coordinate has fourth moment w⁴/80. Independence
and vanishing odd moments give

    Var(R²) = w⁴(1/90 + u/3)
            = (2/5)d⁴ + w⁴ u(1−2u)/5  ≥  (2/5)d⁴.

Since R+d ≤ 3d,

    d − E R = E[(R−d)²]/(2d)
            ≥ E[(R²−d²)²]/(18d³) ≥ d/45.

This makes **44/45** times the same integral a sufficient coefficient.
The improved peak sum is 5.79773784822797 mm². Its enclosed upper
endpoint including both origins is below 5.797737852 mm². The factor
uses the shape of the averaging window, with no additional reading.

## Certifying the integrated coefficients

The [integer calculation](../../../physics_first/ring_square_interval.py)
treats the [saved Fourier coefficients](geometry.csv) and origins as
exact real inputs equal to their binary64 values. Use the original
128-ray interpolation with all 65 modes,

    R(θ) = Re Σ cⱼ exp(i jθ),
    p(θ) = o + R(θ) (cos θ, −σ sin θ).

Here R denotes radius and p a position. Put bⱼ = |Re cⱼ|+|Im cⱼ|,
m = b₀ − Σⱼ>₀ bⱼ, Rᵢ = Σ jⁱ bⱼ and Pᵢ = Σ(j+1)ⁱ bⱼ.
The constant mode is positive real. The bounds cover |R⁽ⁱ⁾| and
‖p⁽ⁱ⁾‖ for i ≥ 1 by the product rule. We check m > 1.5 mm and
m > R₂. Hence speed is at least m and
R² + 2R′² − R R″ > 0. The closed polar graph is simple and
strictly convex. Each straight line has at most two intersections.

### Nearest centers and crossings

Bound each coordinate between 64 equally spaced vertices, including
the last chord back to the first. Linear interpolation errs by at
most P₂(2π/64)²/8. This gives [outer ranges](support.csv) strictly
inside each measured patch. A radial bound alone included two
additional horizontal lines for each centerline origin. The chord
bound proves they miss. For **every** halfway line in the remaining
ranges require exactly two disjoint sign-changing brackets. Each
has half width 2⁻³⁸ radians about a proposed root from the angular
code. Verify both signs by interval evaluation and require a single
crossed line per bracket. Convexity exhausts all possibilities.
An unverified cut, tangency, corner or seam crossing stops this test.

Between brackets certify the center at a midpoint, check each
transition to an adjacent square and check closure across θ = 0.
There are 14 vertical and 12 horizontal crossings per curve.
The periodic seam splits one arc, giving 27 intervals per pass
and 108 in total. The two origins parameterize the outlines
differently. The same measured centers are used for both.

### Integration errors

Integer endpoints in units of 2⁻¹²⁸ enclose every arithmetic operation.
Use 16 arctan(1/5) − 4 arctan(1/239) for π with 32 alternating terms
and the next term as remainder in each series. Reduce trigonometric
arguments to absolute value at most one. Use Taylor polynomials
through degrees 33 and 32, widening both by 1/33!. Use integer square
roots with outward endpoints. Evaluate modes through 16 explicitly.
Bound the remaining contributions to R and R′ by Σ bⱼ and Σ j bⱼ
over **all** omitted indices. These are the two tails in the
[enclosures](enclosures.csv).

Integrate speed, d times speed and the signed wave flux defined
[below](#a-wave-across-both-patches). Within each trimmed arc of
angular width h, use n = ceil(4096 h/(2π)) full Simpson panels
rounded safely upward. For a uniform fourth derivative bound M₄
the absolute error on that arc is at most

    M₄ h⁵ / (2880 n⁴).

For a vector v, differentiate g² = v·v with g = ‖v‖ ≥ gₘᵢₙ.
If Vⱼ bounds ‖v⁽ʲ⁾‖, then a bound Bⱼ for |g⁽ʲ⁾| follows recursively,

    Bⱼ = Vⱼ + Σ₀<ᵢ<ⱼ binom(j,i) (Vᵢ Vⱼ₋ᵢ + Bᵢ Bⱼ₋ᵢ) / (2gₘᵢₙ).

The leading term uses |v·v⁽ʲ⁾|/g ≤ Vⱼ. For speed use Vⱼ = Pⱼ₊₁
and lower bound m. For d use v = (p−c,w/√6), Vⱼ = Pⱼ for
j ≥ 1 and 1/5 < d < 41/100 mm. For a wave component use k = 4π
in mm⁻¹. Differentiating the complex exponential gives bounds
A₀ = 1 and Aⱼ = 13 Σᵢ₌₀…ⱼ₋₁ binom(j−1,i) Pᵢ₊₁ Aⱼ₋₁₋ᵢ,
since k < 13. The wave vector's derivative norms are bounded
by Aⱼ/8 since √2/k < 1/8. Combine derivatives by the binomial
product rule, using Cauchy–Schwarz for the normal flux.

Add the errors over all panels. Cover the omitted edge strips by
their total width times a uniform integrand bound, respectively
P₁, 0.41 P₁ and P₁/8. The arc intervals include the Simpson error.
The full intervals add the crossing charge. Across 16,441 panels,
the largest half width of a reported envelope or wave interval is
below 1.624 × 10⁻⁹ mm², well inside the 10⁻⁶ mm² gate. The lengths
are checked separately in mm. These bounds concern the represented
curves. They cannot certify the release model or all previous
quadratures.


## Why the snapshots preserve the readings

Both examples use a smooth planar potential φ with e = (∂x φ, ∂z φ).
For a smooth even cutoff χ equal to one near y = 0 and of compact
support, set

    Φ(x,y,z) = y χ(y) φ(x,z),
    w = (∂x∂y Φ, −∂x² Φ − ∂z² Φ, ∂z∂y Φ).

Mixed partials commute, so div w = 0. At y = 0 the field is
(∂x φ, 0, ∂z φ) and the normal component is odd across the plane.
The normal vorticity ∂z w_x − ∂x w_z vanishes everywhere and the
circulation of a gradient around any closed planar loop is zero.
Thus adding either field leaves the normal vorticity map and the
original circulation targets unchanged. A nonzero planar divergence
is balanced by the y derivative of the normal velocity. The
construction is in free space, or inside a domain containing the
support with room for the transverse cutoff. It establishes no
boundary control or free duration.

The cancellations below are exact for uniform square means.
They apply to **any** base field with those readings. The original
numerical averages themselves used quadrature. Even if we prescribe
the saved numbers as exact, compatible smooth snapshots exist in
this unconstrained setting. To correct any finite discrepancies
on either rectangular patch, the integral of ∂x φ over each cell
equals the right edge integral of φ minus the left one. Set the
leftmost edge integral in each row to zero and accumulate the
required differences across the row. Independently accumulate the
∂z corrections up each column on horizontal edges. A smooth bump
on the interior of each edge with unit line integral, supported
away from all other edges, realizes each assigned value after
scaling. Sum the potentials and extend as above. This existence
argument imposes no bound on a common base correction. L concerns
only the subsequent **difference**. No correction is applied to
the archived data.

### One arc inside one square

On the facing peak curve use θ = π as arclength origin, unit
tangent T, outward normal N, signed outward distance a and signed
arclength s. The lab square has indices (−13,−16), centered at
(−6.239349365234375, −7.507843017578125) mm. Write

    X(s,a) = γ(s)+aN(s),    T′ = −κN,    N′ = κT,    D = 1+aκ.

The [local certificate](local.csv) uses
κ ≤ P₂/m² and |dκ/ds| ≤ P₃/m³ + 3P₂²/m⁴, by differentiating
the determinant formula for curvature. The upper bounds are
0.611101691423 mm⁻¹ and 1.498612216188 mm⁻². At θ = π,
|Tₓ| ≤ R₁/m ≤ 0.003363691791. The half widths after smoothing
are a₀ = 0.1959375 mm and s₀ = 0.165 mm. D exceeds 0.8802
throughout the full strip of parallel curves.

For completeness, D > 0 here also gives unique coordinates.
For fixed a the tangent is D T. Its direction turns strictly once.
Projection onto any fixed normal N(s*) has a unique maximum at
s* and a unique minimum at the opposite normal. Thus the offset
curve is simple, with supporting projection γ(s*)·N(s*)+a.
For distinct offsets the larger support in every direction
precludes intersection. Also s₀ is less than half a circuit.
The tube therefore defines smooth coordinates with room to
extend by zero.

At the center of the arc let δx,δz bound the distances from the
square center in each coordinate, t bound |T_x(0)| and k₀ bound κ.
Then the entire support lies within the following distances of the
square center,

    δx + t s₀ + k₀ s₀²/2 + a₀ ≤ 0.218464159998 mm,
    δz + s₀ + a₀(t+k₀ s₀)    ≤ 0.226514380050 mm.

Use |N_z| = |T_x| and |dT/ds| ≤ k₀. The remaining clearance is
at least **0.023485619950 mm**. No other measured square or far
arc touches that support.

Take h = 0.190 mm and b = 0.160 mm. In dimensionless coordinates
let v be even, linear between (0,1), (1/16,1), (11/16,−4/5)
and (1,0), and zero beyond. Its integral on [0,1] is zero.
Its odd primitive f₀ from zero is compactly supported and reaches
17/72 in magnitude where v first vanishes. Let q₀ be even, equal
to 1−2t² on [0,1/2], 2(1−t)² on [1/2,1] and zero beyond.
Its integral on the line is one.

Convolve f₀ and q₀ separately with the even unit-mass bump
proportional to exp(−1/(1−(32t)²)) for |t| < 1/32 and zero
outside. Write the smoothed functions as f₁,q₁, and set
f(a) = h f₁(a/h), q(s) = q₁(s/b). The smoothing preserves
oddness of f and the integral of q. Since v is one throughout
the smoothing radius about zero, f′(0) = 1. The support
half widths are 33h/32 and 33b/32 as used above. We have

    |f| ≤ 17h/72,    |f′| ≤ 1,    |f″| ≤ 72/(25h),
    |q| ≤ 1,         |q′| ≤ 2/b,  |q″| ≤ 4/b².

Take φ = A f(a) q(s) with speed amplitude A in mm/s. The
potential vanishes on every measured edge. Integrating either
partial derivative over a square therefore gives zero. On
the facing outline ∇φ = A q(s) N. Its circulation change
vanishes and its **outward flow change is exactly A b**.
The far change is zero. This identity uses arclength on the
specified peak curve. It needs no quadrature or transfer from
a second fitted outline.

For unit A the Hessian in the orthonormal frame N,T has entries

    Hₙₙ = f″ q
    Hₙₜ = f′ q′/D − κ f q′/D²
    Hₜₜ = κ f′ q/D + f q″/D² − a (dκ/ds) f q′/D³.

These follow by differentiating the gradient N f′q + T f q′/D
along ∂ₐ and D⁻¹∂ₛ. Substitute the bounds above, using the
lower D throughout. The maximum absolute row sum bounds the
operator norm by symmetry. Rounding the resulting bound upward
gives Bₐ = **29.800459681128 mm⁻¹**. The gradient extends
smoothly by zero, so its global planar Lipschitz constant is
at most |A| Bₐ. Choose A = ±L/Bₐ. This gives |J| = b L/Bₐ,
about 0.00536904469636 L. The [arclength checks](arclength.csv)
at orders 16 and 32 independently integrate the convolved profile
on the original curve. Both agree with b within 4.8 × 10⁻¹¹ mm.
The proof uses b exactly.

### A wave across both patches

Write X,Z for coordinates relative to the respective **peak**,
even on a centerline-origin pass. Set k = 2π/w = 4π mm⁻¹.
Use φ₀ = −[cos(kX)+cos(kZ)]/k². On the flat part of a cutoff,
the unit-amplitude planar change is

    ∇φ₀ = (sin(kX),sin(kZ))/k.

Every measured square covers exactly one period in each direction.
Each component averages to zero for every phase. There is no
assumption about the change at individual point samples. In
particular, merely translating full-width squares within the flat
part cannot reveal the wave. No phase was selected to fit a target.

For a compactly supported field use a radial cutoff ψ on each
patch. Before smoothing, it is one to 5.25 mm and zero from
11.75 mm. In between, use the same decreasing quadratic pieces
as q₀ on [0,1], rescaled to this interval of length 6.5 mm.
Convolve in radius with an even nonnegative smooth unit-mass bump
of radius 0.25 mm. Thus ψ is one through 5 mm and zero from 12 mm.
Every measured corner is within 3.793 mm of its peak and the two
peaks are over 29.866 mm apart. The [two taper disks](taper.csv)
are disjoint and all outlines and squares lie on their flat parts.

The radial derivative is bounded by M₁ = 2/6.5. For the Hessian
use M₂ = max(4/6.5², M₁/5), including the tangential eigenvalue
ψ′/r. The planar Hessian of φ₀ is diagonal with entries of
magnitude at most one. The product rule gives

    ‖H(ψ φ₀)‖₂ ≤ 1 + 2 M₁ √2/k + M₂ 2/k² ≤ B_w = 1.070454168506.

Take φ equal to A times the facing potential **minus** A times
the far potential, including the tapers. Since their supports are
disjoint, the planar Lipschitz constant is at most |A| B_w globally.
Here A has units of s⁻¹. For unit positive amplitude without the
far sign flip, the two peak-origin outward integrals are
0.28238722436550456 and 0.282386995901378 mm². With the flip
they **add** in J. Taking A = ±L/B_w gives a central |J| near
0.527602429775317 L. The combined coefficient with both origin
enclosures lies between 0.527602426999 and 0.527602432523 mm².

At L = 0.008540364 s⁻¹ the chosen positive amplitude is about
0.00797826217 s⁻¹. On the patches |A|/k < 0.635 µm/s per
component and √2 |A|/k < 0.898 µm/s for the vector. These are
differences in a constructed example. They set no specification
for hardware. The [six sign checks](examples.csv) use −1, 0 and
+1 times each amplitude normalized to unit slope allowance.
Both examples are linear in amplitude.


## Strict comparisons and the remaining gap

Let C be a central positive coefficient in mm² per unit slope
allowance, with integral sensitivity R. Then |S| C L has units
of percentage points. Retain the original numerical floors.
For each side and origin use the [13 calculations](refinements.csv).
They vary source count 128/256/512, radial order 8/12/16, angular
count 32/64/128, level digits 5/9/14 and Gauss order 4/8/12,
plus a spline and a (3,−2) integer relabeling. For each integral
charge 0.00002 mm² per side, each last change, the independent
difference, the relabeling difference and the largest deviation
to the certified integral endpoints. Charge the bulk check too for
the wave. The same bookkeeping on length uses mm. See [costs](costs.csv).

Round each positive change upward in units of 10⁻¹². Add the
origin shift to the larger subtotal and sum across sides. Apply
44/45 or divide by the taper bound to **both** the central sum
and its cost when converting to the corresponding response.
For the local construction C = b/Bₐ is exact and R = 0.
Analytic bounds on the slope are already rounded up. Using a
larger slope bound reduces the chosen amplitude.

For s = |S|, let sₘₐₓ and sₘᵢₙ be its outer limits, and Δs
its larger numerical deviation. The [decision code](../../../physics_first/ring_square_flux.py)
uses exact fractions for

    G = s C                  D = sₘₐₓ R + Δs C.

The first term of D includes the product of both uncertainties.
The central change is deterministic. The uncertainty of that
change enters the [fourfold test](../r379/REPLAY.md#why-the-cutoff-is-open).

* For an upper bound, require **(G+4D)L < r** for each direction.
  This covers the worst loss G L of the central margin and a
  possible increase D L in either numerical deviation. The two
  inequalities are strict. Equality is excluded.
* For a constructed example, **(G−4D)L ≥ r** suffices to reach
  the room even after subtracting four times the added sensitivity.
  This is conservative evidence of an attainable change. It need
  not give the smallest slope for that example. A failed upper
  test by itself proves no such change.

The [decisions](decisions.csv) retain three different contacts.
`central_contact` uses G alone. `with_scale_endpoints` uses the
coefficient enclosure and the appropriate outer scale magnitude,
sₘₐₓ Cₕᵢ for an upper bound and sₘᵢₙ Cₗₒ for an example. This
checks the represented curves with the archived scale interval.
`contact` uses G+4D or G−4D, including the empirical sensitivity
allowances. In every row, check that the last test is at least
as conservative as the endpoint test.

| Smaller room | Central contact (s⁻¹) | With scale endpoints (s⁻¹) | With fourfold cost (s⁻¹) |
|---|---:|---:|---:|
| Root mean square | 0.000759658928 | 0.000759648871 | 0.000759598205 |
| Improved bound | 0.000776923904 | 0.000776913618 | 0.000776861801 |
| Single arc | 0.838957650490 | 0.838968757143 | 0.839002079546 |
| Wave | 0.008537491243 | 0.008537604312 | 0.008540363201 |

This table shows approximations. For exact contact T use the printed
protective slope (ceil(10⁹ T)−1)/10⁹ and the example slope
(floor(10⁹ T)+1)/10⁹. The reader compares the exact fractions.
For example, at 0.000776861 s⁻¹ the smaller remainder of the
improved test is just over 5.99 × 10⁻⁸ points. At 0.008540364 s⁻¹
the wave clears that same limiting test by over 5.44 × 10⁻⁹ points.
Exhausting **one** of the two required inequalities suffices.
See `remaining_minus` and `remaining_plus` for both, including their
signs. The gap factor between the two conservative contacts is
about 10.9934. Even the endpoint-only comparison leaves a gap.
This uncertainty is much larger than the integration allowance.

## Independent checks

1. The [reconstruction](../../../physics_first/ring_square_flux_check.py)
   requires each split 12-point Gauss result on the fine Fourier
   curve to lie in its integer enclosure. Independently solve each
   crossing on the periodic 512-piece Cartesian spline. Use all
   220 addresses for a direct nearest-center search. Recover the
   complete ordered walks. The largest corresponding root shift
   on changing representations is below 1.53 × 10⁻¹⁰ radians.
   Require the original areas within 10⁻⁸ mm². Each last change
   and independent comparison must fit inside its floor.
2. For the wave, integrate cos(kX)+cos(kZ) over the spline
   interior independently of the normal flux. Map (θ,t) to
   o+t(p(θ)−o), 0 ≤ t ≤ 1. The Jacobian is
   t σ[(z−o_z)x′−(x−o_x)z′]. Check its orientation and use
   12 nodes per knot interval and 32 radially. The largest
   difference from a central wave flux is below 5.05 × 10⁻¹¹ mm².
   Check the tangential integral against zero separately.
3. The [50-digit verification](../../../tests/check_ring_square_flux.py)
   imports no calculation code. It computes π by the arithmetic
   and geometric mean iteration, evaluates all 65 modes and the
   derivative by Horner's rule, and independently finds all 104
   bracketed roots by Newton iteration. It checks every trimmed
   arc against its interval, then integrates to the actual roots.
   It constructs 32- and 48-point Legendre rules, checks all their
   polynomial moments and searches all 220 centers at every node
   of the higher rule. The maximum change per arc across both
   orders and five integrands was below 8 × 10⁻²¹. The 12 whole
   integrals agree with their central values within 10⁻¹² in
   their respective units. The decimal comparison checks the
   proof independently and is itself a numerical check.
4. [Synthetic controls](../../../tests/test_ring_square_flux.py)
   check signed interval operations, tails, trigonometry, input
   rejection, both orientations on a displaced disk, known area,
   perimeter and wave flux, a seam tangency, missing, displaced
   and duplicate cuts, support failure, both smooth profiles,
   moment identities, taper separation and strict equality.
   For a disk of radius r the area integral of the two cosines
   centered on that disk is 4π r J₁(kr)/k, from angular integration
   and (x J₁(x))′ = x J₀(x).
5. The [archive tests](../../../tests/test_ring_square_flux_archive.py)
   recover both sample digests and eight signed products from
   the saved numbers, all four margins, support and adjacency,
   arc sums, charges and slope certificates. They repeat the wave
   integration on 1,024 unsplit angles for both signs and zero
   on both sides and origins, check all 440 component averages,
   reconstruct every threshold and test the reader on either
   side of contact and on corrupted data. In temporary copies, alter
   one field at a time in ten ways. Require the independent check to
   reject the intended change and pass on the originals before and after.

## Reader

Use the [standard-library reader](../../../physics_first/ring_square_flux_query.py)
from repository root. Give an independently justified nonnegative
L in inverse seconds. A fraction and its exact decimal equivalent
give the same result. It checks the digest of `decisions.csv` before
using it. Printed upper amounts round up and example amounts round
down, independently of the exact decision. The sign printed is
that of J.

```bash
python3 -BS -m physics_first.ring_square_flux_query 0
python3 -BS -m physics_first.ring_square_flux_query 0.00075
python3 -BS -m physics_first.ring_square_flux_query 0.001
python3 -BS -m physics_first.ring_square_flux_query 0.009
python3 -BS -m physics_first.ring_square_flux_query 0.29
```

| L (s⁻¹) | Positive J | Negative J |
|---:|---|---|
| 0 | Protected | Protected |
| 0.00075 | Protected | Protected |
| 0.001 | Unresolved | Protected |
| 0.009 | Wave reaches the limit | Protected |
| 0.29 | Wave reaches the limit | Wave reaches the limit |

## What is hardest to do in water?

A producer would still have to demonstrate repeatability of gap,
tilt, circulation, core profiles and wake together at a matched age
after detachment. A measurement would have to constrain differences
**within** each averaging window through the filled tank. Consider
whether a finer calibrated view can see the wave, including its own
spatial averaging, location, timing and uncertainty. Even a finer
finite view would need a bound between its samples. A physical
smoothing argument would require an independently justified time
and bounds on the inputs. Preserve times, orientation, reference,
raw intervals, both original outlines and whether they still close.
See the [interpretation](../RING_SQUARE_FLUX.md#what-is-hardest-to-do-in-water).
No conclusion about repeatability, actual accuracy, pump settings,
a moving contour or sustained tightening follows.

## Clean replay

Before new science we verified the 52,990 entries from R339 through
R438 and the 29 separate R374 interruption hashes against the Git
objects, checkout and a fresh disk export of the published start.
We ran the [R438 replay](../r438/REPLAY.md#clean-replay), including
all 28 phases, 146 extended parts and 175 reader commands. The
[record](resources.txt) documents the controls, independent checks
and incomplete callers. We then froze the plan and 1,672 inputs.
The driver below verifies prior hashes but does not launch the old
multi-hour replay.

Use a fresh **disk** export of the result. Follow the [session
protocol](../../workflow/SESSION_PROTOCOL.md) and [track rules](../../workflow/TRACK_RULES.md).
Check the owner, branch, files, capacity and actual installations
first. On daisy keep Windows awake on AC through delivery. Set
WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to match
the [verified versions](resources.txt). Use a private disk TMPDIR.
At the exported repository root in Bash prepare each caller.

```bash
export PATH="${WATER_PYTHON%/*}:$PATH"
export PYTHONPATH="$WATER_SCIPY_PATH" LC_ALL=C PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export MPLBACKEND=Agg MPLCONFIGDIR="$TMPDIR/mpl"
ulimit -v 1572864
```

Run this one phase separately, retaining its output and outer timer.

```bash
/usr/bin/time -f '%e %M %x' timeout 420 bash docs/physics-first/r439/replay.sh
```

The [driver](replay.sh) sources the [common definitions](../r387/phases.sh)
and checks all earlier entries, the interruption list, new inputs
and 29 result digests before and after. It repeats 175 earlier tests,
rebuilds and byte-compares 14 CSVs (493 data rows) and the figure,
runs 50 new tests, checks the rebuilt tables with decimal arithmetic
and executes the five reader commands. Plotting uses Agg with
PYTHONPATH unset. No full historical suite is implied.

Use one numerical thread and 1,536 MiB address space. Keep the
420 s limit per command **and** per phase. Preserve local raw logs,
UTC times, wall, monotonic and boot elapsed clocks, exit status,
peak memory and source bindings. Inspect the timeout and workers
after any caller interruption. Keep partial records separate.
Verify prior results, ownership, source, exit and capacity before
considering a fresh ordinary call. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional. These steps confer no permission to repeat a one-use
allocation. Stop for any unresolved prerequisite, support, scientific,
control, ownership, resource or decision issue.
