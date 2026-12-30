# Opposite steps with a bounded difference in magnitude

[Report](../RING_LAG_MISMATCH.md) · [Figure](lag_mismatch.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

## Fixed comparison

Scientific R433 asks how far the magnitudes in **each** pair
of opposite steps may differ before the answer changes for
**one observed target**. The reading errors and step brackets
are supplied separately. Each pair has its own true magnitudes.
The bound κ on their difference, the checked zero and the two
edges of the direction band are common to the whole history.

The [input check](../../../physics_first/ring_lag_mismatch_inputs.py)
verifies the 1,416 bound inputs and reconstructs the [preceding
study](../r432/REPLAY.md), matching all 16 tables and 17,374 rows
field by field. Keep the ten [modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions per
outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. There are [two
same-map comparisons](../r395/REPLAY.md#two-disjoint-groups-at-a-time).

* For pairs, compare 146 incompatible pairs against 1,023
  accurate pairs, excluding 1,831 others. Both estimates in
  an accurate pair are within 1% of the modeled slowing of
  initial spreading. An incompatible pair has no common
  slowing within 1% of both even with numerical allowances.
  Retain both relative orders of 14,925 comparisons. Reverse
  both sides together, exchanging starts and ends, negating
  all four movements and both signed changes in circulation,
  keeping the reference counts.
* For identified originals, keep drawing 0 first. Compare
  100 misses against 138 moved passes, keeping 1,380
  comparisons. Exclude two open readings and ten unchanged
  originals.

This preserves all 31,230 [order identities](../r405/orders.csv).
For positions plus both signed changes there are 377 eligible
orders for pairs and 49 for originals. Retain the [common
numerical assignments](../r397/REPLAY.md), [joint products,
residuals and exclusions](../r398/REPLAY.md). The movements
leave 66 positional orders in seven geometries for pairs,
three orders in geometry 1425 with the signed changes and no
surviving order for identified originals. The [per-map
certificates](#matching-and-cover-certificates) distinguish
absence of a link from absence of matches among eligible orders.

## What the record contains

Use µm except where otherwise indicated. Keep the [R432
record](../r432/REPLAY.md#what-the-record-contains) with g = 0.
Each explanation has one stationary grid. Reuse the mark on
repeated visits. Ties go up. With u and v the facing and far
vertical phases, respectively, use

    δ = 0.8,       h = δ/2 = 0.4
    mark(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u),           distance(t,r) = |wrap(t−r)|
    −h ≤ a ≤ s ≤ b ≤ h,     −h ≤ ℓ < h
    m = τ₋,   p = τ₊,       0 ≤ m, p, ν, η, κ ≤ h.

The shift s can differ between explanations within the same
closed [a,b]. Keep s = −h and s = h distinct. Both reference
centers are at −s. Use one horizontal phase across the two
sides of an explanation. Known horizontal alignment also
shares that phase between explanations. Hidden alignment
allows it to differ.

Save both starting heights relative to the reference marks,
using mark(y,u)−mark(−s,u) and its far counterpart with v.
Keep four signed movements in the order facing horizontal
and vertical, then far horizontal and vertical. Marks on
−1−s, −s and 1−s give two gap counts per side.

| Choice | Cost | Additional fields saved |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower and upper facing, then lower and upper far |

Each explanation must have a true λ satisfying **all** of

    |λ| ≤ ν,       distance(λ,ℓ) ≤ η,
    d = N   negative       λ < −m
    d = U   unresolved     −m ≤ λ ≤ p
    d = P   positive       λ > p.

Apply the one reported direction d to both true offsets, which
can differ. Use the same m,p for the target and every step. Use
a separately checked zero. Fit no bias, approach effect or drift.

For a calibration pair write x = x₊ and y = x₋ for the two
nonnegative magnitudes. They obey

    0 ≤ l ≤ x,y ≤ uₛ ≤ h,       |x−y| ≤ κ
    distance(+x,ℓ₊) ≤ η₊,       distance(−y,ℓ₋) ≤ η₋.

Here uₛ is the upper endpoint of the step bracket, separate
from the phase u. Test the corresponding directions at
wrap(+x) and wrap(−y). Both half steps give −h. The mismatch
is a **linear** distance between magnitudes. The reading
errors are **circular** distances between offsets.

## Exact edge conditions

### A pair away from the forward half step

The [calibration code](../../../physics_first/ring_lag_mismatch.py)
first finds all magnitudes consistent with each reading and
the common bracket. Intersect [l,uₛ] with closed intervals of
radius η₊ about ℓ₊ + jδ for x and radius η₋ about −ℓ₋ + jδ for
y, for j = −1, 0, 1. Merge overlapping components on each side.
Keep isolated contacts. Save the two lists and their intersection
in [windows.csv](windows.csv) before applying directions.

Separate x = h from the forward list. For each remaining pair
of components I ⊆ [0,h) and J ⊆ [0,h] form

    I* = I ∩ (J + [−κ,κ])
    J* = J ∩ (I + [−κ,κ]).

These are the exact projections of the magnitude pairs meeting
the mismatch bound. Discard an empty product. The lower ends
are included. An open upper end stays open when widened. Use
i and j for the two minima and Iᵘ and Jᵘ for the suprema of
I* and J*. Intersect the following conditions with [0,h]².

| Forward, backward | On m | On p | Additional condition |
|---|---|---|---|
| U, U | m ≥ j | p ≥ i | None |
| P, N | m < Jᵘ | p < Iᵘ | None |
| U, N | m < Jᵘ | p ≥ i | m−p < κ |
| P, U | m ≥ j | p < Iᵘ | p−m < κ |

All other direction pairs are impossible for this branch.
Zero can only be unresolved. In particular a resolved side
whose supremum is zero rules out that component.

For necessity, each projection bound follows from the direction
test. In U,N we have m < y ≤ x+κ ≤ p+κ. In P,U exchange the
sides. Both inequalities are strict even though the allowed
mismatch includes equality.

For sufficiency, constrain I by x ≤ p or x > p, and J by y ≤ m
or y > m. Two nonempty intervals permit |x−y| ≤ κ precisely
when neither lower end lies more than κ above the other upper
end, with both contact points included in case of equality.
The projection tests ensure each constrained interval is
nonempty and within reach of the other **unconstrained**
interval. The only new comparison is between a raised lower
end and a lowered upper end. That occurs exactly in the mixed
rows and gives the stated strict condition. This reasoning
also covers a singleton and an unattained supremum.

### When either step reaches the wrap

If x = h is available, also test that branch separately.
Intersect each J with [h−κ,h]. Skip an empty result. The
forward answer now tests **m**, with no restriction on p.

* N requires m < h. U requires m = h. P is impossible.
* On the clipped J the backward answer N requires m < sup J,
  U requires m ≥ min J and P is impossible.

A backward half step already has true offset −y = −h. It
needs no extra branch. A forward U at h and a backward N
cannot coexist. Thus the extra diagonal applied to U,N in
the implementation never removes a feasible half step.
At κ = 0 a forward half step requires y = h. For κ > 0 the
two steps can reach the wrap independently.

### The whole history at a given bound

Take a union over reading components and half-step branches
within each pair. Intersect these unions over pairs. The
empty history starts with [0,h]² or the specified point for
known edges. Test known edges against every observation.

The code divides overlapping rectangles for one pair into
disjoint vertical strips, retaining cut lines and singleton
sections. All nonempty components of that pair have the same
possible diagonal test. Intersecting two pieces intersects
their axes and keeps both required diagonals. For m−p < κ
tighten the axes using

    m < sup P + κ,       p > inf M − κ

where M,P are the current m,p intervals. For p−m < κ
exchange the axes. Both strict cuts can hold if κ > 0.
Together they are impossible at κ = 0. Otherwise a vertical
section has to meet the retained p interval and the applicable
open bounds p > m−κ and p < m+κ. The projections above are
exact by this section test, including cases where only one
corner is cut off. Drop a redundant diagonal only when even
the extremal difference cannot violate it, checking inclusion
of both endpoints at equality.

Pick m in its actual projection and p in the resulting section.
To recover displacements, clip the two raw reading lists by
the directions at this point. Use a common value if possible.
Otherwise choose x in the first list within κ of the second
and then y in the second within κ of x. Take midpoints of
nonempty intervals, including a point itself for a singleton.
Check both original directions, both errors and the difference.

At κ = 0 the diagonal tests become the [strict orders](../r432/REPLAY.md#impose-the-two-directions)
and both magnitudes must coincide. At κ = h all individually
permitted magnitudes can be combined. The two limits reproduce
the shared and separate cases for all 51 earlier histories.

## Where the answer first changes

### Reachable tiles for one target

For fixed target settings the [inverse tests](../r431/REPLAY.md#exact-conditions)
partition the entire m,p square into disjoint rectangular
**tiles**. On each tile the target is impossible, or the four
nested lists of matching geometries are constant. Keep tiles
with possible offsets and empty lists. They differ from tiles
with no possible offset.

For a match the two explanations need true offsets satisfying
the target and realizing the same saved marks. For each joint
assignment require a hit in each of its two offset intervals
before taking the union across assignments. Reversals, signed
products and placement restrictions remain attached to that
assignment. A pair of independent hits from different
assignments need not give a match.

At a supplied κ, intersect the calibrated pieces with the
tiles. Every calibrated point belongs to one resulting piece.
The [audit](../../../physics_first/ring_lag_mismatch_audit.py)
preserves the following distinctions.

1. With no calibrated point the history is impossible.
2. With calibrated points but no admitted true target offset
   the target is impossible.
3. In a selection requiring a signed link, no eligible order
   means missing evidence. The onset table marks this even
   when the history or target has its own feasibility limit.
4. Otherwise look up the actual saved choice among the four
   lists for the selection. An empty list means separation.
   A nonempty one gives at least one matching order.

Apply the last test to each feasible piece and to the union of
the lists. The least sufficient choice is the first empty list
in cost order, or `fail` if even all four counts can match.
At fixed κ and for each choice, a match can occur at every
feasible band, at only some or at none. An audit of all four
lists cannot supply fields that were never saved.

### A finite test for all κ

Consider a single tile, one component of each step reading
and one choice of branch at each forward half step. The
following argument uses these choices for the proof. The
implementation need not enumerate their Cartesian product.

Every remaining condition is a difference inequality on
**three vertices** with values 0, m and p. An edge i → j
means

    tⱼ − tᵢ ≤ c + qκ       or       tⱼ − tᵢ < c + qκ

with q = 0 or 1. Bounds on one coordinate are written using
the zero vertex. To see the dependence on κ, take ordinary
components with endpoints [a₁,b₁] and [a₂,b₂], allowing the
forward right end to be open. First require

    a₁ ≤ b₂+κ,                a₂ ≤ b₁+κ

with a strict second inequality if b₁ is excluded. These
are loops at zero. The lower limits of the two projections
are max(a₁,a₂−κ) and max(a₂,a₁−κ). Their upper limits are
min(b₁,b₂+κ) and min(b₂,b₁+κ). Split each max or min into
two requirements using the direction table. For instance
U,N requires

    p ≥ a₁,    p ≥ a₂−κ,    m < b₂,    m < b₁+κ,    m−p < κ.

Use x = h and y ≥ h−κ for the other branch, again giving
only endpoint comparisons and single-coordinate tests. Add
the tile and any known edges. All constants are zero on the
edges joining m directly to p. At vertex zero they come
from lower or upper endpoints, or their difference on a loop.

Feasibility requires every directed cycle to have nonnegative
total weight and **positive** weight if any inequality in it
is strict. Summing around each cycle proves necessity. For
sufficiency it is enough to test simple cycles. At a fixed
feasible bound, tighten every strict edge by a common small
positive amount, chosen below the least positive slack per
strict edge over the finitely many simple cycles containing
one. If there are none, any positive tightening works.
The resulting graph has no negative cycle. Give each vertex
its shortest distance from an extra source with zero-weight
arcs to all vertices. Subtract the distance at the zero
vertex from all three distances. The resulting values
satisfy all original tests including the strict ones.

A simple cycle has at most three edges, hence a coefficient
of κ from 0 through 3. Its constant is either zero or the
difference of two endpoints. There is at most one incoming
and one outgoing edge at zero on such a cycle. A loop at
zero works the same way. A zero coefficient settles a
constraint independently of κ. All possible changes within
[0,h] are therefore among

    0, h and (b−a)/n for a < b and n in {1,2,3},

using the step windows, square, tile and any known edge
endpoints. A cycle of zero constant with a strict edge can
require κ > 0. Directly testing the cut and each intervening
open interval handles all equality cases. A finite union over
component and branch choices introduces no further cuts.
[Three pairs](#why-the-divisor-three-is-needed) can require
the divisor three.

Increasing κ never invalidates existing steps, edges or
target assignments. A tile, once reachable, stays reachable.
The implementation compares the sets at two ends and skips
the cells between them if the sets are equal. Otherwise it
splits the ordered list of singleton and open cells and
retains each change. No floating tolerance, rounding or
finite resolution enters this search. A change in edge
coordinates within a tile can still matter for reconstructing
a specific band. Use the fixed-κ conditions for those coordinates.

The first reachable tile gives history feasibility. The first
reachable tile admitting the target gives target feasibility.
For each saved choice and selection keep the first tile with
a surviving order. Record ≥ for an attained lower end, > for
an excluded one and `never` for an empty set. The least choice
sufficient throughout can only stay the same or become more
expensive once a target is possible. Pointwise costs can
include several values at once.

## One band attains the union

Let C be the entire set of edge pairs consistent with the
history at the supplied κ. It is closed under taking the
**larger of the two m values and the larger of the two p
values independently**. For two members, verify each step
pair at this new edge pair.

* U,U keeps either assignment as both distances grow. This
  also works if the forward step is a half step.
* P,N starts with two valid assignments (x₁,y₁), (x₂,y₂).
  Take x = max(x₁,x₂) and y = max(y₁,y₂). Each belongs to its
  own reading set even if that set is disconnected. The
  forward value stays below h. Both strict resolutions hold
  at the new edges. Taking maxima in xᵢ ≤ yᵢ+κ and yᵢ ≤ xᵢ+κ
  proves that the new pair still meets the mismatch bound.
* P,U keeps the assignment for the larger p. Its m can only
  increase. U,N keeps the assignment for the larger m
  because its p can only increase.
* A forward N requires x = h and m < h. Keep the assignment
  for the larger m, including its backward answer. Neither
  answer depends on p.

These exhaust the feasible cases. Different observations
can use different witnesses. Intersections, including an
optional fixed edge pair, preserve the property.

Now pick one **actual** point from every feasible piece of
the calibrated target partition. For an unresolved target
take the coordinatewise maximum of the finite set. Every
previously possible true offset and mark assignment remains
possible, and the result belongs to C. For a negative target
choose the representative with smallest m, keeping its p.
For a positive target choose the one with smallest p and
keep its m. Only that one coordinate affects the report.
Only extrema of a finite list of actual points are needed.

At this one band, with one assignment of the calibration
steps, all four lists equal their unions over possible bands,
simultaneously for the maps, order selections and signed
tests. Consequently the maximum disjoint families and their
covers are also attainable there. Count an order once.
Each match has its own two explanations with their own
shifts, offsets and numerical assignments. No assertion of
one assignment for every alternative, or of a common band
for the unions of **different targets**, follows. The
[conflict across reports](../r431/REPLAY.md#one-report-and-the-disjoint-maximum)
still applies.

## What tight ranges preserve

After the joint fit, form the smallest interval containing
each projection of C. Include an extreme endpoint only if
some member attains it. For a point of the product of those
intervals, some real member has at least the proposed m and
some member at least the proposed p. Their coordinatewise
maximum dominates the point for an unresolved target. For
a negative or positive target choose a member no larger in
the relevant coordinate. Inclusion flags are essential at
the limits. Thus the product introduces no new match in
the union and cannot create a possible target. Containment
gives the reverse inclusion. Leave an empty history empty.

When the target is possible the least choice sufficient
throughout equals the **largest pointwise cost** at actual
feasible bands, counting `fail` above four. This holds for
the exact set and the tight ranges.
At every fixed κ a finite feasible history without externally
known edges also admits two positive edge distances. Keep
its displacements and increase either zero distance to half
the smallest resolved magnitude, using h/2 if none resolved.
Unresolved answers persist, all resolutions stay strict and
the differences are unchanged. The [zero observation](#zero-and-the-wrap)
is sensitive to this fact.

Local answers can change. In `B-ordered` both readings allow
[0.05,0.30]. The U,N pair requires exactly

    0 ≤ m < 0.30,       0.05 ≤ p ≤ 0.40,       m−p < κ.

For [B](#unresolved-target-b), a feasible band with no count
needed requires m ≥ 0.20 and p < 0.10. Thus m−p > 0.10.
Such a band first exists for κ > 0.10, by choosing m = 0.20
and p just below 0.10. Through 0.10 the actual costs are
1 and 4. The tight ranges also allow cost 0, for instance
at (0.20,0.05). The worst cost stays four. One can lose
the conclusion that a match with no saved counts occurs
at **every** feasible band.

Closing every endpoint is a further relaxation. In `B-exact`
it changes a one-count guarantee to four. In `B-impossible`
it introduces an apparent target. Across the [301 checks](summary.csv),
the tight ranges add a local outcome in 21 cases and never
change the union. Closing endpoints changes the union in
14 cases. Those counts describe the saved tests. The proof
for tight ranges covers any finite history and one target.

## Worked Narrow records

Require both signed changes as well as positions for pairs.
The three signed candidates are on Narrow at widths 0,
0.1875 and 0.5 mm, IDs 13285, 16435 and 19375. All have
geometry 1425. Their links are 76, 76 and 69. Keep both
products 1/1 and 1/2 for each order. The three comparisons
are disjoint. For either horizontal assumption each list
in the combined selection therefore has either three
matches or none. Positions alone can give different answers.

The [builder](../../../physics_first/ring_lag_mismatch_check.py)
verifies the [short Narrow tests](../r431/REPLAY.md#worked-narrow-records)
against the full calculation at every saved piece and joint
assignment with these shifts and true bounds.

### Negative target A

Use s in [−0.35,−0.25], ν = 0.25, N and ℓ = −0.175 with
η = 0.0255. Before testing the direction the true offsets
are [−0.2005,−0.1495]. The [negative-edge result](../r431/REPLAY.md#the-negative-edge-in-example-a)
gives `fail` below m = 0.15, cost 2 on [0.15,0.2005)
and an impossible target at or above 0.2005.

In all three rows below the other pair is exact at 0.20
with P,N readings +0.20 and −0.20, so **m,p < 0.20**.
The variable pair has answers U,U.

| History | Bracket | Forward reading | Backward reading | Additional requirements |
|---|---|---|---|---|
| `A-paired` | [0.10,0.20] | +0.175 ± 0.025 | −0.15 ± 0.05 | p ≥ 0.15, m ≥ max(0.10,0.15−κ) |
| `A-margin` | [0.10,0.20] | +0.185 ± 0.015 | −0.15 ± 0.05 | p ≥ 0.17, m ≥ max(0.10,0.17−κ) |
| `A-contact` | [0.13,0.20] | +0.17 ± 0 | +0.25 ± 0.38 | p ≥ 0.17, m ≥ 0.17 below κ = 0.04 and m ≥ 0.13 thereafter |

With the original readings, κ = 0 gives cost 2. For any
κ > 0 let e = min(κ,0.05). Take x = p = 0.15 and
y = m = 0.15−e. Both answers remain unresolved. The target
can now match even with four counts. Narrowing the forward
reading protects cost 2 through κ = 0.02 inclusive, since
m cannot fall below 0.15 until κ **exceeds** 0.02.

### Unresolved target B

Use s in [−0.001,0.001], ν = 0.20, U and ℓ = +0.35 with
η = 0.25. Before testing the direction the allowed offsets
are {−0.20} ∪ [0.10,0.20]. The isolated point comes from
0.35 + 0.25 − 0.80 = −0.20. It enters at m ≥ 0.20.
For p ≥ 0.10, the [two-offset result](../r431/REPLAY.md#the-two-offsets-in-example-b)
gives cost 1 below m = 0.20 and cost 4 from m = 0.20 on.

Here the other pair is exact at 0.10 with U,U readings
+0.10 and −0.10, so **m,p ≥ 0.10**. The variable pair
has answers P,N.

| History | Bracket | Forward reading | Backward reading | Additional requirements |
|---|---|---|---|---|
| `B-paired` | [0.15,0.25] | +0.175 ± 0.025 | −0.20 ± 0.05 | p < 0.20, m < min(0.25,0.20+κ) |
| `B-margin` | [0.15,0.25] | +0.165 ± 0.015 | −0.20 ± 0.05 | p < 0.18, m < min(0.25,0.18+κ) |
| `B-contact` | [0.15,0.22] | +0.18 ± 0 | +0.20 ± 0.38 | p < 0.18, m < 0.18 below κ = 0.04 and m < 0.22 thereafter |

At κ = 0 the original readings require m < 0.20. With
e = min(κ,0.05) positive, take x = 0.20 and y = 0.20+e
with m = 0.20 and p = 0.10. Both directions resolve.
Now the negative point enters for the target. The lower
facing count no longer suffices, even with upper far added.
All four do suffice. The narrower reading protects cost 1
through κ = 0.02. At equality m is still **strictly** below
0.20.

### Isolated contacts

The backward reading in `A-contact` allows {0.13} ∪ [0.17,0.20].
For x = 0.17 the isolated y = 0.13 becomes available at
κ = 0.04 itself. Then (m,p) = (0.14,0.185) works. Similarly
`B-contact` allows [0.15,0.18] ∪ {0.22}. With x = 0.18,
y = 0.22 first enters at equality. Take (m,p) = (0.21,0.14).
Each isolated contact has exactly the permitted circular
error of 0.38. Both histories lose the smaller choice **at**
the threshold. Discarding a singleton or testing only open
intervals would miss this.

### History, target and saved choice

Use `A-stages` with a single U,U pair, bracket [0.10,0.23],
x = 0.23 and backward reading −0.16 ± 0.06. Thus
0.10 ≤ y ≤ 0.22. The calibration requires κ ≥ 0.01,
p ≥ 0.23 and m ≥ max(0.10,0.23−κ). The target requires
m < 0.2005. A match with `two` or `all` requires m < 0.15.

| Mismatch bound | What follows for the signed comparison |
|---|---|
| [0,0.01) | The history is impossible. |
| [0.01,0.0295] | The steps fit but the target is impossible. |
| (0.0295,0.08] | Both `none` and `lower` can match. Two counts suffice throughout. |
| (0.08,0.4] | Even all four counts can match at some bands. Two suffice at others. |

A further tile enters for κ > 0.03. It changes a positional
list without changing the signed comparison. At κ = 0.081,
sample 10, take m = 0.1495, p = 0.315, x = 0.23 and
y = 0.14925. The mismatch is 0.08075. Witness 11 below
fits the target.

Conversely in `B-only-negative` a P,N pair has x = 0.08,
y in [0.10,0.25]. It first fits at κ = 0.02. Since p < 0.08,
the target can use only −0.20. Its required m ≥ 0.20
forces y > 0.20 and hence κ > 0.12. Where possible,
the signed comparison separates with no extra counts.

### Why the divisor three is needed

Two pairs already split a gap. In `B-two-pairs` both brackets
are [0,0.35]. The first P,U pair fixes x = 0.31 and the second
P,N pair fixes x = 0.15. Each backward reading allows the
whole bracket. Together they require

    p < 0.15,    m ≥ 0.31−κ,    m < min(0.35,0.15+κ).

This first works for κ > 0.08. Equality fails the upper test.
For every larger bound, m = 0.23 and p = 0.10 satisfy the
conditions and the B target is possible.

In `B-three-pairs` retain the first pair. Replace the second
with P,U fixing **y** = 0.15, and add a U,N pair. All
unfixed readings permit the entire [0,0.35] bracket. Each
line gives the essential requirements from the indicated pair.

    1    p < 0.31,    m ≥ 0.31−κ
    2    m ≥ 0.15,    p < min(0.35,0.15+κ)
    3    m < 0.35,    m−p < κ.

The first two lines imply m−p > 0.16−2κ. Therefore
**3κ > 0.16**, or **κ > 4/75**. Conversely take any t
strictly between 4/75 and min(κ,0.08). Then m = 0.31−t,
p = 0.15+t satisfy all three lines and the B target.
No input endpoint difference or half difference from this
history gives 4/75. The three-edge cycle is essential.

At κ = 0.06 the [assignment](assignments.csv) for sample 4,
piece 0 has (m,p) = (0.26,0.205).

| Pair | x | y | Difference |
|---|---:|---:|---:|
| 1 | 0.31 | 0.255 | 0.055 |
| 2 | 0.2075 | 0.15 | 0.0575 |
| 3 | 0.2025 | 0.26125 | 0.05875 |

Reordering the three pairs or repeating the second and third
preserves the result. In contrast, `B-contradiction` combines
[the U,N pair](#what-tight-ranges-preserve) with a P,U pair
on the same [0.05,0.30]. Their diagonals require |m−p| < κ.
The history is impossible at zero and possible at every
positive bound. For example m = p = 0.15 admits x = 0.15,
y = 0.15+e and then the exchanged magnitudes with
e = min(κ,0.10). The exact conflict in `B-exact-conflict`
remains impossible even at h. `B-no-point` instead requires
κ ≥ 10⁻¹⁸. Its two reading windows miss by exactly that gap.

### Zero and the wrap

For the Narrow shifts and true bounds, take an unresolved
target at ℓ = 0. With η = 0 only zero qualifies and the signed
candidates separate with no extra count. At any η > 0 a
finite feasible history with unknown edges still allows both
signs close enough to zero. Choose positive feasible edges
[as above](#what-tight-ranges-preserve) and take q equal to
half the minimum of m,p,ν,η and 0.001. The Narrow tests at
±q give a possible match with all four counts. The cases
`A-at-zero`, `B-at-zero`, `A-near-zero` and `B-near-zero`
retain this distinction even for a resolved step of 10⁻¹⁸.
This is an exact arithmetic check.

* `forward-half` fixes x = h with N, so m < h. The backward
  step has U and must lie at or below m. At κ = 0 these
  contradict each other. For κ > 0 one can take y = m
  just below h. In `backward-half`, y = h and the P forward
  step must be strictly below h. Again the onset is >0.
* In `half-or-ordinary`, forward U allows [0.35,0.40] and
  backward U allows [0.12,0.20]. At κ = 0.15 only x = 0.35,
  y = 0.20 work. For κ > 0.15 some m below 0.20 also work.
  At κ = 0.20 the half step first permits m = h without
  constraining p. The [ranges](ranges.csv) keep the singleton
  κ = 0.15 and the included endpoint 0.20 separately.
* With one exact half step and one exact zero, the magnitude
  difference is h. Both `half-and-zero` and `zero-and-half`
  require κ = h. A positive report at the half step remains
  impossible.
* Fixed shifts are retained. With s = +0.35 or −0.35 the
  `fixed-22-margin` and `fixed-1893-margin` histories admit
  geometry 22 or 1893 respectively with no counts only when
  κ > 0.01. Neither change affects the three other lists.
  Inspect individual IDs even when the overall cost is unchanged.

### Actual orders and saved marks

These are joint bands recorded in [summary.csv](summary.csv).
Read piece 0 of [assignments.csv](assignments.csv) and
[results.csv](results.csv) for the actual steps and marks.
The last three columns give costs sufficient throughout,
using [the same patterns](../r432/profiles.csv) as R432.

| History | Sample | κ | m, p | Profile / pattern | Positions, hidden | Positions, known | Signed, either alignment |
|---|---:|---:|---|---|---|---|---|
| A-paired | 1 | 0 | 0.175, 0.175 | 69 / 35 | 4 | 4 | 2 |
| A-paired | 3 | 0.001 | 0.1495, 0.175 | 30 / 15 | fail | fail | fail |
| B-paired | 1 | 0 | 0.15, 0.15 | 50 / 27 | 2 | 1 | 1 |
| B-paired | 3 | 0.001 | 0.2005, 0.15 | 103 / 56 | fail | 4 | 4 |

* At zero mismatch in A the first pair uses 0.1625 in both
  directions. [Witness 18](witnesses.csv) has both shifts
  −0.30, true offsets −0.20025, starts (−1,0), movements
  (0,2,0,−1) and gap counts (1,1,1,2) against (1,1,1,1).
  The upper far count distinguishes these two assignments.
  At κ = 0.001 the first pair uses 0.15025 and 0.149375.
  Witness 11 uses −0.14975 and −0.20025, with the same
  starts and movements and all four counts equal to 1.
* At zero mismatch in B the second pair uses 0.175 in both
  directions. Witness 57 has both true offsets 0.125,
  starts (−1,0), movements (0,2,0,−1) and different lower
  facing counts, 1 and 2. At κ = 0.001 the second pair
  uses 0.19975 and 0.200625. Witness 63 uses 0.125 and
  −0.20. It has starts (−1,0), movements (0,2,0,−2) and
  gaps (2,1,2,1) against (2,1,1,1). The saved choice
  `two` sees (2,1) in each. The lower far counts differ.

Both sample 3 histories use a difference of 0.000875.
A bound does not require an assignment with equality.

## Reader

Run the [reader](../../../physics_first/ring_lag_mismatch_query.py)
from the repository root with the recorded numerical Python.
All numbers are exact fractions or decimals. Use a minus sign
on a negative reading, including −0.4 for a half step. Use
`--reading=-7/40` for a negative fraction outside a pair.
For each `--pair` give the bracket endpoints, forward direction,
reading and radius, then backward direction, reading and radius.
Use N, U, P or the full names. Repeat the option for more pairs.
The absence of pairs means an empty history. Supply either a
named example or your own observations.

With no `--mismatch` the output covers the entire closed range
of κ. The header gives the onset of each event including
equality. The timeline combines adjacent rows only when
all four selected order lists and the displayed decisions
and local costs agree. It can be shorter than [ranges.csv](ranges.csv).
Each fraction in the four choice columns gives matches /
maximum disjoint. The least choice throughout is the first
column without matches. `fail` means even all four counts
could match. `--counts` selects the fields actually saved
and defaults to `two`. The other columns audit the alternatives.

Use `--mismatch` to add the actual bands and target pieces,
and `--compare` to show the tight and closed controls after
the joint calibration. The examples show the joint band and
its calibration steps, the true offsets still possible and
then the first matching order by default. `--limit` affects
only this last listing. `--ids` gives all matching order IDs
for the saved choice. The header and totals still distinguish
eligibility, the target and absence of a match. With
`--calibration` the target is omitted. Specified `--edges`
are checked against the history, including its mismatch bound.

### Start with the two earlier records

    python -BS -m physics_first.ring_lag_mismatch_query --list
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --measurement combined --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --measurement combined --mismatch 0 --counts lower --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --measurement combined --mismatch .001 --counts all --ids --limit 3
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --measurement combined --mismatch 1/1000000000000000000 --counts all
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --measurement combined --mismatch .4 --counts all
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --measurement combined --mismatch 0 --counts none --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --measurement combined --mismatch .001 --counts two --ids --limit 3
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --measurement combined --mismatch .4 --counts all --ids

### Positive margins and contacts

    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-margin --measurement combined --counts all --mismatch .02
    python -BS -m physics_first.ring_lag_mismatch_query --a=-7/20 --b=-.25 --bound .25 --direction negative --reading=-7/40 --radius .0255 --pair '.1 .2 U .185 .015 U -.15 .05' --pair '.2 .2 P .2 0 N -.2 0' --measurement combined --counts all --mismatch 1/50
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-margin --measurement combined --counts all --mismatch .021
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-margin --measurement combined --counts lower --mismatch .02 --compare
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-margin --measurement combined --counts lower --mismatch .021
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-contact --measurement combined --mismatch .039
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-contact --measurement combined --mismatch .04 --counts all
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-contact --measurement combined --mismatch .039
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-contact --measurement combined --mismatch .04 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --a=-.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .22 P .18 0 N .2 .38' --measurement combined --mismatch .04 --ids

### Three different events

    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --mismatch 0
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --mismatch .01
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --mismatch 59/2000
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --mismatch .03
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --mismatch .08 --counts all
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-stages --measurement combined --mismatch .081 --counts all --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-only-negative --measurement combined --mismatch .12 --compare
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-only-negative --measurement combined --mismatch .121 --counts none
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-impossible --measurement combined --mismatch 0 --compare

### The steps alone

    python -BS -m physics_first.ring_lag_mismatch_query --calibration --mismatch 0
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-contradiction --mismatch 0
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-contradiction --mismatch .01 --compare
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-exact-conflict --mismatch .4
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-two-pairs --mismatch .08
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-three-pairs --mismatch 4/75
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-three-pairs --mismatch .06
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-three-reversed --mismatch .06
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --scenario B-three-repeated --mismatch .06
    python -BS -m physics_first.ring_lag_mismatch_query --calibration --pair '0 .35 P .31 0 U -.175 .175' --pair '0 .35 P .175 .175 U -.15 0' --pair '0 .35 U .175 .175 N -.175 .175' --mismatch .06

### Individual orders, maps and edge controls

    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-ordered --measurement combined --mismatch .10 --counts none --compare --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-ordered --measurement combined --mismatch .101 --counts none --compare --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --mismatch 0 --counts lower --ids --limit 0
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --mismatch 0 --counts lower --ids --horizontal known
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --mismatch .001 --counts two --ids --map Narrow .1875 --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-margin --mismatch .021 --measurement combined --order 13285 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-margin --mismatch .021 --measurement combined --order 22 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --measurement combined --map Upper 0 --mismatch 0 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-margin --problem original --measurement combined --mismatch .03 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --problem original --mismatch .001 --ids

### Known edges, fixed shifts, zero and the wrap

    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-paired --edges .149 .15 --mismatch .001 --counts all --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-paired --edges .20 .1 --mismatch .001 --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario fixed-22-margin --order 22 --counts none --mismatch .01 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --scenario fixed-1893-margin --order 1893 --counts none --mismatch .011 --ids
    python -BS -m physics_first.ring_lag_mismatch_query --exact .35 --bound .2 --direction unresolved --reading .075 --radius .0755 --pair '.12 .18 P .15 .03 N -.14 0' --order 22 --counts none --mismatch .011
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-at-zero --mismatch 0 --counts none --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario A-near-zero --mismatch 0 --counts all --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario B-no-point --mismatch 1/1000000000000000000 --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario forward-half --mismatch .01 --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario backward-half --mismatch .01 --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario half-or-ordinary --mismatch .15 --measurement combined --compare
    python -BS -m physics_first.ring_lag_mismatch_query --scenario half-or-ordinary --mismatch .2 --measurement combined --compare
    python -BS -m physics_first.ring_lag_mismatch_query --scenario half-and-zero --mismatch .4 --measurement combined
    python -BS -m physics_first.ring_lag_mismatch_query --scenario zero-and-half --mismatch .4 --measurement combined

## Independent checks

### Keep both true magnitudes

The [independent calculation](../../../tests/ring_lag_mismatch_oracle.py)
does **not** use the three-vertex projection, candidate κ
list, production bands or inverse tile solver. It uses the
[raw circular tests](../../../tests/ring_lag_steps_oracle.py)
at every bracket and shifted reading contact and in each open
gap. Split the forward half step from the ordinary values.
Keep both true magnitudes of every observation as separate
variables alongside m and p.

For a branch, each variable tᵢ has its own interval with
endpoint flags. A direction comparison gives a directed
constraint of weight zero, strict when resolved. Between
the two magnitudes put one edge each way of weight κ.
Interpret an edge i → j as tⱼ ≤ tᵢ plus its weight, strictly
for an edge marked strict. For example an ordinary forward
P gives x → p strict, and a backward U gives m → y inclusive.

For every directed walk i → j with n mismatch edges require

    lower(j) ≤ upper(i) + nκ.

Use < when a walk contains a strict comparison, the lower
endpoint is excluded or the upper endpoint is excluded.
Also test closed walks containing a strict comparison for
**nκ > 0**, even when the vertex has a wide interval. These
tests suffice. Add a temporary vertex for zero and edges
to and from every vertex for its upper and lower bounds.
Simple cycles through zero are exactly the endpoint tests.
Other cycles have nonnegative weight and need the extra
strict test. Apply the finite-cycle argument above.

For each source keep separate walk states for having seen
a strict edge and having seen none. In each state the
smallest n dominates all larger n since κ ≥ 0. A deque
advances cost-zero edges at the front and unit edges at
the back. For n = 0 check the constant directly. For n > 0
divide the endpoint difference by n and record strictness.
Take the strongest lower bound within the branch and the
earliest feasible branch across all components, admitting
a tie if any tied branch admits it. Enforce [0,h], including
rejection of >h. This independently returns a threshold and
its flag without sampling κ or assuming any maximum divisor.

Apply this calculation first to the whole edge square, then
to absolute mark cells, saved tiles and known edge pairs.
At a fixed point there is a third test. Clip each pair of
raw reading lists directly by the two directions and take
the least separation between their components, accounting
for excluded endpoints. Take the maximum over observations.

### Absolute marks and target cells

Use the [R426 mark cycles](../../../tests/ring_lag_arc_cycles.py)
and [R427 bounded cells](../../../tests/ring_lag_plan_cycles.py).
The [R431 continuum check](../r431/REPLAY.md#independent-proof-over-the-continuum)
covers 217 center representatives, 106,025 category settings
and 24,360,977 attainable circular blocks. Keep its record
and mark forms. Cut the true-offset cells at zero and shifted
reading ends. Test circular distance on singleton points and
in open gaps. A direction can gain or lose a hit only when
an edge reaches one of the resulting endpoints. For each
explanation keep the bits of the joint assignments hitting
an accepted cell. Intersect those bit sets before decoding
any choice. Distinguish impossible offsets from an empty
intersection with possible offsets.

The [archive tests](../../../tests/test_ring_lag_mismatch_archive.py)
check that the 251 target tiles cover the square disjointly
with the correct marks, then compare the earliest tile and
absolute-cell hits with all 117 ranges. At the 301 specified
bounds add the raw step endpoints, shifts by ±κ, absolute
mark cuts and reported endpoints to the two axes. Cut the
first axis again where either diagonal meets a horizontal
cut. At each vertical point or open strip split the second
axis at those diagonals, testing contact separately. Repeat
with axes exchanged to read both projection flags.
This covers each open cell, segment and intersection in
the arrangement, including a lone feasible or excluded
corner. Test the entire partition, both controls, individual
pieces and simultaneous points. Recheck every actual step
assignment and true target interval. Reconstruct the absolute
marks for each witness, including the reversed order.

### Regular grids and uneven spacings

The [grid check](../../../tests/ring_lag_mismatch_grid.py)
uses regular representatives of **all 10,804 weak orders**
of the six variable bracket and reading endpoints with 0
and h. Use all nine direction pairs. Each half-axis reading
can be empty, one closed interval or the complement of an
open gap. Use from one through seven spacings with every
interior level used by some endpoint. A uniform representative
does not by itself cover different lengths with the same
order. The continuous arguments above and the additional
uneven-spacing tests address that distinction.

Use eight ticks per spacing. For every κ equal to a whole
number of spacings, take m and p on every even tick.
The axis boundaries lie on input levels and the two possible
diagonals are m−p = ±κ. If two open gaps line up after a
shift, the three interior edge probes realize both orders
and equality. Otherwise the signs are fixed by the gaps.
For x and y take all ticks and compare the integer circular
distances and directions directly. At fixed edges, all
interval endpoints and mismatch shifts are even ticks.
A feasible contact is detected exactly. When free to take
an interior point, an odd tick is available between distinct
even endpoints. Equivalently, the nonempty allowable x
projection has even ends. An included even x leaves an
interval with even ends for y. For an interior odd x, a
cut from x±κ is odd and included, so it also leaves an
integer witness. Direct dilation of one integer set by a
spacing tests all mismatch bounds.

Compare 527,616 one-pair calibrations covering 217,719,936
edge decisions. Reconstruct 142,312 actual assignments.
Separately check both projection flags, emptiness, point
construction and diagonal removal over 107,244 combinations
of intervals and cuts on three and six levels. Check 276,110
intersections of normalized regions on the smaller grid.

On five levels use all brackets and circular reading shapes,
including those that omit levels. Retain each distinct
one-pair relation on edge probes. Intersect each reachable
set with every generator until no new set appears. This
covers arbitrary finite histories on that grid. Use a
shortest example per relation to test the production
calibration, reordering, repeating, step construction,
tight projections and closure under maxima.

| κ | One-pair relations | History relations |
|---:|---:|---:|
| 0 | 80 | 347 |
| 0.10 | 151 | 1,167 |
| 0.20 | 133 | 1,748 |
| 0.30 | 102 | 843 |
| 0.40 | 88 | 275 |

There are 546,647 intersection transitions and 22,132,806
tests of coordinatewise maxima. Tight ranges add edge pairs
in 3,509 of the 4,380 relations counted by bound. Cross each
relation with all 231 earlier target grids, giving 1,011,780
comparisons. Refine the edge probes using the absolute target
cuts and diagonals. Transfer the direct bitmap by the rank of
each coordinate and both signs against the diagonals. Check
the resulting local lists, union, actual point, step assignment,
tight ranges and closing control.
The 237,438,442 refined edge probes include 68,049,904
inside the calibrated sets. Of 3,079,317 pieces, 2,029,682
admit the target. A joint witness exists in all 882,817
feasible comparisons. Tight ranges add local answers in
39,524 comparisons. Closing endpoints changes the union in
19,300, including 16,159 with a previously impossible target.

Separately use the unprojected walk test for **all κ** with
each of the 69 archived histories and 231 earlier targets.
Check all 15,939 combinations at each cut and open gap.
For each shortest five-level history transform the bracket
and circular arc endpoints by each of two unequal spacings
t²/h and h−(h−t)²/h on [0,h], extended by reflection to
the signed circle. Cycle the target through the 231 grids.
Check these additional 8,760 combinations against the same
walk and absolute tests. The [extended checks](../../../tests/check_ring_lag_mismatch.py)
also compare the pinned and direct thresholds at the
constructed joint assignments.

### Constructed displacements and absolute marks

Revisit every one of the 106,025 R431 category settings.
Cycle the target reading across the full circle, a singleton,
a wrap block and directed subarcs. Give three observed pairs
containing a known edge pair. Include a lone half step on
alternating sides, a pair at the two edges and bracketed
intermediate steps. Use the largest actual mismatch or the
midpoint from that value to h. Check the three true pairs
and then fit without supplying the edges. Check that the
known point remains and that the joint band includes all
its matches. Read back the three constructed pairs at that
band. For all 2,968,700 geometry and count tests reconstruct
each positive result and [read its absolute marks](../../../tests/check_ring_lag_plan.py)
both ways. Test the two true offsets, reading errors and
direction at the joint point. The [counters](resources.txt)
give the totals for these deterministic checks.

All 106,025 constructed histories include unequal steps. In
72,653 the specified bound equals the largest actual mismatch.
The tests reconstruct 1,567,387 matches and exclude 1,401,313
choices. The two explanations use distinct offsets in 52,460
constructions, opposite signs in 45,357 and offsets more than
h apart in 3,427. At 6,910 settings more matches are possible
than at the original known point. These counts describe the
checks and carry no probability interpretation.

### Matching and cover certificates

The [seven geometries](../r432/geometry.csv) are 22, 177,
481, 1425, 1577, 1893 and 2205. Known horizontal alignment
removes 481 and 1577. Requiring both signed changes leaves
the [six order and product rows](../r432/circulation.csv).
Check the common assignments and the order identities
before applying the target filters.

The [189 profiles](../r432/profiles.csv) include 68 negative,
102 unresolved and 19 positive profiles. Each has four lists
of geometry numbers. Ignoring direction leaves 102 patterns
and 38 distinct individual lists. Since a joint band attains
the union, the same catalog suffices for every feasible piece
and every union. Expand each list over all 88 selections.
Keep two problems, ten maps plus all maps, two measurement
choices and two horizontal assumptions.

Independently recompute eligibility, the matching order IDs,
the totals and the least choices. In each [group](../r432/groups.csv)
check a matching of k edges with no repeated vertex on
either side and a cover of k vertices meeting every edge.
The matching attains k and the cover precludes anything
larger. Check by enumeration within maps and sum. There
are 909 groups with a match, 2,131 separated and 304 without
a signed link. Verify all 8,976 [pattern and map minima](../r432/by_map.csv)
and their four group references. These certificates were
reconstructed from their inputs. R433 uses the same keys
and leaves those files in place.

For instance pattern 27 in B at κ = 0 gives positional
totals 36/30, 10/10, 0/0 and 0/0 with hidden alignment.
All ten lower-count matches use geometry 1577. For both
signed changes, group 1611 has the three no-count matches.
Group 1630 has none with the lower count saved. The existence
and first appearance of every such match can be read from
[orders.csv](orders.csv) and [onsets.csv](onsets.csv).

Finally the [output check](../../../tests/ring_lag_mismatch_reader.py)
parses calibration alone at every saved bound and checks all
24,288 combinations of scenario, scope and saved choice.
It reads the thresholds and full timeline, rotating through
saved bounds for the fixed-κ output. Check every printed
region, cost, selected ID list and both controls when the
history fits. Read the joint steps, true offsets and actual
examples in the all-map selections, including order reversal
and each signed product. Run the literal commands above
separately to check argument handling and reproducibility.

## Reading the tables

The 16 tables contain 15,029 data rows. Coordinates are
rational µm. Sample numbers restart within each scenario.
The timeline is exact and continuous in its coverage. The
samples give additional evidence at selected values.

| Table | Rows | Use |
|---|---:|---|
| [Cases](cases.csv) | 69 | Name, number of pairs and complete target |
| [Steps](steps.csv) | 108 | Bracket and both directions, readings and error radii in observation order |
| [Windows](windows.csv) | 332 | Raw plus, minus and common components before directions |
| [Scopes](scopes.csv) | 88 | Eligible counts and surviving geometry and order IDs after movement and alignment filters |
| [Orders](orders.csv) | 483 | Per scenario and geometry, all positions, signed subset, links and first matches |
| [Tiles](tiles.csv) | 251 | Complete target square and first κ reaching each tile |
| [Ranges](ranges.csv) | 117 | Maximal intervals with the same set of reachable tiles |
| [Onsets](onsets.csv) | 6,072 | First history, target and four match thresholds for every scope |
| [Summary](summary.csv) | 301 | Fixed bounds, state, actual joint point, lists, costs and local alternatives |
| [Bands](bands.csv) | 274 | Disjoint calibrated regions before the target |
| [Pieces](pieces.csv) | 616 | Intersection with one tile, including impossible targets and a representative point |
| [Controls](controls.csv) | 602 | Tight range and closure controls at each sample |
| [Assignments](assignments.csv) | 1,392 | True steps, absolute difference, wrapped offsets and actual circular errors |
| [Offsets](offsets.csv) | 993 | Every admitted true target interval at a recorded point |
| [Results](results.csv) | 3,060 | Per choice, corresponding geometry and mark witness lists |
| [Witnesses](witnesses.csv) | 271 | Reusable exact assignments of both explanations |

* In an interval `left` and `right` give endpoint inclusion.
  A 1 includes that end. In an edge region `mp` adds
  m−p < κ and `pm` adds p−m < κ. Use κ from the summary.
  A missing row for a window or offset list means it is
  empty. The field `common` in windows tests exact equality
  of magnitudes before applying directions.
* For a threshold, `>=` includes the value, `>` excludes
  it, `never` marks no feasible bound and `no link` marks
  a missing signed comparison. Read history and target
  first. In the ranges table use the tile numbers to get
  local costs in any selection, including the case of no
  target in some reachable tiles. Its 117 intervals include
  20 with impossible history, six with impossible target
  and 91 with possible target.
* The four choice columns on a profile list geometries.
  Use the scope to filter the order IDs from those
  geometries. The summary columns `hidden` and `known`
  are the positional pair costs across maps. `signed`
  requires both signed changes, with the same result under
  either alignment. For other selections use the [pattern
  and map rows](../r432/by_map.csv). A blank profile means
  there is no feasible target at that point. A feasible
  profile can have four empty lists.
* The summary includes every change, an interior point of
  every open gap and selected extra bounds. There are 45
  impossible histories, 16 impossible targets and 240
  feasible joint points. Of 616 pieces, 525 admit the target.
  In the controls, `extra` counts additional local patterns
  including the impossible outcome, and `changed` compares
  the unions including feasibility.
* Join on scenario, sample and piece. Positive piece numbers
  refer to the point printed on that piece. Piece **0** refers
  to the simultaneous point in the summary where the target
  is possible. An assignment records one pair at this point.
  In 574 of the 1,392 assignments the magnitudes differ.
  Check each result by zipping the geometry and witness
  lists in order. There are 9,156 uses of the 271 witnesses,
  split 3,215, 2,675, 2,317 and 949 in choice order. Read
  only the counts for that saved choice.

## What is hardest to do in water?

**Producing the flow.** Compare gap, tilt, circulation and
core profiles across launches at a common age. Can those
repeat together? At 9 mm the modeled slowing of 8.28 mm²/s
still leaves the enclosed area growing at 0.50 mm²/s.
Nothing here adds evidence about production repeatability.

**Measuring it.** Measure the forward and backward endpoint
positions and a checked zero through the filled tank. Put
them on a common physical axis and verify that the endpoints
are on the stated sides. For true positions R₊, R₀, R₋ and
recorded positions r₊, r₀, r₋ with independently justified
absolute error bounds E₊, E₀, E₋, a sufficient bound follows
by the triangle inequality.

    x = R₊ − R₀,          y = R₀ − R₋
    |x−y| ≤ |r₊ + r₋ − 2r₀| + E₊ + E₋ + 2E₀.

A common translation of all three positions cancels. An
error affecting only the shared zero can enter twice.
If separate zero readings are used, retain both values and
their errors, and establish that they refer to the same
physical zero. Keep raw positions, both endpoints, approach,
times, directions and readings. Check the displacement
brackets and bounds for every pair. A certified bound common
to all must cover the largest required difference. Under
the assumed brackets h is always a trivial bound. For a
match threshold written >, equality still excludes a
match. For ≥, equality admits one. The formula provides a
sufficient upper bound, so exceeding a threshold in that
formula alone does not establish that the true steps differ
that much.

A wrapped phase reading cannot replace the physical position
check. Test repeated approaches, zero and changes over time
separately before attributing any contradiction to drift or
bias. Check horizontal alignment and independent redrawing
separately as well. Infer no measured accuracy, probability
or equipment tolerance.

Stop at the bounded mismatch comparison. No new sample,
release, design, placement search, retuning, added velocity
error, noise simulation, outline fit, evolution, 3D, pressure
replay, solver change or qualification, hardware, FEM or
historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure work](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops.

## Clean replay

Before the new calculation, verify 43,658 entries plus the
29 separate R374 interruption hashes. Reproduce [R432](../r432/REPLAY.md#clean-replay)
from a fresh disk export, including all 14 extended checks
and 50 reader commands. For R433 use a fresh export containing
the results here. Run each command **separately and sequentially**
from the repository root. The [driver](replay.sh) uses the
[shared setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON as needed for the
[recorded environment](resources.txt). Use disk scratch,
one numerical thread, 1,536 MiB address space and 420 s
per command and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r433/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r433/replay.sh maps
    timeout 420 bash docs/physics-first/r433/replay.sh traces
    timeout 420 bash docs/physics-first/r433/replay.sh comparisons
    timeout 420 bash docs/physics-first/r433/replay.sh response
    timeout 420 bash docs/physics-first/r433/replay.sh rounding
    timeout 420 bash docs/physics-first/r433/replay.sh recording
    timeout 420 bash docs/physics-first/r433/replay.sh starts
    timeout 420 bash docs/physics-first/r433/replay.sh intervals
    timeout 420 bash docs/physics-first/r433/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r433/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r433/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r433/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r433/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r433/replay.sh lag_band
    timeout 420 bash docs/physics-first/r433/replay.sh lag_report
    timeout 420 bash docs/physics-first/r433/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r433/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r433/replay.sh lag_mismatch
    timeout 420 bash docs/physics-first/r433/replay.sh tests

Require 43,658 prior entries, 29 interruption hashes, 1,416
inputs and 35 result hashes before and after each of the
20 phases. Keep 2,523 prerequisite tests, 550 earlier
products, the 13 direct R375 and R376 tables and the R405
primal and dual audit. The 16 new tables and [figure](lag_mismatch.png)
bring the total to 567 products. Repeat the prerequisites
and add 67 tests for a targeted total of 2,590. Use groups
of 2,056, 46, 54, 55, 52, 60, 64, 71, 65 and 67 tests in
separate processes, releasing their caches between groups.

Run all 26 extended parts separately in sequence under
the same limits. Use the numerical Python with the standard
library and `ulimit -v 1572864`. Numbered parts partition
each family by the zero-based enumeration index modulo the
number of parts. Sum each key across parts to compare with
the [saved counters](resources.txt).

    timeout 420 python -BS -m tests.check_ring_lag_mismatch ranks
    timeout 420 python -BS -m tests.check_ring_lag_mismatch algebra
    timeout 420 python -BS -m tests.check_ring_lag_mismatch history
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids0
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids1
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids2
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids3
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids4
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids5
    timeout 420 python -BS -m tests.check_ring_lag_mismatch grids6
    timeout 420 python -BS -m tests.check_ring_lag_mismatch cross0
    timeout 420 python -BS -m tests.check_ring_lag_mismatch cross1
    timeout 420 python -BS -m tests.check_ring_lag_mismatch cross2
    timeout 420 python -BS -m tests.check_ring_lag_mismatch spacings0
    timeout 420 python -BS -m tests.check_ring_lag_mismatch spacings1
    timeout 420 python -BS -m tests.check_ring_lag_mismatch spacings2
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks0
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks1
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks2
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks3
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks4
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks5
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks6
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks7
    timeout 420 python -BS -m tests.check_ring_lag_mismatch marks8
    timeout 420 python -BS -m tests.check_ring_lag_mismatch reader

Repeat all 64 [reader commands](#reader) in order with
the same limits. For the transcript digest prepend to each
raw standard output a UTF-8 line with a literal dollar sign,
one space, the unindented command exactly as printed with
its quotes and LF. Concatenate the results without extra
separators and take SHA-256. Also check the digest of the
raw standard outputs alone in the same order.
