# Checking one fixed direction band against opposite steps

[Report](../RING_LAG_STEPS.md) · [Figure](lag_steps.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

## Fixed comparison

Scientific R432 asks what can be decided about **one observed
record** after a finite sequence of opposite calibration steps.
The [previous comparison](../r431/REPLAY.md) used known edge
distances. Here they are unknown and constant. The zero has
been checked separately. Opposite steps in a pair cover the same
distance. We also calculate what follows if that last condition
is dropped.

The [input check](../../../physics_first/ring_lag_steps_inputs.py)
reads the 1,381 bound files and reconstructs all 15 R431 tables.
It compares all 35,743 rows field by field, including the controls.
Retain the ten [modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions per
outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. The [two same-map
problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time) stay separate.

* For pairs of drawings compare 146 incompatible pairs against
  1,023 accurate pairs. Both estimates in an accurate pair are
  within 1% of the modeled slowing of initial spreading. For
  an incompatible pair no single slowing can fit both to 1%
  even allowing for numerical error. Exclude 1,831 other pairs.
  Keep both relative orders of 14,925 comparisons. Reverse both
  sides together, exchanging starts and ends and negating the four
  movements and both signed circulation changes. The reference
  counts are unchanged.
* For identified originals compare 100 misses against 138 moved
  passes, with drawing 0 first. Keep the 1,380 comparisons.
  Exclude two open readings and ten unchanged originals.

This preserves all 31,230 [order identities](../r405/orders.csv)
for positions. Requiring agreement on both signed circulation
changes leaves 377 eligible links for pairs and 49 for originals.
Keep the [common numerical assignments](../r397/REPLAY.md)
and [joint products and residuals](../r398/REPLAY.md). An
ineligible order cannot be evidence for a separation.

## What the record contains

Use µm except where marked otherwise. Retain the [R431
record](../r431/REPLAY.md#what-the-record-contains). Use g = 0
and one stationary grid in each explanation. Reuse a point's
mark. Ties go up. With u and v the facing and far vertical
phases, write

    δ = 0.8,       h = δ/2 = 0.4,       w = 1−δ = 0.2
    mark(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u),       distance(x,y) = |wrap(x−y)|
    −h ≤ a ≤ s ≤ b ≤ h,       −h ≤ ℓ < h
    m = τ₋,       p = τ₊,       0 ≤ m, p, ν, η ≤ h.

Each explanation has its own s in the same closed [a,b]. Both
local reference centers are at −s. A fixed s is allowed, and
s = −h and +h are distinct. Share the horizontal phase between
the sides within each explanation. With known horizontal
alignment both explanations use the same phase. Hidden
alignment allows it to differ.

Keep the starting heights relative to the center marks,
mark(y,u)−mark(−s,u) and the far equivalent using v. Keep
the four signed movements in the order facing horizontal
and vertical, then far horizontal and vertical. At each side,
the marks at −1−s, −s and 1−s give two counts of gaps.

| Choice | Cost | Additional saved fields |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower and upper facing, then lower and upper far |

The target supplies the direction d, reading ℓ, circular error
radius η and an independent bound ν. For each explanation one
true λ has to meet all three tests

    |λ| ≤ ν                 distance(λ,ℓ) ≤ η
    d = N   negative        λ < −m
    d = U   unresolved      −m ≤ λ ≤ p
    d = P   positive        λ > p.

Apply the direction to the true value. Each explanation may
have a different λ. The report and both edges are common.
Neither raw half step is positive, since wrap(±h) = −h. No
offset, bias, approach dependence or drift is fitted.

## Exact conditions

### Check both readings on the step itself

Pair i has a closed bracket [l,u] inside [0,h], possibly a point.
Here u is the upper limit of the step. The two answers are
(d₊, ℓ₊, η₊) and (d₋, ℓ₋, η₋) for wrap(+x) and wrap(−x).
Use one x in this bracket. A new pair has a new x, even on
a repeated visit to the same bracket.

For sign σ equal to +1 or −1 take the union over k = −1,0,1

    Xσ = [l,u] ∩ ⋃ [σℓσ + kδ − ησ, σℓσ + kδ + ησ]
    X  = X₊ ∩ X₋.

These three lifts suffice since 0 ≤ x ≤ h, |ℓσ| ≤ h and
ησ ≤ h. A reading with radius h accepts the full circle. The
sign of the reading itself need not be the requested direction.
Each circular reading on the half domain is empty, a closed
interval, or the complement of one open gap. The intersection
with the bracket and the other reading can have up to **three**
closed components. Keep isolated points.

### Impose the two directions

Set S = X ∩ [0,h). Below h the offsets are x and −x. The
following conditions are necessary and sufficient, each subject
to S being nonempty.

| Answers at +x, −x | Required x in S | Equivalent edge test |
|---|---|---|
| P, N | x > max(m,p) | max(m,p) < sup S |
| U, U | x ≤ min(m,p) | min(m,p) ≥ min S |
| P, U | p < x ≤ m | S meets (p,m] |
| U, N | m < x ≤ p | S meets (m,p] |
| All others | None | Impossible below h |

At x = 0 only U,U works. The first test stays strict even if
the supremum is included. The minimum in the second row is
attained. If h belongs to X also allow N,N at m < h or U,U
at m = h, independently of p. These are the only answers at h.
Merge the ordinary and half-step options without overlap by
giving the entire m = h side to the half step for U,U if it
is available.

For either mixed pair let z be the smaller edge, y the larger.
Write the components of S in order with lower ends Lᵢ and
upper limits Rᵢ. For y choose the last component starting at
or below it. The exact test in that strip is

    Lᵢ ≤ y < Lᵢ₊₁,       z < y,       z < Rᵢ.

Use y ≤ h at the last strip. A component reduced to one
point works if that point is greater than z. At the open
upper limit h there is always room below it when z < h
and the other inequalities hold. Earlier components cannot
supply a larger x and later ones have yet to start.
This gives disjoint products of intervals, possibly cut by
the strict diagonal m < p or p < m.

For instance, in `B-three-pieces` the two readings give
X = [0,0.05] ∪ [0.15,0.25] ∪ [0.35,0.40]. The P,U requirement
rules out h. At m = 0.149, p = 0.05 the first component
ends too soon. At m = 0.15 the second component starts in
time. With m = 0.40 the upper requirement is p < 0.40.

### Keep one band for the entire history

Start from the closed [0,h] square or a supplied known pair.
Intersect with the union for each step. For two pieces, intersect
each axis keeping its endpoint flags, and keep both strict
orders. Opposite strict orders give an empty intersection. With
z < y restrict the smaller projection to z < sup y and the
larger to y > inf z. This is sufficient for both new projections,
since either opposite endpoint can be approached from within.
Drop redundant diagonals. All bounds are exact. A point at an
open end is never made feasible by taking a limit.

The [implementation](../../../physics_first/ring_lag_steps.py)
takes these intersections and keeps the pieces disjoint. At
a proposed (m,p), recompute the step sets directly. Intersect
each Xσ with the true direction set for its sign below h, add
the half step if allowed, then intersect the two sets. Pick a
point or an interior midpoint and read both answers back.
Doing this once per pair works because there is no equality
constraint between different pairs.

### Three different relaxations

* `separate` allows two magnitudes x₊ and x₋ inside the same
  supplied bracket, each meeting its own reading and direction.
  Check X₊ and X₋ individually. Below h, P needs an x₊ > p
  and U needs an x₊ ≤ p. On the backward side N needs an
  x₋ > m and U an x₋ ≤ m. Apply the same half-step rule to
  each sign independently. Keep one fixed band for the whole
  list. This relaxes the measurement assumption before calibration.
* `bounds` takes the **jointly calibrated** set C, forms the
  smallest interval containing each axis projection, and uses
  their product. Retain the actual endpoint flags. Forgetting
  the association between edges can add pairs.
* `closed` also closes any excluded endpoints of those two
  intervals. An empty C stays empty in both bounds controls.

The last two are mathematical controls. They need not describe
a real history. There is no general inclusion between the
separate-steps set and the product of the tight ranges.

For example, in `B-half-option` the two unresolved steps have
the same possible magnitudes [0.10,0.40]. Both tests admit
m = 0.40 with any p via the half step. For m < 0.40 both
edges must reach 0.10. The product of the two tight ranges
includes (0.10,0), which even the separate steps disallow.
In example A below the separate steps allow m = 0.10,
which the product of the tight ranges excludes.

### Apply the observed report

The [audit](../../../physics_first/ring_lag_steps_audit.py)
intersects the history pieces with the [R431 inverse
conditions](../r431/REPLAY.md#exact-conditions) for the
specified target. The result covers exactly the calibrated
set, marking any impossible target pieces explicitly.

In brief, clip the true offset domain to the bound and closed
reading arc, then test the direction at the edges. For each
joined pair of grid assignments require an admitted true
offset from **each** of the two intervals for that assignment.
Only after that intersection take a union across assignments.
Doing the union first could combine marks that never coexist.
The [absolute check](#independent-checks) uses its own marks
and the same quantifier order.

Each resulting piece records four nested lists of matching
geometries. Expand these to order IDs for the chosen problem,
map, width, measurement and horizontal alignment. If the
history is empty of solutions, report an impossible history.
If a band has no true offset consistent with the target,
report an impossible target there. If a required signed link
is absent, report it as missing. Otherwise a nonempty list
means that the saved fields can match. An empty list means
separation. The least choice is the first empty list in
cost order, or `fail` if even the fourth list has a match.
Use the actual saved choice for the verdict.

## One band attains the union

Let C be the set of calibrated edge pairs. It is closed under
**coordinatewise maximum**. For two members take the larger m
and the larger p, possibly from different members. Check one
calibration pair at a time.

* For U,U either witness still works as the edges increase.
  This includes a half step with m = h.
* For P,N take the larger of the two witnessing magnitudes.
  It belongs to the same bracket and fits both readings. It
  exceeds both new edges and remains below h.
* For P,U take the witness at the larger p. The unresolved
  edge m can only grow. For U,N take the witness at the
  larger m by the same argument.
* For N,N both witnesses are h and the larger m stays below h.

Intersections preserve this property. The separate-step
control has it too. For a resolved step use the witness from
the larger relevant edge and for an unresolved step keep either
witness. For a raw forward step reported negative the half-step
test depends on m. The two rectangular controls are immediate.

Take one actual point from each feasible piece for the target,
including point pieces. For an **unresolved** target all allowed
true offsets stay allowed when the edges increase. This keeps
each mark assignment, each signed product and every surviving
order. The coordinatewise maximum of this finite set of points
is therefore a single calibrated pair achieving the entire
union. For a **negative** target take the point with smallest
m. For a **positive** target use smallest p. The other edge has
no effect. No unattained infimum or supremum has been used.
The implementation checks the resulting point against both the
regions and the forward decision and constructs the steps there.

This gives more than an upper bound. At that band one can keep
a single calibration history with its chosen true magnitudes
and obtain **all four lists at once**, for every map and selection.
The largest disjoint families and their covers for the lists
are attainable there. Each possible match still has its own
pair of explanations, shifts, true offsets and numerical
assignments. A union counts an order once. It does not add
counts across bands, assert that all alternatives are true
in one experiment or mix different target reports. The
[conflict across reports](../r431/REPLAY.md#one-report-and-the-disjoint-maximum)
remains possible.

The least choice sufficient throughout is the first empty
list of the union. Equivalently, it is the largest of the
pointwise costs on feasible pieces, treating `fail` as
larger than four. When no band admits the report there is
no such cost.

## What separate bounds lose

For this single-target guarantee, replacing C **after calibration**
by its two tight intervals changes neither feasibility nor the
union. For any point in their product there is a real member
of C with at least that m and one with at least that p.
This holds at an upper endpoint only if that endpoint is
included. Take the coordinatewise maximum for an unresolved
target. Every match at the proposed point is then a real
possibility. For a resolved target choose an actual member
no greater in the relevant coordinate, using the lower
endpoint flag. The reverse inclusion follows from containment.

This does not preserve pointwise possibilities. In the
`B-ordered` history a pair of magnitude x in [0.05,0.30]
has U,N answers. The two readings allow the whole bracket.
Then m < x ≤ p for some x is equivalent to

    0 ≤ m < 0.30,       0.05 ≤ p ≤ 0.40,       m < p.

For the unresolved [example B](#example-b) target the actual
feasible costs are 1 and 4. At m ≥ 0.20, the strict order forces
p > 0.20 and both signs enter. Below m = 0.20 the report is
possible only with p ≥ 0.10 and just the positive piece enters.
Dropping the diagonal admits (0.20,0.05). Only −0.20 qualifies
there, giving cost 0. Thus a match with no saved counts goes
from possible at **every** feasible band to possible at only
some of them. The cost sufficient throughout remains four.

A second pair with the opposite P,U answers on the same
bracket would require p < m. This is `B-contradiction`.
The whole history is impossible even when each pair can
use a different x. Checking signs separately, or dropping
the diagonal of each pair **before** fitting the history,
would admit (0.10,0.10). Closing endpoints causes a different
loss, even for exact steps, as in `B-exact` below.

## Why zero is different

Take any feasible **finite** history without externally supplied
edges. Fix its true steps. Every resolved answer has a strictly
positive magnitude. If there are any, let ε be half the smallest
of these magnitudes, including h when resolved at the seam.
Otherwise take ε = h/2. Replace m,p by max(m,ε), max(p,ε).
All unresolved answers persist and every resolved step remains
strictly beyond its edge. Neither edge can be forced to zero.
A half-step U,U can force m = h.

In either Narrow setting below, take a target U at ℓ = 0.
For any η > 0 the enlarged band permits both ±q for a small
enough q > 0, for instance half the minimum of m,p,ν,η and
0.001. The [Narrow rules](../r431/REPLAY.md#worked-narrow-records)
then give a match even for all four counts. At η = 0 only
λ = 0 can qualify and the three signed candidates separate
with no extra counts. See the `near-zero` and `at-zero` cases,
where an exact resolved pair as small as 10⁻¹⁸ still leaves
this distinction. All such perturbations are exact arithmetic
tests, with no implication for real instrument resolution.

## Worked Narrow records

Use positions and both signed changes for pairs. Both horizontal
assumptions give the same answer for these surviving signed
orders. The three IDs are 13285, 16435 and 19375. They use
geometry 1425 at widths 0, 0.1875 and 0.5 mm on Narrow, with
links 76, 76 and 69. Retain both products 1/1 and 1/2 per
link use. For any choice the signed total here is either
three matches, all disjoint, or zero. The [short tests](../r431/REPLAY.md#worked-narrow-records)
use T, the allowed true offsets after the target direction.
The [builder](../../../physics_first/ring_lag_steps_check.py)
checks them against the full masks on all A and B examples.

### Example A

Use −0.35 ≤ s ≤ −0.25, ν = 0.25 and a negative report at
−0.175 with η = 0.0255. Before the direction test the true
offsets run from −0.2005 to −0.1495. The [two changes of
answer](../r431/REPLAY.md#the-negative-edge-in-example-a)
are at m = 0.15 and m = 0.2005. Below 0.15 all four counts
can match. In [0.15,0.2005) two suffice. From 0.2005 on
the negative report is impossible. The positive edge has no
effect on this target.

| Pair | Bracket | + answer | − answer | Shared x from readings |
|---|---|---|---|---|
| 1 | [0.10,0.20] | U +0.175 ± 0.025 | U −0.15 ± 0.05 | [0.15,0.20] |
| 2 | {0.20} | P +0.20 ± 0 | N −0.20 ± 0 | {0.20} |

Pair 1 gives m,p ≥ 0.15. Pair 2 gives m,p < 0.20. Thus the
two selected counts work at **every** possible band. With
different magnitudes pair 1 only needs m ≥ 0.10 and p ≥ 0.15.
For example m = 0.125, p = 0.175, x₊ = 0.175 and x₋ = 0.125
work for separate steps. Even all four can then agree.

The first pair alone already gives cost 2 where the target
is possible, leaving m ≥ 0.2005 to be rejected by the target.
For an exact U,U pair at 0.15 and exact P,N pair at 0.20
the cost is also 2. Lower the first magnitude by 10⁻¹⁸ and
four can match. With just an exact P,N pair at 0.05 and
target radius 0.025, T is [−0.20,−0.15] and one count suffices.

An unresolved target at −0.40 with radius 0.15 leaves only
±0.25 before testing its direction. Bracket both edges by
[0.20,0.30) with exact U,U then P,N pairs. Reaching neither
point is impossible for the target. Reaching only −0.25
requires two counts, reaching only +0.25 requires four, and
when both enter even four can match. An extra exact P,U
or U,N pair at 0.25 forces just the negative or positive
point respectively. Closing the strict edge would lose
either guarantee.

### Example B

Use −0.001 ≤ s ≤ 0.001, ν = 0.20 and an unresolved report
at +0.35 with η = 0.25. Before applying the direction the
allowed offsets are {−0.20} ∪ [0.10,0.20]. The singleton
comes from +0.35 + 0.25 − 0.80 = −0.20, right on the bound.
It enters T at m ≥ 0.20. The positive piece enters at p ≥ 0.10.

| Pair | Bracket | + answer | − answer | Shared x from readings |
|---|---|---|---|---|
| 1 | {0.10} | U +0.10 ± 0 | U −0.10 ± 0 | {0.10} |
| 2 | [0.15,0.25] | P +0.175 ± 0.025 | N −0.20 ± 0.05 | [0.15,0.20] |

Pair 1 puts both edges at least 0.10 from zero. Pair 2 requires
both **strictly** below 0.20. This leaves just positive offsets,
so the lower facing count suffices. With separate magnitudes
m can be as large as any value below 0.25. For example, at
(m,p) = (0.20,0.10) use x₊ = 0.175 and x₋ = 0.225 for pair 2.
Both true offsets −0.20 and +0.10 are then available. The
[R431 witness](../r431/REPLAY.md#the-two-offsets-in-example-b)
has identical starts (−1,0), movements (0,2,0,−2) and selected
counts (2,1). The lower far counts differ. All four counts
are required. This band also illustrates the error in
closing the upper limit, even with an exact P,N pair at 0.20.

* Increase the positive reading radius of pair 2 by 10⁻¹⁸
  and the common magnitude can exceed 0.20. Four are required.
* Replace its negative reading by −0.225 ± 0.025. The only
  common magnitude is exactly 0.20 and one count still suffices.
  Reduce that radius by 10⁻¹⁸ and the history becomes impossible.
* Keep the original pairs and change the target to exactly
  −0.20. A U target is impossible. N is possible and needs
  no counts. This distinction survives at every calibrated band.
* With both edges in [0.20,0.30), increasing the original
  target error to 0.251 permits all four counts to agree.
  Reflecting the original reading to −0.35 with η = 0.25
  instead gives cost 2.

### Actual bands, orders and fields

For each row below the [summary](summary.csv) supplies one
actual band giving **all** the lists. Use piece 0 of
[assignments](assignments.csv) and [results](results.csv)
to reconstruct it. The table gives the least number of
reference counts sufficient across all bands in the row.

| Case | m, p at the joint band | Profile / pattern | Positions, hidden | Positions, known | Both signed changes, either alignment |
|---|---|---|---|---|---|
| A paired | 0.175, 0.175 | 69 / 35 | 4 | 4 | 2 |
| A separate | 0.125, 0.175 | 30 / 15 | fail | fail | fail |
| B paired | 0.15, 0.15 | 50 / 27 | 2 | 1 | 1 |
| B separate | 0.225, 0.15 | 103 / 56 | fail | 4 | 4 |

For A paired take calibration magnitudes 0.1625 and 0.20.
[Witness 18](witnesses.csv) for geometry 1425 with only the
lower count uses shifts −0.30, −0.30 and both true offsets
−0.20025. Both starts are (−1,0) and both movements are
(0,2,0,−1). The gap counts are (1,1,1,2) and (1,1,1,1).
The second selected count would distinguish these two.
If the first calibration pair has separate magnitudes 0.1625
and 0.1125, witness 11 at the A separate band instead has
all four counts equal to 1 and true offsets −0.14975
and −0.20025.

For B paired use magnitudes 0.10 and 0.175. Witness 57
has true offsets 0.125, 0.125, starts (−1,0), movements
(0,2,0,−1) and lower facing counts 1 and 2. For B separate
the second pair can instead use 0.175 and 0.2375. Witness 63
then admits 0.125, −0.20 with starts (−1,0), movements
(0,2,0,−2) and the same selected counts (2,1).

For a direct certificate lookup, take the B paired pattern
27 in [by map](by_map.csv). Across maps, positions alone with
hidden alignment give 36/30, 10/10, 0/0 and 0/0. Each fraction
is matches / maximum disjoint. The ten lower-count matches
all use geometry 1577, excluded with known alignment. For
both signed changes, group 1611 has the three surviving orders
at no counts, while 1630 has none with the lower count.
All 49 original links separate after the movements test.
Selections without a signed link remain marked as such.

With positions alone, there are also sharp changes for fixed s.
At s = +0.35 consider order 22, and at s = −0.35 order 1893.
Use ν = 0.20 and U at 0.075 ± 0.0755. One exact P,N pair
at 0.15 keeps both orders out even without counts. Closing
its strict cap still keeps them out. Moving the pair to
0.15 + 10⁻¹⁸ admits the corresponding order at some bands
with m > 0 and p > 0.15. A lower facing count suffices
for that order. The added orders are absent from the
signed selection.

## Reader

From the repository root use the standard-library
[reader](../../../physics_first/ring_lag_steps_query.py).
Enter exact decimals or fractions. Attach negative fractions
outside quotes with `=`. Distances are in µm except for the
map width in mm. Give a `--pair` for each step pair in order.
Its eight fields, grouped here for clarity, are

    "LO HI   D+ L+ E+   D- L- E-"

The closed bracket comes first, followed by direction, reading
and error radius for +x, then the same fields for −x. Use N,
U, P or the full words in the pair. For the target use the
full word and give `--a`, `--b` or a fixed `--exact`, plus
the true `--bound`, `--reading` and error `--radius`.
Both raw half steps use a **reading** of −0.4 when exact.
The step magnitude itself is +0.4.

* `--calibration` checks only the history. With no pairs the
  full square is available. `--edges M P` pins the two distances
  for any query. An inconsistent history is still rejected.
* `--compare` adds the separate, tight bounds and closed
  bounds controls. All four modes retain the original target.
* Default to pairs, positions, hidden horizontal phase, all maps,
  and the two selected counts. Choose `--problem original`,
  `--measurement combined`, `--horizontal known`, an individual
  map and width or one order as needed. The `--counts` flag
  takes `none`, `lower`, `two` or `all`.
* Each feasible row gives matches / maximum disjoint for all
  choices, the minimum and the actual saved verdict. The
  summary includes the range of costs and the least choice
  throughout. Regions are alternatives with no frequency
  weights. Parentheses exclude an endpoint, brackets include
  it and braces denote one point. Keep any printed diagonal.
* `--ids` prints the surviving order IDs for the saved choice.
  The default shows one matching example at the joint band.
  `--limit 0` omits those examples. The possible true offsets
  printed there refer to that **particular** band. The two
  bounds controls do not claim calibration witnesses.
  Signed circulation changes are rounded only in the display.

### Calibration alone

    python -BS -m physics_first.ring_lag_steps_query --calibration
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.1 .2 U .175 .025 U -.15 .05' --pair '.2 .2 P .2 0 N -.2 0' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.2 .05' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.05 .30 U .175 .125 N -.175 .125' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.05 .30 U .175 .125 N -.175 .125' --pair '.05 .30 P .175 .125 U -.175 .125' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.2 .2 U .2 0 U -.2 0' --pair '.2 .2 P .2 0 N -.2 0' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '0 .4 P -.30 .35 U .10 .35' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.1 .4 U .25 .15 U -.25 .15' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '0 0 U 0 0 U 0 0' --pair '2/5 2/5 N -2/5 0 N -2/5 0'
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.4 .4 U -.4 0 U -.4 0'
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.4 .4 P -.4 0 N -.4 0' --compare
    python -BS -m physics_first.ring_lag_steps_query --calibration --pair '.15 .25 P .175 .025 N -.225 .025' --edges .2 .1 --compare

### Negative and wrapped targets in A

    python -BS -m physics_first.ring_lag_steps_query --a=-7/20 --b=-1/4 --bound 1/4 --direction negative --reading=-7/40 --radius .0255 --measurement combined --limit 0
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .2 U .175 .025 U -.15 .05' --pair '.2 .2 P .2 0 N -.2 0' --a -.35 --b -.25 --bound .25 --direction negative --reading -.175 --radius .0255 --measurement combined --compare --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .2 U .175 .025 U -.15 .05' --pair '.2 .2 P .2 0 N -.2 0' --a -.35 --b -.25 --bound .25 --direction negative --reading -.175 --radius .0255 --measurement combined --counts lower --limit 3 --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .2 U .175 .025 U -.15 .05' --a -.35 --b -.25 --bound .25 --direction negative --reading -.175 --radius .0255 --measurement combined --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.149999999999999999 .149999999999999999 U .149999999999999999 0 U -.149999999999999999 0' --pair '.2 .2 P .2 0 N -.2 0' --a -.35 --b -.25 --bound .25 --direction negative --reading -.175 --radius .0255 --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.05 .05 P .05 0 N -.05 0' --a -.35 --b -.25 --bound .25 --direction negative --reading -.175 --radius .025 --measurement combined --counts lower
    python -BS -m physics_first.ring_lag_steps_query --pair '.2 .2 U .2 0 U -.2 0' --pair '.3 .3 P .3 0 N -.3 0' --a -.35 --b -.25 --bound .25 --direction unresolved --reading -.4 --radius .15 --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.2 .2 U .2 0 U -.2 0' --pair '.3 .3 P .3 0 N -.3 0' --pair '.25 .25 P .25 0 U -.25 0' --a -.35 --b -.25 --bound .25 --direction unresolved --reading -.4 --radius .15 --measurement combined --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.2 .2 U .2 0 U -.2 0' --pair '.3 .3 P .3 0 N -.3 0' --pair '.25 .25 U .25 0 N -.25 0' --a -.35 --b -.25 --bound .25 --direction unresolved --reading -.4 --radius .15 --measurement combined --compare

### Example B and the isolated contact

    python -BS -m physics_first.ring_lag_steps_query --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.2 .05' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --ids --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.2 .05' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts none --limit 3 --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.2 .2 P .2 0 N -.2 0' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025000000000000001 N -.2 .05' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.225 .025' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.225 .024999999999999999' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.2 .05' --a -.001 --b .001 --bound .2 --direction unresolved --reading -.2 --radius 0 --measurement combined --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --pair '.15 .25 P .175 .025 N -.2 .05' --a -.001 --b .001 --bound .2 --direction negative --reading -.2 --radius 0 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_steps_query --pair '.05 .3 U .175 .125 N -.175 .125' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts none --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.05 .3 U .175 .125 N -.175 .125' --edges .2 .05 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts none --compare

### Alignment, maps, signed links and original drawings

    python -BS -m physics_first.ring_lag_steps_query --edges .2 .1 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --counts all --ids
    python -BS -m physics_first.ring_lag_steps_query --edges .2 .1 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --counts all --ids --horizontal known
    python -BS -m physics_first.ring_lag_steps_query --edges .2 .1 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --map narrow 3/16 --order 16435 --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --map upper .5
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --order 22
    python -BS -m physics_first.ring_lag_steps_query --pair '.1 .1 U .1 0 U -.1 0' --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --problem original --measurement combined --counts none
    python -BS -m physics_first.ring_lag_steps_query --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --problem original --order 29851 --counts none --ids

### Known edges, zero, fixed shifts and the wrap

    python -BS -m physics_first.ring_lag_steps_query --pair '0 0 U 0 0 U 0 0' --pair '1e-18 1e-18 P 1e-18 0 N -1e-18 0' --a -.35 --b -.25 --bound .25 --direction unresolved --reading 0 --radius 1e-18 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_steps_query --pair '0 0 U 0 0 U 0 0' --pair '1e-18 1e-18 P 1e-18 0 N -1e-18 0' --a -.35 --b -.25 --bound .25 --direction unresolved --reading 0 --radius 0 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_steps_query --pair '1e-18 1e-18 P 1e-18 0 N -1e-18 0' --edges 0 0 --a -.001 --b .001 --bound .2 --direction unresolved --reading 0 --radius 1e-18 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_steps_query --pair '.15 .15 P .15 0 N -.15 0' --exact .35 --bound .2 --direction unresolved --reading .075 --radius .0755 --order 22 --counts none --ids --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.150000000000000001 .150000000000000001 P .150000000000000001 0 N -.150000000000000001 0' --exact .35 --bound .2 --direction unresolved --reading .075 --radius .0755 --order 22 --counts none --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.15 .15 P .15 0 N -.15 0' --exact -.35 --bound .2 --direction unresolved --reading .075 --radius .0755 --order 1893 --counts none --ids --compare
    python -BS -m physics_first.ring_lag_steps_query --pair '.150000000000000001 .150000000000000001 P .150000000000000001 0 N -.150000000000000001 0' --exact -.35 --bound .2 --direction unresolved --reading .075 --radius .0755 --order 1893 --counts none --ids
    python -BS -m physics_first.ring_lag_steps_query --pair '.4 .4 N -.4 0 N -.4 0' --exact 0 --bound .4 --direction negative --reading -.4 --radius 0
    python -BS -m physics_first.ring_lag_steps_query --pair '.4 .4 U -.4 0 U -.4 0' --exact 0 --bound .4 --direction unresolved --reading -.4 --radius 0
    python -BS -m physics_first.ring_lag_steps_query --pair '.4 .4 N -.4 0 N -.4 0' --exact 0 --bound .4 --direction positive --reading -.4 --radius 0
    python -BS -m physics_first.ring_lag_steps_query --pair '.4 .4 N -.4 0 N -.4 0' --exact 0 --bound .4 --direction positive --reading -.4 --radius 1e-18

## Independent checks

The [independent calculation](../../../tests/ring_lag_steps_oracle.py)
uses absolute coordinates. It imports no production decisions.
The [extended checks](../../../tests/check_ring_lag_steps.py)
compare those calculations to the solver. The continuum argument
has three parts. Classify a single step for every weak order,
intersect the resulting exact sets for any finite list, then
apply the independently verified R431 target on the same two
axes. The finite history and target crosses below test that
composition. They do not assume real measurements lie on a
particular lattice.

### Every order of the step endpoints

After clipping a reading to [0,h], describe it by an empty
set, a closed interval or the complement of one open gap.
On n+1 ordered nodes there are (n+1)² + 1 choices including
the empty set. For an interval [a,b] use its midpoint and
half-length. For the complement of (a,b) use the opposite
center on the circle and radius h−(b−a)/2. Reflect the
backward center. This includes contacts at 0 and h, the full
interval and the two endpoints alone.

Together with the bracket at most six distinct interior
endpoints occur. Enumerate 1 through 7 gaps and require every
interior node to be used. Any strictly increasing relabeling
of the resulting cuts keeps the membership of x, the weak
order of x,m,p and the seam test. For each setup test m,p
on every cut and in every gap, including equality and both
strict orders in the same gap. Use eight integer ticks per
gap, with a single interior probe at tick 4 or two ordered
probes at ticks 2 and 6. This leaves a tick for x in each
remaining gap. Evaluate both true coordinates at **every**
tick against the raw circular distances and directions.
Require the same tick for the paired test. For the separate
test evaluate the two existences independently.

There were 10,804 ordered settings. The common magnitude sets
had 0, 1, 2 and 3 components in 5,213, 4,903, 624 and 64
settings respectively. All nine direction pairs on 1,207,324
edge probes with both step conventions gave 21,731,832
decisions. Of 97,236 settings with directions, 4,179 lost
the whole history when sharing the magnitude, and 12,109
more retained fewer bands. The exact sets removed 349,664
edge probes. All 49,386 constructed region examples agreed
with the independent magnitudes and raw answers.

### From one pair to a finite history

A region uses two intervals with endpoint flags and at most
one strict order. Axis intersection uses only the relative
order of four endpoints and their flags. Tightening the
projections uses only the endpoints of the two new intervals.
Check every such ordering on six nodes including 0 and h,
then on three nodes as well. For each candidate product
compare the actual projections and coverage against the
direct test, including both orders in each gap. The checks
covered 4,581 interval pairs, 11,913 nonempty and 1,830
empty regions and all 83,521 pairwise intersections of
normalized regions on three nodes.

Inductively each new calibration pair intersects the previous
disjoint union with another disjoint union. The axis and order
tests above are exact for every intersection, including strict
contacts. No new kind of edge boundary can arise at any length.
For a finite cross-check take five nodes 0, 0.1, 0.2, 0.3, 0.4
including the gaps between them. Use all 15 brackets, both
sets of 26 clipped readings and all nine answer pairs. Form
the intersection closure of their actual edge-probe sets
from the whole square. Retain one shortest history for each
distinct set. This includes the empty list and the empty set
of solutions.

| Test | Single-pair sets | Transitions | Distinct sets | Shortest lengths 0,1,2,3,4 |
|---|---:|---:|---:|---|
| Shared magnitude | 80 | 27,760 | 347 | 1, 79, 186, 79, 2 |
| Separate magnitudes | 88 | 24,200 | 275 | 1, 87, 171, 16, 0 |

Check the histories in both orders and repeated, recover the
marginal endpoints independently, and check 2,279,149 maxima
of two members. Taking the product of the two tight ranges
added edge pairs in 264 of the paired sets and 64 of the
separate sets.

### Independent target and joint marks

Use the [R426 absolute cycles](../../../tests/ring_lag_arc_cycles.py)
and the [R427 bounded cells](../../../tests/ring_lag_plan_cycles.py).
They retain a bit for each **joint** mark assignment. R431
[enumerated the continuum](../r431/REPLAY.md#independent-proof-over-the-continuum)
at 217 center representatives, 106,025 category settings and
24,360,977 attainable circular blocks. Its full replay precedes
this calculation. The history changes only which edges are
allowed, leaving the record, mark forms and target tests
unchanged.

For a given target cut every true-offset cell at zero and the
shifted reading endpoints. Test the actual circular distance at
points and on open subcells. As m,p change, a subcell can
start or cease meeting the direction only when an edge reaches
one of its endpoints. Test point contacts separately. For
each explanation retain the assignment bits hitting an accepted
subcell. Intersect the two bit sets before decoding any geometry
or saved choice. Keep an impossible report distinct from a
possible report with no matching assignment.

Add these absolute cuts to the step cuts, preserving both
strict orders and equality within a gap. Cross all 231 R431
target grids with the 347 paired and 275 separate histories.
The checks cover 80,157 paired and 63,525 separate cases,
22,362,766 edge probes, 5,081,708 within the calibrated sets.
Of 312,299 resulting pieces, 204,589 admit the target.
For all 116,731 feasible cases check a single actual band
giving the full union and read back every step. Tight bounds
after joint calibration always preserved the union. They
added a local answer in 1,111 cases. Closing endpoints
changed 1,740 unions, including 1,264 previously impossible
targets. These are counts of exact checks, with no sampling
or probability interpretation.

Independently revisit all 106,025 R431 category settings with
one target each. Cycle through the full circle, singleton
blocks, a block across the wrap and directed subarcs. For
each construct a history containing the specified edge pair
using the seam, the smaller edge and a bracketed intermediate
step. Fit the history without supplying the edge pair. Test
the known pair as a member and read back all 318,075 steps
at the joint band. Of these settings 26,831 use exact
target readings and 7,183 have more possibilities than at
the original known pair. For all 28 geometry and count
decisions per setting, 1,401,948 were excluded and 1,566,752
were constructed. Read the absolute marks in both directions.
The explanations use different offsets in 47,079 constructions,
opposite signs in 40,211 and offsets more than h apart in
1,231.

### Order identities and certificates

Pin the edges for all 348 [R431 rows](../r431/minimum.csv)
and supply exact, consistent pairs at 0, m, p and h. Recover
all decisions, including 24 impossible reports. Then remove
the known edges and the history. Reproduce all 612 R431 tiles
over 231 distinct targets. R431 also retains the equal-edge
and advance controls. The uncertainty in the present study
concerns just the band for the **specified** target.

Starting from the 31,230 order IDs, the starts and movements
leave at most 66 positional orders on seven geometries. The
geometries are 22, 177, 481, 1425, 1577, 1893 and 2205.
Known horizontal alignment eliminates 481 and 1577. Requiring
the signed changes leaves the three Narrow orders. Check their
products against the common numerical assignments, including
the previously verified residuals. There are no surviving
identified originals after the movements test.

All 189 nonempty-domain direction profiles from R431 remain
available when edges are known. They comprise 68 negative,
102 unresolved and 19 positive profiles. Each consists of a
direction and four lists, any of which can be empty. Ignoring
the direction leaves 102 distinct patterns using 38 distinct
individual lists. The single-band result allows us to index
every feasible piece **and every feasible union** by this
same catalog. No larger catalog of combined lists is required.

Expand each of the 38 lists in all 88 scopes, crossing the
two problems, ten maps plus all maps, the two measurements and
the two horizontal assumptions. Verify every order independently.
A listed matching of size k uses distinct vertices on each
side. A listed cover of size k meets every edge and proves
that no larger matching is possible. Check both certificates
and also solve by enumeration within each map and sum. Of
3,344 groups, 909 allow a match, 2,131 separate and 304 lack
an eligible signed link. The empty lists and missing links
are treated separately. Check all 8,976 pattern minima and
the references from each of their four choices, then expand
to compare all 16,632 R431 map rows.

The [archive tests](../../../tests/test_ring_lag_steps_archive.py)
rebuild the step and target cuts for all 51 worked cases,
including the two strict orders inside a gap. Check each
reported projection, disjointness, coverage, every decision
and inclusion of the attainable union. Read back each step
and each use of each mark witness, both forward and reversed.
For paired steps 39 histories admit the requested target,
eight histories are impossible and four more admit no such
target. For separate steps the corresponding numbers are
43, five and three. Tight bounds with correct endpoints reproduce the paired
states. Closing them admits one more target.

The [reader check](../../../tests/ring_lag_steps_reader.py)
parses all four modes of 17,952 queries, the 51 cases with
each choice in all 88 scopes. Compare the printed pieces,
actual assignments, status, counts, disjoint maxima, IDs,
costs and unions against the verified regions and absolute
mark tests. Of 205,920 decision rows, 38,142 show a match,
128,258 separate, 16,640 lack a signed link and 22,880
reject the target. In addition 10,208 mode selections reject
the history itself. For the all-map selections read back
all 7,212 printed examples in both orientations, including
1,068 displayed signed products.

## Reading the tables

The [builder](../../../physics_first/ring_lag_steps_check.py)
uses the [fixed examples](../../../physics_first/ring_lag_steps_cases.py).
The 16 CSV files have **17,374 data rows**. Use exact fractions
for distances. Interval flags `left` and `right` are 1 for
included and 0 for excluded. Keep `minus` and `plus` as
nonnegative distances. Modes are `paired`, `separate`,
`bounds` and `closed`.

| File | Rows | How to read it |
|---|---:|---|
| [cases](cases.csv) | 51 | Target and number of pairs by scenario |
| [steps](steps.csv) | 76 | Bracket and both direction, reading and radius triples by scenario and pair |
| [windows](windows.csv) | 231 | Components for plus, minus and common magnitudes before direction tests. An absent side has no solution |
| [bands](bands.csv) | 181 | Allowed edge pairs by scenario, mode and band. Apply the relation as well as both axis intervals |
| [pieces](pieces.csv) | 424 | Disjoint refinement after the target, keyed by scenario, mode and piece. Each row gives the containing band, a sample (m,p), feasibility, profile, geometry lists and minimum costs |
| [summary](summary.csv) | 204 | One row per scenario and mode. State, joint point when possible, full union, least costs throughout and sets of costs on feasible pieces |
| [assignments](assignments.csv) | 414 | True step magnitudes, wrapped offsets and actual errors by scenario, mode, piece and pair, for paired and separate modes only |
| [offsets](offsets.csv) | 640 | Allowed true target offsets at the sample point, numbered by part |
| [results](results.csv) | 2,080 | One row per feasible sample and saved choice. Geometry and witness IDs correspond in order |
| [witnesses](witnesses.csv) | 203 | Distinct mark constructions with both shifts, phases, true lags, circular errors, marks and counts. See the [field definitions](../r431/REPLAY.md#reading-the-tables) |
| [profiles](profiles.csv) | 189 | R431 direction profile, shared pattern ID and nested lists of geometries |
| [by map](by_map.csv) | 8,976 | Each pattern and scope, matches / maximum disjoint, minimum and four group IDs |
| [groups](groups.csv) | 3,344 | Each list and scope, eligible totals, surviving order IDs, comparison totals, matching, cover, map count, status and example |
| [geometry](geometry.csv) | 7 | Drawings, alignment, order IDs, signed survivors and links |
| [circulation](circulation.csv) | 6 | Both signed changes at full precision by order, link and product |
| [known](known.csv) | 348 | R431 row number, grid, report, pinned edge distances, feasibility and decisions after four exact calibration pairs |

The pieces start at 1. **Piece 0** in the assignment, offset
and result tables is reserved for the joint point in the
summary. There are 359 feasible ordinary pieces and 161
feasible summaries. Each of those 520 points has four result
rows. The 5,883 witness uses include 2,061 with no counts,
1,732 with lower facing, 1,470 with the two selected counts
and 620 with all four. An empty geometry field on a feasible
row means no matching geometry for that choice. An impossible
row has no profile, minimum or witness. On summary and piece
rows, `hidden` and `known` are the overall costs for positions
and `signed` is for both signed changes as well, on pairs.
The 88-scope tables include the separate original problem.
Check the true step assignments only for the modes that
represent actual histories.

## Water and limits

For production compare the launch gap, tilt, circulation and
core profiles at the same age. The 9 mm modeled initial slowing
of 8.28 mm²/s still accompanies 0.50 mm²/s area growth. These
calibration examples add no release evidence. For measurement
check zero independently through the filled tank and keep both
actual endpoint positions, raw readings and directions on
approach from each side. A contradiction such as the two
opposite strict orders rejects a common stationary band only
under the supplied step, zero and reading assumptions. Repeat
over time and on reversal to check drift and approach. Verify
horizontal alignment and independent retracing separately.
No accuracy, probability or equipment tolerance is inferred.

Stop at this calibration comparison. No new sample, release,
design, placement search, retuning, added velocity error, noise
simulation, outline fit, evolution, 3D, pressure replay,
solver change or qualification, hardware, FEM or historical
allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops.

## Clean replay

Before new science verify 42,243 prior entries and the 29
separate R374 interruption hashes. Reproduce [R431](../r431/REPLAY.md#clean-replay)
from a fresh disk export including all 92 extended checks and
37 reader commands. To check R432 start with a fresh export
containing these results. Run each of the following **separately
and sequentially** from the repository root. The [driver](replay.sh)
uses the [shared setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON for the recorded
interpreters and SciPy if needed. Use disk scratch, one
numerical thread, 1,536 MiB address space and 420 s per command
and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r432/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r432/replay.sh maps
    timeout 420 bash docs/physics-first/r432/replay.sh traces
    timeout 420 bash docs/physics-first/r432/replay.sh comparisons
    timeout 420 bash docs/physics-first/r432/replay.sh response
    timeout 420 bash docs/physics-first/r432/replay.sh rounding
    timeout 420 bash docs/physics-first/r432/replay.sh recording
    timeout 420 bash docs/physics-first/r432/replay.sh starts
    timeout 420 bash docs/physics-first/r432/replay.sh intervals
    timeout 420 bash docs/physics-first/r432/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r432/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r432/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r432/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r432/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r432/replay.sh lag_band
    timeout 420 bash docs/physics-first/r432/replay.sh lag_report
    timeout 420 bash docs/physics-first/r432/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r432/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r432/replay.sh tests

Require 42,243 prior entries, 29 interruption hashes, 1,381
inputs and 34 result hashes before and after each phase.
Keep all 2,458 prerequisite tests, 533 earlier products,
the 13 direct R375 and R376 tables and the R405 primal and
dual audit. The 16 tables and [figure](lag_steps.png) bring
the total to 550 products. Repeat the prerequisites and add
the 65 new tests for 2,523 targeted tests. Use groups of
2,056, 46, 54, 55, 52, 60, 64, 71 and 65 in separate processes
to release their caches.

Run the following 14 extended checks separately in sequence
with the numerical Python and standard library. Use the same
disk and thread settings with `ulimit -v 1572864`. Numbered
parts use the zero-based enumeration index modulo the number
of parts in that family. Sum each key over its parts to obtain
the [recorded counters](resources.txt).

    timeout 420 python -BS -m tests.check_ring_lag_steps ranks
    timeout 420 python -BS -m tests.check_ring_lag_steps algebra
    timeout 420 python -BS -m tests.check_ring_lag_steps history
    timeout 420 python -BS -m tests.check_ring_lag_steps grids0
    timeout 420 python -BS -m tests.check_ring_lag_steps grids1
    timeout 420 python -BS -m tests.check_ring_lag_steps grids2
    timeout 420 python -BS -m tests.check_ring_lag_steps marks0
    timeout 420 python -BS -m tests.check_ring_lag_steps marks1
    timeout 420 python -BS -m tests.check_ring_lag_steps marks2
    timeout 420 python -BS -m tests.check_ring_lag_steps marks3
    timeout 420 python -BS -m tests.check_ring_lag_steps marks4
    timeout 420 python -BS -m tests.check_ring_lag_steps marks5
    timeout 420 python -BS -m tests.check_ring_lag_steps marks6
    timeout 420 python -BS -m tests.check_ring_lag_steps reader

Repeat all 50 [reader commands](#reader) under the same limits.
For the transcript digest, in document order prepend to **each**
raw standard output a UTF-8 line with the literal dollar sign,
one space, the unindented command exactly as printed including
quotes, and LF. Concatenate without extra separators and take
SHA-256. This is also the framing for the 37 R431 commands.
The verification record gives the digest of standard output
alone as a second check.
