# Outward flow with two nested sets of velocity averages

**Scientific R440 · Request R463 · 2 January 2027 UTC**

[Report and figure](../RING_FINE_VIEW.md) · [Frozen plan](PLAN.md)
· [Inputs](inputs.sha256) · [Evidence and resources](resources.txt)
· [Reader](#reader) · [Clean replay](#clean-replay)

## Keep the original estimate

Recover [one observation](../r439/REPLAY.md#the-one-observation) from
R375 and R379. Use laboratory x,z in the plane y = 0 at the 9 mm
gap, 30° tilt per ring, 2 mm core scale and 3,600 mm²/s per ring.
Each original section of the left ring encloses half the initial
circulation in its own positive sense. Use the peak and reference
centerline origins. The facing curve runs clockwise in x,z with
σ = +1, the far curve counterclockwise with σ = −1. The outward
normal times arclength is σ(−dz, dx) in each case.

At the Lower placement the pitch, true width and assumed width are
all w = 0.500 mm. Centers are w(i+p,j+q) on two 10 × 11 patches
with (p,q) = (17082,32254)/32768. The [driver](../../../physics_first/ring_fine_view_check.py)
recovers both components of all 220 vectors with the [original
code](../../../physics_first/ring_square_reading.py). It retains the
full-square inverse, the two sets of signed weights, bounds and
8 × 8 observation quadrature. Check all [eight products](../r439/recovery.csv),
the [two outlines](../r439/geometry.csv) under both origins, and
the [full reference intervals](../r439/reference.csv). The fixed
quantities below use the original order of directed operations.

    P = 100 [K(F−B)−E]/E = −0.934478132458031%
    S = 100 K/E = −12.914637263228357 points per (mm²/s)

F and B are the reconstructed outward flows, K the factor from
the 8 mm reference case and E the paired minus isolated rate at
9 mm. For each of 1+P and 1−P use the saved center m and endpoints
l,u. Retain both strict tests after the fourfold charge. The amounts
of room in percentage points are

| Margin | 4l−3m | 5m−4u |
|---|---:|---:|
| Lower, 1+P | 0.0581727066023472 | 0.0581727163814541 |
| Upper, 1−P | 1.92712898129752 | 1.92712897151841 |

These are display values. Use the [original fractions](../r439/decisions.csv).
For two possible fields let e be their planar velocity difference and

    J = ∮facing e·n ds − ∮far e·n ds.

A positive J spends lower room because S < 0. A negative J spends
upper room. Zero J shifts neither. Keep S only as a reference.
The true paired effect and its relation to an outline integral
could differ. The reconstruction, estimate, calibration and all
original charges stay fixed. No velocity estimate is made from the
second view.

## Two constraints on one field difference

Assume an independent Euclidean spatial Lipschitz bound L for e,
in s⁻¹, at least between each outline point and all points of its
covering squares. The examples meet it on the whole plane. Prescribe
mean e = 0 on each original square. Split each into the four aligned
squares of width w/2 centered at c₀ + (±w/4, ±w/4). Require the
vector mean μᵢ on **each** quarter to satisfy ‖μᵢ‖₂ ≤ η, in mm/s.

The four μᵢ sum to zero because the quarters have equal area and
partition the original uniform window. Both bounds in the next
paragraph apply to that same e. The proof never maximizes four
independent mean vectors or assumes simultaneous attainment of
pointwise extrema. The examples satisfy the sum exactly.

For a point p on a curve, use nearest covering centers c₀,c₁
on the coarse and fine lattices. Their widths are w₀ = w and
w₁ = w/2. For Y uniform in one covering square of center c,
width v and mean μ,

    ‖e(p)−μ‖₂ ≤ L E‖p−Y‖₂ ≤ a L d,    d² = ‖p−c‖₂²+v²/6,    a = 44/45.

The last step uses the [square variance inequality](../r439/REPLAY.md#an-improvement-from-the-same-square)
on either width. Hence for L > 0, with t = η/(a L) in mm,

    ‖e(p)‖₂ ≤ min(a L d₀, η+a L d₁),
    |J| ≤ a L H(t),   H(t) = Σcurves ∮ min(d₀,d₁+t) ds.

The sum bounds both signs. Taking the minimum after integrating
would miss changes along the curves. If the coordinates of p−c₀
are x,z in mm, then within the appropriate quarter

    d₀²−d₁² = (w/2)(|x|+|z|) ≥ 0.

The difference g = d₀−d₁ is continuous across ties. By the reverse
triangle inequality on the augmented vectors (p−cᵢ,wᵢ/√6),

    0 ≤ g ≤ √[2(w/4)²+(w/2)²/6] = 1/√24 mm < 0.21 mm.

The limits occur at parent centers and corners on the full lattice.
At zero η the fine bound suffices everywhere. At t ≥ 0.21 the
coarse bound suffices everywhere. With no second view use the
original [improved bound](../r439/decisions.csv), kind `mean`.
The mixed integral has dimensions mm².

## Where the active square changes

Use the [floating calculation](../../../physics_first/ring_fine_geometry.py)
to propose cuts. First intersect the curve with the halfway lines
of the fine lattice. These include all parent boundaries and the
center lines of the parent squares. Scan 128 subintervals per
resulting arc for changes of sign of g−t at **all** probes. Bisect
each candidate 44 times. The [directed calculation](../../../physics_first/ring_fine_interval.py)
verifies the result independently of the scan.

### Support and roots

Use the [R439 finite Fourier curves](../r439/REPLAY.md#certifying-the-integrated-coefficients)
and the [same interval primitives](../../../physics_first/ring_square_interval.py).
Each binary64 coefficient is an exact input. Evaluate the radius
and its derivative through mode 16 with directed trigonometry and
integer endpoints in units of 2⁻¹²⁸. Enclose all higher modes by
the sums of absolute coefficient parts and their index-weighted
counterparts. The bounds include all 65 modes. With bⱼ the sum
of absolute real and imaginary parts of coefficient j, set

    Pᵢ = Σ (j+1)ⁱ bⱼ,    m = b₀ − Σⱼ>₀ bⱼ.

Then ‖p⁽ⁱ⁾‖ ≤ Pᵢ for i ≥ 1 and speed ≥ m. The positive radial
graph is simple and strictly convex since m > 1.5 mm and
m > Σ j² bⱼ. Scale the curve, derivative bounds and fine grid
by exactly two to reuse the verified 0.500 mm [crossing proof](../r439/REPLAY.md#nearest-centers-and-crossings).
Divide the recorded coordinates and ranges back by two.

Use 64 chords and the P₂ interpolation bound for [support](support.csv).
Every grid line in range must have two separate certified
sign-changing brackets. Strict convexity rules out more.
Check the walk and both coordinates at the angular seam, adjacent
squares across each edge, and that each child has the correct
parent. Each pass has 26 x and 26 z crossings. An edge or switch
bracket extends 2⁻³⁸ rad on either side of a proposed angle.

Inside each trimmed cell dᵢ is a smooth norm with

    dᵢ′ = (p−cᵢ)·p′/dᵢ,   |dᵢ″| ≤ P₂ + P₁²/dᵢ.

For the latter, the Hessian of a norm is the perpendicular
projection divided by the norm. Use d₀ > 1/5 and d₁ > 1/10 mm,
so |g″| ≤ M = 2P₂ + 15P₁². On any angular interval of radius r,
evaluate g and g′ at its midpoint with intervals.

1. Widen g by max |g′(mid)| r + M r²/2. If the result misses
   all levels, the interval contains no switch.
2. If g′(mid) stays strictly beyond ±M r in one direction,
   g is strictly monotone. Count the levels strictly between
   its endpoint values using the difference of their ranks.
3. Otherwise bisect and repeat. Reject an undecided endpoint,
   unresolved tangency or depth 40. Across omitted quarter-edge
   strips the minimum distance functions remain Lipschitz.
   Widen the endpoint g by 2P₁ times the whole strip width.
   Require this interval to miss all levels as well.

Require the independently counted number of disjoint brackets
inside each cell. Each must change rank across exactly its assigned
level and connect to its neighbors. This proves completeness and
uniqueness without depending on the scan step. Check active ranks
across cell edges and the seam. A tie itself has no cost as both
bounds agree there.

Across the four passes there are **208 edges, 1,072 switches and
1,284 pieces**, including the four seams. These counts include all
13 levels together. In [arcs.csv](arcs.csv) `active` is the number
of levels, in increasing order, that use the quarter. An exit of
`switch` gives a zero-based level index, `x` or `z` gives the
edge coordinate in mm and `seam` ends the period. Start and stop
are trimmed angular limits. The final stop rounds 2π upward.

### Integration and independent checks

For each piece integrate five functions once. They are speed,
d₀ and d₁ times speed and the two signed normal flux densities
defined [below](#two-prescribed-waves). For angular width h use
n = ceil(8192 h/(2π)) Simpson panels rounded safely upward.
The per-piece absolute truncation allowance for fourth derivative
bound M₄ is M₄ h⁵/(2880 n⁴), rounded up in units of 10⁻²¹.
Use the [norm and product recurrences](../r439/REPLAY.md#integration-errors)
for speed, d₀ and d₁ with upper distances 0.41 and 0.21 mm.
For the two wave numbers k < 13 and k < 26 in mm⁻¹, start the
exponential derivative recursion with upper vector norms 1/8 and
1/16 mm. For the second wave evaluate sin(2u) = 2 sin(u) cos(u)
and divide by twice the first wave number. See [derivatives.csv](derivatives.csv).

Combine values on the chosen branch, adding t times the length
and its error when appropriate. Sum the errors, including outward
arithmetic rounding. Add the total omitted angular width times
a uniform bound. Use P₁ for length, 0.41 P₁ for the mixed density
since the minimum cannot exceed d₀, and the respective [maxima](derivatives.csv)
for the rest. The active length is exactly zero at saturation.
Round saved piece intervals outward in steps of 10⁻¹⁸ and full
intervals in steps of 10⁻¹². With **33,647 panels**, the largest
half width of any integrated coefficient interval is below
2.46 × 10⁻⁹ mm², within the 10⁻⁶ gate. Lengths are in mm.
[Enclosures](enclosures.csv) use `hN` and `activeN` for the mixed
integral and length using the fine view at level N.

1. Split Gauss quadrature again at all cuts and curve knots.
   On the periodic Cartesian spline, solve the edge polynomials
   independently. Scan 257 subdivisions per cell. Use a bracketed
   solve of (|x|+|z|)/4 = t(d₀+d₁) with mm as the length unit.
   Find the closest parent and child by direct search over all 220
   and 880 centers. Compare ordered visits and branch labels. The
   maximum discrepancy in edge angle is below 1.53 × 10⁻¹⁰ rad and
   in switch angle below 3.06 × 10⁻¹⁰ rad. Require every fine
   Fourier Gauss value in its integer enclosure.
2. Integrate the divergence of each wave over a fan from the spline
   origin, with 12 angular nodes per spline interval and 48 radial
   nodes. Use the [positive Jacobian](../r439/REPLAY.md#independent-checks).
   The largest discrepancy from the central line calculation is
   below 1.33 × 10⁻¹⁰ mm². On the fine, relabeled and spline passes
   both tangential integrals have magnitude below 2.73 × 10⁻¹⁶ mm².
   Require both original areas to within 10⁻⁸ mm².
3. The [independent decimal calculation](../../../tests/check_ring_fine_view.py)
   imports no generator code. At 50 digits, use all 65 coefficients
   with Horner evaluation and the [R439 independent rules](../../../tests/check_ring_square_flux.py).
   Solve each switch by Newton iteration on d₀²−d₁²−t²−2t d₁ = 0.
   Verify the brackets and all trimmed piece intervals. Integrate
   to the roots with 20 and 32 Legendre nodes, checking all centers
   at each piece midpoint and both covering squares and active
   choices at every higher-order node. The largest piece change
   is below 1.46 × 10⁻²⁰. All **124** complete integrals agree
   with the saved centers to within 10⁻¹² in their respective
   units. Check both circulation and area independently. For
   each child and both frequencies integrate each sine by its
   endpoint cosines and verify the four-vector sum. These decimal
   checks support the directed proof. Their convergence alone
   would supply no rigorous error bound.
4. [Synthetic tests](../../../tests/test_ring_fine_view.py) include
   disks with known normal flux, area and perimeter in both
   directions, cancellation, near-coincident roots, missing and
   displaced roots, tangencies, support loss, ties and exact contact.
   The [archive tests](../../../tests/test_ring_fine_view_archive.py)
   recover all charges, brackets and decisions, sum the pieces,
   integrate the waves without splits at 2,048 angles, test 602
   intervening or limiting uncertainties and check the reader.
   On copies, change six mean and ten arc fields one at a time.
   Require the independent check to reject the specified defect
   and pass the original before and after. Also reject changes
   to any of the five tables used by the reader.

## Strict tests at and between the probes

Keep the [R439 sensitivity convention](../r439/REPLAY.md#strict-comparisons-and-the-remaining-gap).
For each side and origin the [13 calculations](refinements.csv)
use source counts 128/256/512, radial orders 8/12/16, angular
counts 32/64/128, level digits 5/9/14, Gauss orders 4/8/12,
the independent spline and the (3,−2) integer relabeling.
Charge each last change, spline and relabeling differences,
the maximum deviation to the enclosure and, for the waves, the
bulk check. Round each charge up in units of 10⁻¹² and require
each below the 0.00002 floor. Add the floor itself to get
[subtotals](costs.csv). Add the origin shift to the larger subtotal.
For quantities repeated from R439 retain at least its sensitivity
plus any shift in central value. See [sides.csv](sides.csv).

For H the largest combined charge on either side is
**0.000020003953 mm²** over the 13 probes. Use the prespecified
B = 0.0000201 mm² **per side** for the mixed bound. Numerical
enclosures certify the represented Fourier curves. Resolution
changes are empirical sensitivity checks. The fixed allowance
covers them at the probes. Its use between probes is the same
declared convention, with no assertion about an untested physical
model or every intermediate resolution difference.

Let s = |S| and let sₗ,sᵤ be the outer limits of the magnitude,
Δs = max(s−sₗ,sᵤ−s). Compare each of the four amounts of room r
with the exact rational expression

    Q(H) = a L [(s+4Δs) H + 4 sᵤ (2B)].

This applies the fourfold margin to both sources of sensitivity
and includes the product term. Require Q(H) **strictly below** r.
For the reference central comparison omit the two fourfold terms.
[Comparison rows](comparison.csv) keep both original tests for
both signs. For η = `none` use the old guarded rate times L.
Otherwise retain the smaller of that rate times L and the mixed
upper bound. Apply the same choice to the separate bound on |J|.
At saturation the two certified intervals for the same coarse
integral overlap. The new upper endpoint before a L is smaller by
1.248 × 10⁻⁹ mm². The original guarded answer wins there.

### Interpolation

The function H is continuous, nondecreasing and concave, being
an integral of minima of two affine functions. At a probe tᵢ,
its derivative is the length Dᵢ where g > tᵢ. All switch sets
there are finite or empty. Equivalently this length supplies a
supporting line by integrating the active affine branches. Use
the smaller lower and larger upper endpoints across origins on
each side, then sum sides. With [saved nodes](nodes.csv), for
any x between consecutive probes

* the chord through the two lower H endpoints gives a lower bound,
* each Hᵤᵢ + (x−tᵢ) Dᵢ bounds H(x) above. Use Dᵤᵢ to the right
  and Dₗᵢ to the left. Take the least over **all** i.

This remains valid through intermediate ties or changes of topology.
A nearby tangent can tighten even a reported node slightly.
The upper bound is `tangent_high` there. Use the saturated value
beyond t = 0.21. The [reader arithmetic](../../../physics_first/ring_fine_rules.py)
checks the bounds as fractions.

| t (mm) | H at the peak origins (mm²) | Length using quarters (mm) | Switches, facing and far per origin |
|---:|---:|---:|---:|
| 0 | 2.95254237 | 20.94804 | 0 and 0 |
| 0.04 | 3.77623650 | 20.01895 | 10 and 12 |
| 0.08 | 4.54592877 | 18.20369 | 24 and 22 |
| 0.12 | 5.20601408 | 14.56157 | 38 and 38 |
| 0.16 | 5.67883597 | 9.28801 | 30 and 30 |
| 0.20 | 5.92661254 | 1.48191 | 16 and 16 |
| 0.21 | 5.92950462 | 0 | 0 and 0 |

### Bracketing contact

Only the lower tests at L = 0.001 s⁻¹ change outcome. For each
target H* found by solving Q(H*) = r, first propose a location
with 2¹⁸ angular midpoints per peak curve. Sort the gains g and
sum H(0) + ∫ min(g,t) ds numerically. Round the candidate η to
10⁻¹² mm/s and take probes 10 ticks to either side. Include the
limiting central test in this procedure. These six additional
levels each have 26 facing and 24 far switches per origin.

Prove Hᵤ(left) < H* < Hₗ(right) with the independent enclosures.
The positive active length at the right proves strict increase
through this bracket. Outside it use monotonicity. Tighten the
left end by intersecting the left upper tangent with H*, the
right end by intersecting the lower chord with H*. Round outward
at 10⁻¹⁵ mm/s, add another outward tick and check both sides again.
The following [brackets](cutoffs.csv) are in **µm/s**.

| Lower test | Last displayed value below contact | First displayed value above contact |
|---|---:|---:|
| 4l−3m, guarded | 0.081489606311 | 0.081489606823 |
| 5m−4u, guarded | 0.081489648464 | 0.081489648977 |
| 4l−3m, central | 0.081511638861 | 0.081511639374 |

These widths are below 6 × 10⁻¹³ **mm/s**. Protection requires
both tests. A failure of this bound leaves the existence of a
large enough example undecided. At L = 0.009 s⁻¹ even the
central bound at zero η exceeds both lower amounts. At either
slope, the original coarse bound protects both upper amounts.

## Two prescribed waves

For each patch let X,Z be coordinates relative to its **peak**,
including on a centerline pass. Take k = 4π or 8π mm⁻¹ and use

    φ₀ = −[cos(kX)+cos(kZ)]/k²,
    ∇φ₀ = (sin(kX), sin(kZ))/k.

Use the same [radial taper](../r439/REPLAY.md#a-wave-across-both-patches)
ψ centered on each peak. The C¹ quadratic fall from 5.25 to
11.75 mm is convolved in radius with an even smooth nonnegative
unit mass of radius 0.25 mm. Thus every original square is inside
the flat disk of radius 5 mm, and the two disks of support of
radius 12 mm are disjoint. Recheck every extreme corner and the
peak separation. The derivative and Hessian bounds are M₁ = 4/13
and M₂ = max(16/169, M₁/5), respectively, in the corresponding
inverse mm units. Include the radial curvature term ψ′/r.

Take φ = A times the tapered facing potential **minus** A times
the tapered far potential. Here A is a signed amplitude in s⁻¹,
distinct from the square factor a. The disjoint supports and
product rule give

    Lip(∇φ) ≤ |A| Bₖ,    Bₖ ≥ 1 + 2 M₁ √2/k + M₂ 2/k².

The Hessian of φ₀ has operator norm at most one. Round √2/k and
2/k² up first and then round the total up again, all at 10⁻¹².
The [two bounds](waves.csv) are **1.070454168506** and
**1.034927317438**. Each example uses |A| ≤ L/Bₖ.
This is a sufficient global slope bound for the in-plane difference.

### Means and exact cancellations

For the 0.500 mm period every original square spans one cycle
per axis. In the child at offsets (i,j)w/4, i,j = ±1, the mean
per unit amplitude, including patch sign δ = +1 facing and −1 far,
is

    δ 2/(π k) (i cos(k(c₀x−peak_x)), j cos(k(c₀z−peak_z))).

For instance the positive x half runs from c₀x to c₀x+w/2.
Integration of the sine across that half gives the first cosine
factor. The two negative signs on the opposite half cancel the
corresponding positive signs in the four-child sum. The norm
is independent of quadrant and constant on each patch by the pitch.
Calculate it at **every** address with directed trigonometry.
The two factors are approximately 0.05512792533 and 0.05897481481 mm.
The far patch sets the maximum M. For the 0.250 mm period each
child spans a full cycle and its vector mean is exactly zero,
as is the two-cycle parent mean. Here M = 0.

[Means](means.csv) gives the 0.500 mm component and norm enclosures
per unit amplitude, with both patch signs. The `wide_x`, `wide_z`,
`narrow_x` and `narrow_z` columns are independent 24-point numerical
averages. Residuals near machine precision do not enter the exact
zero argument. Check both components, every four-child sum and the
separate 50-digit endpoint integration. The example constraint is

    |A| M ≤ η.

Equality is **allowed**. At full amplitude the wide wave needs
η = M L/Bₖ. At L = 0.009 s⁻¹ this is about **0.495839381910 µm/s**.
For an exact interval see `eta_low` and `eta_high` in the corresponding
[example](examples.csv). Below the lower endpoint the full amplitude
is excluded. At or above the upper endpoint it is admitted. The
intervening tiny interval is a numerical uncertainty.

### Signed flow and attainable changes

The per-unit normal flux before the patch sign is

    W = σ ∮ [sin(kZ) dx − sin(kX) dz]/k.

Check against the area integral of cos(kX)+cos(kZ) and against
zero tangential integral. With the far patch sign, J = A(W₊+W₋).
Combine the **signed** enclosures before orienting the amplitude.

| Period | Facing W (mm²) | Far W (mm²) | A for positive J | Central magnitude of J/L at full amplitude (mm²) |
|---|---:|---:|---|---:|
| 0.500 mm | 0.28238722437 | 0.28238699590 | positive | 0.52760242978 |
| 0.250 mm | −0.02827699518 | −0.02827736524 | negative | 0.05464573161 |

Use [both origins](sides.csv) for each quantity. With C = |W₊+W₋|/Bₖ
and R the sum of the two sensitivities divided by Bₖ, use

    G = s C,    D = sᵤ R + Δs C,    T = r/(G−4D).

As in R439, the guarded response G−4D is positive and no greater
than the least response from the scale and integral enclosures.
With slope allocation λ = |A| Bₖ the example can use the room
when λ ≥ T. Reaching either strict boundary suffices. For each
side [contacts.csv](contacts.csv) also gives the central contact
and the one with scale and integral endpoints. A printed slope
(floor(10⁹ T)+1)/10⁹ lies strictly above guarded contact.

For the smaller room the wide wave needs about 0.008540363201 s⁻¹.
At L = 0.009 s⁻¹ one may reduce the amplitude to T/Bₖ and still
reach contact, needing η ≈ **0.470516490117 µm/s**. The reader
uses the upper enclosure Mᵤ, so that λ = min(L, η Bₖ/Mᵤ) is
certainly allowed when Mᵤ > 0. Use L when M = 0 or there is
no second view. At 0.48 µm/s a reduced wave gives at least
0.059345208 points. The narrow wave needs about 0.082667421 s⁻¹
by this construction. Its central magnitude at L = 0.009 s⁻¹
is only 0.006351568 points, with a guarded contribution of at
least 0.006333261. The calculated contacts are properties of the
two examples. They imply no optimality and require no new slope run.

[Examples](examples.csv) records each sign and zero at both assigned
slopes, with facing and signed far contributions separately. Positive
J spends the lower margin and negative J the upper. The four
remainder columns subtract the guarded magnitude on the exposed
side only, leaving the other side's original room as a lower bound.
The zero example has no additional sensitivity. Only the full
positive-amplitude wide wave at the larger assigned slope reaches
a limit among these twelve rows.

### Incompressible snapshots

Take e = ∇φ in the plane. With χ smooth, compactly supported, even
and one near zero, set Φ(x,y,z) = y χ(y) φ(x,z) and add the field

    (∂x∂y Φ, −∂x² Φ−∂z² Φ, ∂z∂y Φ).

Its divergence vanishes by commuting mixed derivatives. Its
restriction to the plane is (∂x φ, 0, ∂z φ). The normal vorticity
∂z eₓ−∂x e_z is unchanged and the circulation change around every
closed planar curve is zero. Thus the original signed vorticity
and circulation targets are preserved. A nonzero planar divergence
is balanced by the transverse derivative. As [before](../r439/REPLAY.md#why-the-snapshots-preserve-the-readings),
the construction needs free space or room for both supports and
the transverse cutoff. It can be added to any compatible base
snapshot. It establishes neither a production method nor a duration.

## Reader

From repository root use [the standard-library reader](../../../physics_first/ring_fine_view_query.py).
The two arguments are L in s⁻¹ and **η in mm/s** or `none`.
Divide µm/s by 1,000 before entering a value. The reader checks
the hashes of both R439 source tables and three new tables.

```bash
python -BS -m physics_first.ring_fine_view_query 0.001 0.00008
python -BS -m physics_first.ring_fine_view_query 0.009 0.00048
python -BS -m physics_first.ring_fine_view_query 0.009 0
```

The first case protects both margins. The second excludes the
full wide wave and admits a reduced one that reaches the lower
limit. The third leaves the lower margin unresolved. The upper
margin stays protected. The signed decisions use fractions before
outward display rounding. A reader answer of `unresolved` covers
both an insufficient bound with no demonstrated example and an
η too close to determine the strict side. The latter is flagged
separately. `insufficient` in [comparison.csv](comparison.csv)
describes only the upper-bound test. Check attainable changes
separately. No empirical or probability statement is made.

## What is hardest to do in water?

For **production**, could paired and isolated launches reproduce
gap where applicable, tilt, circulation, core profiles and wake
at a common age after detachment? Keep the paired and single
release records. Here the partner slows initial spreading while
the modeled facing area still grows.

For **measurement**, could independent observations or physical
evidence bound spatial variation and the quarter means of both
components through the filled tank? Check the actual averaging
kernel, position references and registration, depth, orientation,
time alignment, shared errors and uncertainty. The four means
must refer to the same parent. Retain the original outlines and
whether they still close. The [example and limits](../RING_FINE_VIEW.md#what-is-hardest-to-do-in-water)
give no actual resolution, moving-contour rate, pump setting or
sustained contraction.

## Clean replay

Before new science verify the [R438 baseline](../r438/REPLAY.md#clean-replay)
and [R439 replay](../r439/REPLAY.md#clean-replay) in full on a
fresh disk export. We compared all 54,691 entries and the separate
29 R374 interruption hashes against disk, Git and the export.
We repeated 28 phases, 146 extended parts, eight tallies and 175
reader commands for R438. We reproduced 175 earlier and 50 new
tests, 14 tables with 493 rows, the figure, 104 crossings, 108 arcs,
12 full integrals and five reader cases for R439. The [resource
record](resources.txt) keeps incomplete callers separate. Bind
the plan and 1,702 inputs, then bind code before use.

Use a fresh disk export for this stage. Follow the [session protocol](../../workflow/SESSION_PROTOCOL.md)
and [track rules](../../workflow/TRACK_RULES.md). Check the owner,
branch, disk, memory and installations first. On daisy keep Windows
awake on AC through delivery. Use a private disk TMPDIR and set
WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to the verified
installations. From the exported repository root in Bash use

```bash
export PATH="${WATER_PYTHON%/*}:$PATH"
export PYTHONPATH="$WATER_SCIPY_PATH" LC_ALL=C PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export MPLBACKEND=Agg MPLCONFIGDIR="$TMPDIR/mpl"
ulimit -v 1572864
/usr/bin/time -f '%e %M %x' timeout 420 bash docs/physics-first/r440/replay.sh
```

The [new phase](replay.sh) uses the [shared definitions](../r387/phases.sh).
It verifies all prior entries, separate interruption hashes, new
inputs and 30 result hashes before and after. It runs 50 earlier
tests, rebuilds and byte-compares 14 CSVs with 2,616 rows and the
figure, runs 54 new tests, checks the rebuilt integrals and means
independently and runs twelve reader cases. It verifies the prior
hashes without launching the earlier multi-hour runs. Use Agg with
PYTHONPATH unset for the plot. No historical full suite is implied.

Keep one numerical thread, 1,536 MiB address space and 420 s per
command and phase. Use separate sequential callers and retain UTC,
wall, monotonic and boot elapsed clocks, memory records, hashes and
exit status. After any interruption inspect the timeout and worker,
preserve the original evidence and confirm exit, resources, ownership,
source and prior results before considering another ordinary call.
See the [signal and power notes](../../workflow/REPLAY_SIGNALS.md).
No one-use retry is authorized. Stop on an unresolved prerequisite,
support, control, scientific, resource, ownership or decision issue.
