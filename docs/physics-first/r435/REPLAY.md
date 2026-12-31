# A bound on how far the zero can move between checks

[Report](../RING_LAG_SEQUENCE.md) · [Figure](lag_sequence.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

**Scientific R435.** We have the same five calibration checks,
including a reference at each end. Is it safe to put the most
informative check in the middle? In [one modeled record](#five-checks-in-two-orders)
the answer changes from one reference count to four. Every
position, direction, reading and error allowance stays the same.
Only the order changes.

* [Which record?](#what-the-record-contains) Keep one band
  and distinguish the zero on the displacement scale from
  the references for phase and direction.
* [Exact rule](#the-exact-sequence-test) gives the first
  allowed change for each match, including whether equality
  works. [Which shortcuts survive?](#which-shortcuts-survive)
  distinguishes a union of possible matches from a list that
  can occur at one setting.
* [Narrow A and B](#both-original-records), [a case with no
  positive margin](#the-narrow-b-corner) and [20 or 26 at
  once](#twenty-or-twenty-six) have different answers.
* [Reader](#reader) accepts named examples or raw observations.
  [Tables](#reading-the-tables), [independent checks](#independent-checks)
  and [clean replay](#clean-replay) give the evidence.

## Fixed comparison

The [reconstruction](../../../physics_first/ring_lag_sequence_inputs.py)
checks 1,490 inputs and reproduces all 18 tables and 50,137
rows of [R434](../r434/REPLAY.md) field by field. Keep the
[ten modeled velocity maps](../r379/REPLAY.md#recover-the-measurement-first)
at a 9 mm gap. Preserve the placements, averaging widths,
point repeats, five positions per outline, both origins,
0.500 mm pitch and correction, traversals, support, decisions
and numerical allowances.

Keep the two [comparisons within a map](../r395/REPLAY.md#two-disjoint-groups-at-a-time).

| Problem | What could give the same saved fields? | Orders kept |
|---|---|---:|
| Pairs | An incompatible pair of tracings and an accurate pair | 14,925 comparisons in two relative orders |
| Identified original | A miss and a moved pass with drawing 0 first | 1,380 comparisons |

Both estimates in an accurate pair lie within 1% of the
modeled slowing of initial spreading. In an incompatible
pair no single slowing is within 1% of both estimates, even
allowing for the numerical uncertainty. Keep the 146
incompatible and 1,023 accurate pairs, excluding the other
1,831. Reversing an order exchanges the two ends on both
sides together. Negate the four movements and both signed
changes in circulation, keeping the reference counts. For
the identified originals keep the 100 misses and 138 moved
passes, excluding two open readings and ten unchanged originals.

Preserve all 31,230 [order identities](../r405/orders.csv),
[common numerical assignments](../r397/REPLAY.md), [joint
products, residuals and exclusions](../r398/REPLAY.md).
The signed test leaves 377 eligible orders for pairs and
49 for originals before applying the positional constraints.
Both starting heights and the movements leave 66 positional
orders in [seven geometries](../r432/geometry.csv) for pairs
and none for originals. With both signed changes, just
three of those 66 remain. All have geometry 1425 and both
horizontal assumptions agree.

| Narrow map width (mm) | Order | [Signed link](../r432/circulation.csv) | Products |
|---:|---:|---:|---|
| 0 | 13285 | 76 | 1/1 and 1/2 |
| 0.1875 | 16435 | 76 | 1/1 and 1/2 |
| 0.5 | 19375 | 69 | 1/1 and 1/2 |

These orders are disjoint. A missing signed link is a
separate status. It does not certify a separation by the
saved positions or counts.

## What the record contains

Keep the [R434 definitions](../r434/REPLAY.md#what-the-record-contains).
Lengths are in µm except where specified. On the vertical grid

    δ = 0.8          h = δ/2 = 0.4           g = 0
    mark(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u)      distance(t,r) = |wrap(t−r)|.

The facing and far phases are u and v. Use ties up,
reuse and one stationary grid in each explanation. Each
can have its own s in the same closed interval [a,b] inside
[−h,h]. Both centers in that explanation are at −s. Preserve
the two different shift endpoints −h and h. A horizontal
phase serves both sides of each explanation. Known alignment
shares it between explanations too. Hidden alignment allows
them to differ.

Both starting heights relative to the reference marks and
the four signed movements are always present. The order is
facing horizontal, facing vertical, far horizontal, far
vertical for the movements. Each side has reference marks
at −1−s, −s and 1−s. The counts are the two differences of
their grid indices.

| Choice | Extra counts kept | Cost |
|---|---|---:|
| `none` | No reference counts | 0 |
| `lower` | Lower facing | 1 |
| `two` | Lower facing and upper far | 2 |
| `all` | Lower and upper on both sides | 4 |

Use only the fields actually saved. In the combined
measurement also require the two signed circulation changes.
The column for a larger choice describes what that recording
would have permitted.

### One target and one direction band

The target supplies the true bound ν, direction, circular
reading ℓ and closed error radius η. Take −h ≤ ℓ < h and
0 ≤ ν,η ≤ h. Each explanation must satisfy all three
tests at **the same** true offset λ in that explanation.

    |λ| ≤ ν          distance(λ,ℓ) ≤ η
    N   negative     λ < −m
    U   unresolved   −m ≤ λ ≤ p
    P   positive     p < λ

The explanations can use different offsets. One pair of
edge distances m,p in [0,h] applies to all observations
and the target. Supplied edges are additional constraints.
A setting means one band and one admissible sequence of
zero positions. At a given setting every match can use
its own pair of explanations.

### Ordered positions on a separate scale

Keep the finite list of observations in acquisition order.
Fix the radius ρ and mismatch cap κ in [0,h]. At observation
i let zᵢ be the coordinate of the physical zero on the
linear scale used to measure both displacements. The two
directions and circular readings still use the fixed
reference above. Moving zᵢ never translates the grid or
changes the target.

Suppress i within one pair. The observations specify
closed intervals for the two actual endpoints and a
common closed bracket [l,uₛ] for the magnitudes.

    A ≤ r₊ ≤ B              C ≤ r₋ ≤ D
    x = r₊ − z              y = z − r₋
    0 ≤ l ≤ x,y ≤ uₛ ≤ h    |x−y| ≤ κ
    distance(+x,ℓ₊) ≤ η₊    distance(−y,ℓ₋) ≤ η₋

Test both directions at wrap(+x) and wrap(−y). The
magnitudes and the raw coordinates use the linear scale.
Each occurrence of a pair has its own endpoints. Even an
identical repeat occupies a place in the sequence.

There is just one varying bound for each comparison.

    −ρ ≤ zᵢ ≤ ρ                at every observation
    |zᵢ₊₁ − zᵢ| ≤ Δ             at every transition
    0 ≤ Δ ≤ 2ρ

Δ limits the change per transition. It makes no assumption
about the sign of the change or the elapsed time. We fit
no drift, rate, bias or approach effect.

* At Δ = 0 all zᵢ are the same. At 2ρ any two points of
  [−ρ,ρ] can be consecutive. These recover the [two R434
  models](../r434/REPLAY.md#raw-positions-on-a-linear-scale)
  including the shared band. At ρ = 0 there is only Δ = 0.
* With no observations every allowed band fits the history.
  With one observation the choice of Δ has no effect.
  At κ = 0 the two magnitudes must agree. At κ = h their
  individual brackets already imply the mismatch bound.
* Intervals [−h,2h] and [−2h,h] on the two endpoints
  allow r₊ = z+x and r₋ = z−y for all admissible z,x,y.
  If all positions are unrestricted, any R433 fit lifts
  to an all-zero sequence. This recovers the [301 earlier
  cases](unrestricted.csv) for every change bound.
* Reversing the whole history reverses each feasible
  sequence and its assignments. The absolute changes are
  the same in reverse order. This bijection preserves the
  feasible bands, the target, all order lists and all
  thresholds. Reordering arbitrary observations preserves
  feasibility at 0 and 2ρ but can change it in between.
  Reversing a calibration history is distinct from reversing
  the order of a pair of tracings.

## The exact sequence test

### At known edges

For each observation intersect its bracket with the two
reading and direction tests separately. Split at wrap
contacts and keep every open end and isolated point. Zero
is unresolved. Both half steps give −h. In particular a
forward half step tests m even if the ordinary forward
steps test p.

Let X,Y be one pair of resulting magnitude intervals
and use + for interval addition. Trim them for mismatch.

    X′ = X ∩ (Y + [−κ,κ])        Y′ = Y ∩ (X + [−κ,κ])

Discard an empty pair. With x₀,x₁ and y₀,y₁ the ends of
X′ and Y′, respectively, its allowed z form

    [A−x₁, B−x₀] ∩ [C+y₀, D+y₁]
    ∩ [(A+C−κ)/2, (B+D+κ)/2] ∩ [−ρ,ρ].

In the first line use the inclusion flag of the magnitude
endpoint in each expression. The intervals in the second
line are closed. This follows by comparing the lower and
upper bounds of X′ ∩ [A−z,B−z] and Y′ ∩ [z−D,z−C] with
the mismatch allowance. The [single-pair proof](../r434/REPLAY.md#a-direct-check-at-a-known-band)
applies separately at each check. Take the union across
component pairs to obtain Sᵢ. Keep gaps.

At a given Δ propagate the set of all possible **last**
coordinates of each prefix.

    F₁ = S₁
    Fᵢ₊₁ = Sᵢ₊₁ ∩ (Fᵢ + [−Δ,Δ])

Every point retained has a predecessor in Fᵢ, and every
valid extension is retained. A nonempty final set is
therefore necessary and sufficient. Choose a point in it.
Work backwards, intersecting each preceding Fᵢ with
[zᵢ₊₁−Δ,zᵢ₊₁+Δ]. This gives one actual sequence. Choosing
a position independently from each Fᵢ can break a transition.

**First allowed change at fixed m,p.** Pick one component
Iᵢ with endpoints Lᵢ,Uᵢ from each Sᵢ. All ordered pairs of
indices, including distant ones, must pass

    Lᵢ − Uⱼ ≤ |i−j| Δ.

Require strict inequality when the left end of Iᵢ or the
right end of Iⱼ is open. The i = j tests ensure each
interval itself is nonempty. Necessity follows by adding
the intervening change limits. For sufficiency first use
closed intervals. The sequence

    zⱼ = maxᵢ (Lᵢ − |i−j| Δ)

is in every required interval at its index. Each term
changes by at most Δ in one transition, so their maximum
does too. For open ends at a feasible Δ, move each open
bound inward by a sufficiently small positive amount.
The finitely many affected comparisons all have strict
slack, so they still pass. Use the closed construction
on these smaller intervals. This proves sufficiency also
at a touching limit.

Take the largest requirement over i,j and zero, keeping
strictness at a tie, then the earliest result over component
choices, preferring inclusion at a tie. Drop requirements
above 2ρ or strict at 2ρ. This [independent calculation](../../../tests/test_ring_lag_sequence_archive.py)
does not require a scan in Δ. A component at a middle
check must be the same for all its comparisons.

### Unknown edges and all changes at once

The [main calculation](../../../physics_first/ring_lag_sequence.py)
works with m,p and the current z. It keeps Δ symbolic.
First use the [single-observation inequalities](../../../physics_first/ring_lag_zero.py).
For x below h, a forward P requires p < x and U requires
x ≤ p. At x = h, N requires m < h and U requires m = h.
For y up to and including h a backward N requires m < y
and U requires y ≤ m. Exclude the other signs. Within each
reading component add the magnitude bounds and

    A ≤ x+z ≤ B         C ≤ z−y ≤ D
    x−y ≤ κ             y−x ≤ κ.

Eliminate x,y by comparing every lower bound on each
eliminated variable with every upper bound. Retain the
rows that omit it. A comparison is strict if either
input is strict. This is exact over the reals because
those comparisons are precisely what makes the interval
of allowable values nonempty. The result for one
observation is a union of conjunctions in m,p,z.

The [ordered elimination](../../../physics_first/ring_lag_sequence_constraints.py)
uses rows of the form

    vᵢ + vⱼ ≤ c + d Δ       or       vᵢ + vⱼ < c + d Δ
    v₀ = 0    v₋ᵢ = −vᵢ    v₁ = m    v₂ = p    v₃ = z    d ≥ 0.

All coefficients are rational. Opposite terms cancel.
For equal terms divide both sides by two. When the left
side vanishes, keep any remaining condition on Δ. For
example, 0 < Δ rules out a stationary zero. For a fixed
left side and slope keep the smallest intercept and the
stricter flag there. A smaller slope with a smaller
intercept dominates for all Δ ≥ 0. At equal intercepts a
strict row with a larger slope can still matter at zero.

1. Start with 0 ≤ m,p ≤ h or the supplied distances.
   Intersect the first observation and −ρ ≤ z ≤ ρ.
2. In each prefix component, at fixed m,p,Δ the current
   z lies in a single interval. **Preserve the condition
   that this interval exists.** Eliminate z to get that
   condition. For every old row involving z, increase
   its slope d by one, using the next z in place of the
   previous one. This expands both ends by Δ with their
   original flags. Intersect the existence condition,
   expanded rows, new observation and radius bound.
   An empty prefix cannot be repaired by expanding it.
3. Repeat for each occurrence. Eliminate the last z.
   The resulting union in m,p,Δ is in [constraints.csv](constraints.csv).
   Set Δ to a specified value to obtain the feasible
   bands. For a first threshold add the required edge
   tests and eliminate m and p as well.

The induction is the [fixed-edge recurrence](#at-known-edges)
applied within each component at every m,p,Δ. No pairing
of unrelated bands occurs. At each step duplicates,
literal subsets of another solution set and components
already impossible at 2ρ can be discarded. The last test
works because every d is nonnegative. For a finite history
the calculation is finite. The number of alternatives can
grow with the number of split readings.

### Recover the positions and the actual steps

For each reachable rectangle in the edge plane, intersect
it with a feasible component. Choose m in the projection,
then p in the **section at that m**. Two independently
chosen midpoints can fail. Use the backwards construction
at those edges, preferring zero when available and otherwise
using an interval midpoint. At each z pick x in the allowed
forward interval within κ of some allowed y, then choose
that y. Rebuild both endpoints, check the two displacements,
directions, errors, bracket and mismatch, and check every
signed transition. The [assignment routine](../../../physics_first/ring_lag_zero.py)
uses the same edges throughout. A proposed sequence can
also be passed to `Calibration.realize` with `zeros=`.

For all possible values of a particular zᵢ, sweep forward
and backwards, retaining m,p,zᵢ at the join. Intersect the
two unions there, with any required edge rectangle, then
project onto zᵢ. Both halves include observation i. Agreement
on m,p,zᵢ suffices to concatenate them since either valid
endpoint assignment at the join can be used. The [position
sets](positions.csv) are exact **individual** projections
of full solutions. They are useful exclusions. They cannot
be multiplied to make a set of sequences.

## When each answer becomes possible

For this one target, the [R431 inverse](../r431/REPLAY.md)
partitions the entire edge square into disjoint rectangles
called tiles. Each tile has a fixed target status and four
fixed sets of matching geometries. Keep even the tiles
where the target is impossible. They can still admit the
calibration history.

The [audit](../../../physics_first/ring_lag_sequence_audit.py)
adds a tile's four edge bounds with their own contact
flags. After projecting a component down to Δ, any false
constant makes it impossible. Each nonconstant row
requires Δ ≥ −c/d or Δ > −c/d. Take the maximum with
zero, using strictness if any maximizing row is strict.
Check 2ρ, then take the minimum over components, including
the limit if any minimizing component includes it.

A reachable tile remains reachable at every larger allowed
Δ. The original assignment still works. Get each event
by taking the earliest entry into a suitable tile.

| Question | Eligible tiles |
|---|---|
| Does the history fit? | Any tile |
| Can the target report occur? | Any tile with a feasible target |
| Could a given order match? | A tile containing its geometry in the chosen column, subject to the requested selection and signed link |
| Can several orders match at one setting? | A single tile containing every required geometry in its respective column |

An empty set of alternatives gives `never`. Sort the
events by value with included events ahead of strict
events at the same value. An included event applies at
that point, a strict one only afterwards. This keeps
singleton intervals, including 0 and 2ρ. The [intervals](ranges.csv)
are maximal for a constant set of reachable tiles. The
numbers in a witness can vary within an interval.

At each Δ first distinguish an impossible history from a
possible history with an impossible target. Then check
eligibility. With no signed link, report that fact. For
an eligible selection with a feasible target, a saved
choice separates precisely when no feasible tile has a
matching order. A possible match can hold at some or all
settings. The **least** sufficient choice is the first
empty column among 0, 1, 2 and 4, or `fail` when even
four counts can match.

## Which shortcuts survive?

### One setting and the union

Fix an admissible sequence of positions. The calibrated
bands at that sequence are closed under coordinatewise
maximum. Take two fits, keep the larger m and p and take
the larger x and y separately at each observation. Each
chosen magnitude retains its bracket, raw endpoint interval
and reading because its z is unchanged. The mismatch bound
survives in both directions since

    max(x₁,x₂) ≤ max(y₁,y₂) + κ.

An unresolved ordinary magnitude remains within its new
edge. A resolved magnitude still beats that edge since
it is at least as large as the one that beat the larger
edge. If the forward maximum is h and the answer U, one
fit already required m = h. With a forward N, both fits
required the half step and m < h. Supplied edges also
survive. No transition has changed.

* At an unresolved target, increasing the edges can only
  add true offsets. At a **fixed sequence**, take one
  actual witness per possible match, across all four
  choices. Their coordinatewise maximum realizes every
  list together. For a feasible target with no matches
  keep any target witness.
* At a **resolved target**, even over different sequences,
  take the witness with the smallest relevant edge among
  this finite set. Its actual band and sequence attain
  every list. For an unresolved target with offsets on
  only one side, the largest relevant edge among actual
  witnesses suffices.
* For a general unresolved target, assign to each match
  the set of **whole sequences** on which some calibrated
  band realizes it. All the matches can occur together
  precisely when these sets have a common sequence. Fix
  it and apply the maximum construction. For an empty
  collection require target feasibility. In practice
  checking the local lists in each reachable tile gives
  this test directly. A common value of one coordinate
  alone does not establish a common sequence.

These arguments take maxima over finitely many actual
witnesses. They never require an open supremum to be
attained. A feasible finite history alone still allows
both edges to be positive. If an edge is zero, raise it
slightly below the smallest magnitude resolved against
it, or to h/2 if no step resolved against it. Keep all
positions and endpoints. This claim excludes externally
specified edges and concerns the history alone.

**The largest local cost always gives the least choice
sufficient throughout.** At each setting the choices
admitting any match form an initial segment of the four
nested choices. The union of such segments is the longest
of them, attained at an actual setting. Order identities
need not coincide for this result. For the signed
comparisons here all surviving orders have just one
geometry. A setting giving its last possible match gives
all four signed lists together.

### Two interval controls

Fit the ordered history **first** at the specified Δ.
`tight` takes the smallest individual intervals containing
the feasible m and p with exact attainment flags and
allows their Cartesian product. `closed` also includes
the two ends of each interval. An empty fit stays empty.
These are comparisons. Neither control supplies physical
positions for a newly added band.

* With a fixed sequence the tight intervals preserve the
  unions and least choice. For an unresolved target, two
  actual fits can reach or exceed the two proposed edges
  individually. Their maximum is an actual fit. The
  product may still add local answers.
* Over varying sequences, a resolved report preserves
  feasibility and the four unions under **both** controls.
  Each additional match at a closed minimum uses offsets
  strictly past that edge. A nearby feasible edge retains
  both offsets, including their readings. The argument
  with one offset gives target feasibility.
* For an unresolved report, tight intervals still preserve
  target feasibility. Any one true offset tests at most
  one edge. An actual setting can reach or exceed that
  edge. Two explanations can require offsets on opposite
  sides, so new matches and a larger minimum are possible.
  In [Narrow B](#the-narrow-b-corner) even tight intervals
  turn a cost of one into four. In [another example](#twenty-or-twenty-six)
  the whole union stays the same while the attainable
  maximum increases.
* Closing the intervals can even change target feasibility.
  In `missing-edge` an exact P,N magnitude 0.10 forces
  p < 0.10. The unresolved target needs p ≥ 0.10 or
  m ≥ 0.20. The same pair forces m < 0.10. Only the
  closed control can admit the positive point.

For an exact control threshold, test each side of the
tile separately against the true calibrated set. An
interval hull meets a tile interval exactly when its
values can pass the lower and upper tests separately,
with the tile's own endpoint flags. Take the latest of
the four first events. Different tests can use different
calibrations here.

For the closed control weaken the strict rows of a
component only where the original component is nonempty.
A segment from a relaxed point toward a true point
immediately meets every strict condition. Boundedness
makes the projection of the resulting closed region
closed. Keep the tile side's own strictness. For each
component take the later of its original onset and its
relaxed side-test onset. Only then take the earliest
alternative for that side. This avoids creating a branch
at a Δ where its actual fit is empty.

## Both original records

Keep the [original Narrow readings](../r433/REPLAY.md#worked-narrow-records),
the starting heights and movements and **both signed
changes in circulation**. The following answers apply
with either horizontal alignment.

| Record | s interval | ν | Direction | ℓ | η |
|---|---|---:|---|---:|---:|
| A | [−0.35,−0.25] | 0.25 | N | −0.175 | 0.0255 |
| B | [−0.001,0.001] | 0.20 | U | +0.35 | 0.25 |

For [A](../r431/REPLAY.md#the-negative-edge-in-example-a)
even four counts can match when m < 0.15. Two suffice for
0.15 ≤ m < 0.2005. The target is impossible at or above
0.2005. For [B](#the-narrow-b-corner) both m ≥ 0.20 and
p ≥ 0.10 are needed to match with one or two counts.

Set κ = 0.06 and ρ = 0.03. One informative pair has
exact raw endpoints. The other type of pair has known
magnitudes e, exact readings +e and −e and the specified
directions. Its raw intervals can pin z, bound it, or
leave it unrestricted.

| Record | Informative endpoints | Bracket | Forward | Backward | Other checks |
|---|---|---|---|---|---|
| A | (+0.17,−0.17) | [0.10,0.20] | U +0.175 ± 0.025 | U −0.15 ± 0.05 | e = 0.20, P,N |
| B | (+0.18,−0.18) | [0.15,0.25] | P +0.175 ± 0.025 | N −0.20 ± 0.05 | e = 0.10, U,U |

In A the informative pair requires x = 0.17−z ≤ p
and y = 0.17+z ≤ m. The other checks force m,p < 0.20.
Together the readings, brackets, cap and directions give
−0.03 < z ≤ 0.02 at the informative pair. An extra
four-count match is possible exactly when a feasible
sequence can put this z **below −0.02**. At equality the
least m is 0.15.

In B the informative pair requires p < 0.18−z and
m < 0.18+z. Other checks force m,p ≥ 0.10. Here the
informative z can be in [−0.02,0.03]. The positive part
of the target is always available. The negative point
requires z **above +0.02**. Equality would require
m ≥ 0.20 and m < 0.20 at once.

In `A-pin` and `B-pin` the other pair has r₊ in
[e−0.02,e+0.02] and r₋ in [−e−0.02,−e+0.02]. It
enforces |z| ≤ 0.02 at its own check. At Δ = 0 this
protects A with two counts and B with one. For every
positive Δ we can put that zero at the relevant end
and the informative zero just beyond it. Even four
can match in A and four are needed in B. With the
other check widened to ±0.03 (`A-open`, `B-open`) the
same adverse answers already hold at Δ = 0.

### Five checks in two orders

Keep the same informative pair, two checks fixing z = 0
and two with unrestricted positions. The last four have
the exact e and directions above. Place the two fixed
checks first and last. Let the informative one occur at
index j, counting from 1. Its distance to the nearer
fixed check is n = min(j−1,5−j) transitions.

If the two end checks instead allow |z| ≤ w, the largest
excursion allowed by the end checks and the transition
bounds at j is

    Mⱼ = min(ρ, w + n Δ).

Both directions of travel give the bound. Any desired
position of magnitude at most Mⱼ can be joined to a
nearest point of [−w,w] at each end by linear interpolation.
The other two checks impose no further position conditions.
Intersect [−Mⱼ,Mⱼ] with the informative pair's own
conditions above. An adverse match exists exactly when
Mⱼ > 0.02. The strict inequality matters on both sides.

| Histories | j | w | Smaller choice works for | Above that range |
|---|---:|---:|---|---|
| `A-near`, `B-near` | 2 | 0 | Δ ≤ 0.02 | A fails, B needs four |
| `A-middle`, `B-middle` | 3 | 0 | Δ ≤ 0.01 | A fails, B needs four |
| `A-far`, `B-far` | 4 | 0 | Δ ≤ 0.02 | A fails, B needs four |
| `A-interval-ends`, `B-interval-ends` | 3 | 0.01 | Δ ≤ 0.005 | A fails, B needs four |

The smaller choices are two in A and one in B. The
domain ends at Δ = 0.06. Moving the informative check
from second to fourth is a full reversal. Moving it to
third changes the answer for **0.01 < Δ ≤ 0.02**.

At Δ = 0.015 the [figure](lag_sequence.png) shows the
highest possible z at every check in B. The sequence
(0, 0.015, 0.030, 0.015, 0) works for both orders.
Use m = 0.15, p = 0.10 for the near test, and m = 0.20,
p = 0.10 for the middle one. In the latter the informative
steps are 0.15 and 0.21. They meet κ exactly. The [figure
code](../../../physics_first/plot_ring_lag_sequence.py)
checks the full sequence as well as the maxima.

As a check on [individual ranges](positions.csv), consider
a one-count match in `B-middle` at that Δ. The middle
coordinate must lie in (0.02,0.03] and each neighbor
in (0.005,0.015]. The sequence (0, 0.01, 0.03, 0.015, 0)
uses only listed values. It fails because the second
change is 0.02.

With a pin at the start alone, the number of transitions
still matters. In `B-once` one unrestricted check comes
between the pin and the informative pair, giving two
transitions. In `B-twice` it occurs twice, giving three.
The last Δ at which one count suffices is 0.02/2 = 0.01
and 0.02/3 = **1/150** respectively. Collapsing repeats
can give the wrong result.

### Follow one match from the raw record

Use sample 4 at Δ = 0.015 in [summary.csv](summary.csv).

* In `B-near` only tile 2 fits. The archived example has
  m = p = 0.1475 with all zᵢ zero. [Witness 297](witnesses.csv)
  for geometry 1425 uses both offsets 0.12375, starts
  (−1,0) and movements (0,2,0,−1). Lower facing reads
  1 against 2. The full tile test excludes **every**
  signed match with that count saved.
* In `B-middle` tile 4 is also possible. Its [band](pieces.csv)
  is m = 0.205, p = 0.1275. The [zeros](assignments.csv)
  are (0, 0.013125, 0.02625, 0.0125, 0). The middle
  magnitudes are 0.15375 and 0.20625. The other
  magnitudes are 0.10. For `two`, [witness 40](witnesses.csv)
  uses offsets 0.11375 and −0.20, errors 0.23625 and
  0.25, shifts +0.0005 and −0.0005, starts (−1,0) and
  movements (0,2,0,−2). Counts (2,1,2,1) and (2,1,1,1)
  both save (2,1). Lower far distinguishes them.
* In `A-middle` tile 1 has m = 0.145, p = 0.1975.
  The mirror sequence with middle z = −0.02625 puts
  the two magnitudes at 0.19625 and 0.14375.
  [Witness 18](witnesses.csv) uses −0.14975 and
  −0.20025, each 0.02525 from the reported value.
  Both give starts (−1,0), movements (0,2,0,−1)
  and four ones. Even the full record can match.

For positions alone with hidden horizontal alignment,
`B-near` needs two counts at this Δ and `B-middle` can
match with all four. The signed choices rely on having
saved both signed changes.

## The Narrow B corner

Retain the B target and both signed changes. Before the
direction test the allowed true offsets are

    {−0.20} ∪ [0.10,0.20].

The isolated point is 0.35 + 0.25 − 0.80. It survives
the closed error and true bound exactly. The [four tiles](tiles.csv)
for the unresolved target are as follows.

| Tile | Negative edge | Positive edge | Target portion | Signed minimum |
|---:|---|---|---|---|
| 1 | m < 0.20 | p < 0.10 | Empty | Impossible target |
| 2 | m < 0.20 | p ≥ 0.10 | Positive only | 1 |
| 3 | m ≥ 0.20 | p < 0.10 | Negative point only | 0 |
| 4 | m ≥ 0.20 | p ≥ 0.10 | Both | 4 |

Use the two pairs of [R434](../r434/REPLAY.md#one-count-or-four)
in `B-shared`. Take ρ = 0.02. The bracket [0,h] and
readings 0 ± h leave only the direction tests. Start
with κ = 0.

| Check | Directions | r₊ | r₋ | Equal magnitudes |
|---:|---|---|---|---|
| 1 | P,U | 0.11 | [−0.15,−0.07] | 0.11−z₁ |
| 2 | P,N | [0.15,0.23] | −0.19 | 0.19+z₂ |

The directions give p < 0.11−z₁ ≤ m < 0.19+z₂.
For **any κ**, both strict comparisons still follow
from the two exact endpoints. In particular

    m+p < 0.30 + z₂−z₁ ≤ 0.30 + Δ.

At Δ = 0 this rules out tile 4. Tile 2 works with
both zeros at 0, m = 0.11 and p = 0.10. One count
suffices. Tile 3 is possible too, for instance with
both zeros at 0.02, m = 0.20 and p = 0.08. The tight
individual edge intervals therefore admit the corner
(0.20,0.10) already at zero change. That would incorrectly
require four counts.

For a match in tile 4 we need z₁ < 0.01 < z₂. Any
positive Δ suffices at ρ = 0.02. Use

    e = min(Δ/2, 0.01)          z₁ = 0.01−e     z₂ = 0.01+e
    m = 0.20     p = 0.10       x₁ = y₁ = 0.10+e
                                 x₂ = y₂ = 0.20+e.

This also proves the result with any larger cap, including
κ = h in `B-relaxed`. Reverse the sequence for `B-reversed`
or alternate the same two zeros for `B-repeat`. For a
different fixed ρ > 0.01 also limit e by ρ−0.01. At
ρ ≤ 0.01 the required z₂ is impossible at any Δ, as
in `B-shared-limit` and `pinned-zero`.

**A positive margin.** In `B-margin` change the first
forward endpoint to 0.10 and the other interval of
that pair to [−0.14,−0.06]. Now z₁ < 0 and z₂ > 0.01
are both necessary. Above Δ = 0.01 take
e = min((Δ−0.01)/2, 0.01) and z₁ = −e, z₂ = 0.01+e.
The same magnitudes work. One count suffices through
0.01 inclusive. A single P,N pair in `B-sum` instead
has exact endpoints ±0.15. The strict sum m+p < 0.30
persists throughout, even at 2ρ.

## Twenty or twenty-six

Use `four-counts`, with positions alone, hidden horizontal
alignment and all four counts. This is [target 140](../r431/edges.csv),
s in [0.05,0.225], ν = 0.20, U, ℓ = −0.3125, η = 0.2875.
Before direction, λ lies in [−0.20,−0.025] ∪ {+0.20}.
Keep κ = 0, ρ = 0.02 and the same broad bracket and
readings as in `B-shared`.

| Check | Directions | r₊ | r₋ | Equal magnitudes |
|---:|---|---|---|---|
| 1 | U,N | [0,0.08] | −0.04 | 0.04+z₁ |
| 2 | P,N | 0.21 | [−0.25,−0.17] | 0.21−z₂ |

The complete direction test is m < 0.04+z₁ ≤ p < 0.21−z₂.
The six [tiles](tiles.csv) leave three geometries at `all`.

| Geometry | Needs | Possible common z at Δ = 0 | Disjoint orders |
|---:|---|---|---:|
| 177 | m ≥ 0.025 and p ≥ 0.20 | (−0.015,0.01) | 6 |
| 481 | m ≥ 0.025 | (−0.015,0.02] | 10 |
| 1577 | m > 0.05 | (0.01,0.02] | 10 |

The first and last groups require z₂ < 0.01 and z₁ > 0.01,
respectively. At Δ = 0 no one setting can attain both.
All 26 orders occur in the union. The most at once is
20, attained by the last two groups. For every positive
Δ through 0.04 use

    e = min(Δ/2, 0.01)       z₁ = 0.01+e     z₂ = 0.01−e
    m = 0.05+e/2             p = 0.20.

This fits tile 6 and realizes **all 26 together**. In fact
the unions for all four choices stay unchanged. Read
[scope 41](scopes.csv) in [by_map.csv](by_map.csv), in
the order none, lower, two, all.

| Δ | Orders in union | Disjoint in union | Most disjoint at one setting | All lists at once | All actual maxima at once |
|---|---|---|---|---|---|
| 0 | 56, 46, 46, 26 | 30, 30, 30, 26 | 30, 30, 30, 20 | No | Tile 5 |
| (0,0.04] | 56, 46, 46, 26 | 30, 30, 30, 26 | 30, 30, 30, 26 | Tile 6 | Tile 6 |

With the horizontal alignment known only the six orders
of geometry 177 can match at `all`. With the signed changes
there are no four-count matches for either alignment. Two
counts can still match. With ρ reduced to 0.01 in
`four-counts-limit`, geometry 1577 is impossible at every
Δ, leaving 16 attainable together in the positional case
with hidden alignment.

### Check the settings

At Δ = 0, [sample 1](pieces.csv) in `four-counts` gives
tile 4 with m = 0.0375, p = 0.20625 and both zeros 0.
[Witnesses](witnesses.csv) 122 and 116 give 177 and
481. Tile 5 has m = 0.055, p = 0.125 and both zeros
0.0175. Witnesses 128 and 129 give 481 and 1577.

At Δ = 0.01, sample 4 adds tile 6 with m = 0.055,
p = 0.2025 and zeros 1/64 and 1/160. The signed change
is −3/320. The [assignments](assignments.csv) have equal
magnitudes 89/1600 at check 1 and 163/800 at check 2.
The [three witnesses](results.csv) 152, 128 and 129 use
offset pairs (0.20,−0.04), (−0.04,−0.04) and
(−0.0525,−0.0525). Each agrees on its own four counts.

Two controls show why a positive allowance need not be
enough.

* In `four-margin` the second pair has r₊ = 0.20 and
  r₋ in [−0.24,−0.16]. Now z₁ > 0.01 and z₂ < 0
  are necessary for the full list. Above Δ = 0.01
  take e = min((Δ−0.01)/2, 0.01), z₁ = 0.01+e,
  z₂ = −e and the same m,p formula. At equality the
  maximum is still 20.
* In `four-sum` a single P,N pair with exact endpoints
  ±0.125 implies m+p < 0.25. The first and last groups
  together would need more than 0.25. The maximum stays
  20 even with Δ at its largest value.

### Four different questions about lists

For positions alone, hidden alignment and all maps,
the following [rows](by_map.csv) at Δ = 0 separate
attainment of the order lists from attainment of their
disjoint counts.

| History | Each whole list on some tile? | All lists on one tile? | Disjoint count of each union attainable? | All actual maxima on one tile? |
|---|---|---|---|---|
| `B-shared` | Yes | No | Yes | No |
| `different-maxima` | Yes | No | Yes | No |
| `different-lists` | Yes | No | Yes | Yes |
| `same-maxima` | No | No | Yes | Yes |
| `four-counts` | No | No | No | Yes |

In `same-maxima` the lower-count union has 46 orders.
No tile has them all, yet 30 disjoint orders can occur
at one setting, equal to the union's disjoint count.
The last row has a different obstruction. Even a largest
disjoint selection from the four-count union is too
large for a single setting at Δ = 0.

## Isolated and strict contacts

### When equality decides

The [isolated readings](../r434/REPLAY.md#isolated-contacts)
give a different contact convention. In `A-isolated`
and `B-isolated` set κ = ρ = 0.04. The exact e check
fixes its own z at zero.

* In A, x = 0.17, r₊ in [0.13,0.20] and r₋ = −0.17.
  The backward reading 0.25 ± 0.38 with bracket [0.13,0.20]
  permits y = 0.13 or y in [0.17,0.20]. The e check
  excludes y = 0.20. Thus z is in {−0.04} ∪ [0,0.03).
  Only the isolated value permits m < 0.15.
* In B, x = 0.18, r₊ in [0.15,0.22] and r₋ = −0.18.
  The reading 0.20 ± 0.38 with bracket [0.15,0.22]
  permits y in [0.15,0.18] or y = 0.22. This gives
  z in [−0.03,0] ∪ {0.04}. Only the isolated point
  permits m ≥ 0.20.

In both records the adverse match enters at **Δ ≥ 0.04**.
The two-count guarantee in A and one-count guarantee in
B end strictly before that value.

A different singleton appears in `B-singleton`. Three
checks fix z₁ = 0.02, z₂ = 0 and leave the [informative
B pair](#both-original-records) last. The first transition
requires Δ ≥ 0.02. The last can permit z₃ > 0.02 only
for Δ > 0.02. Thus the **only** value giving a consistent
history and a one-count guarantee is Δ = 0.02. The
[constraint](constraints.csv) with term `zero`, base
−1/50 and rate 1 is essential here.

### History, target and match are separate questions

In `A-stages-from-zero` a zero check at 0 precedes
a U,U pair with κ = 0.13, ρ = 0.15. It has x = 0.23,
r₊ in [0.10,0.23] and r₋ = −0.23. The backward
reading −0.16 ± 0.06 gives 0.10 ≤ y = 0.23+z ≤ 0.22,
so −0.13 ≤ z ≤ −0.01 and m ≥ y. Apply |z| ≤ Δ.

| Δ (µm) | Consequence |
|---|---|
| [0,0.01) | Impossible history |
| [0.01,0.0295] | History possible but target impossible |
| (0.0295,0.03] | Target possible, two counts suffice with signed changes |
| (0.03,0.08] | More positional matches, still two for the signed orders |
| (0.08,0.30] | Even four counts can match with signed changes |

The target needs m < 0.2005. Tile 2 enters when m can
be below 0.20 and tile 1 when it can be below 0.15.
These three strict inequalities explain the last three
transitions. Here the changing quantity is Δ. The [earlier
test](../r434/REPLAY.md#history-target-and-match) varied ρ.

### A broken interval and a repeated check

In `split-middle` fix the first and last zeros at −0.10
and +0.10, and ρ = 0.10. The middle check uses endpoints
±0.20 and two U answers. The backward reading +0.20 ± 0.35
excludes −0.05 < z < 0.05. Take m = p = h and κ = h.
Every other z in the radius interval is available.

Either adjacent pair taken alone fits at Δ = 0.10, yet
that bound would require the **same middle z to be zero**.
The first possible change is 0.15 inclusive. At equality
the two possible middle values are exactly −0.05 and
+0.05. Filling the gap, or using a different middle
position for each transition, would give a false pass.

Repeat the middle observation in `split-repeat`. The
sequence (−0.10, −0.05, +0.05, +0.10) fits at Δ = 0.10.
A smaller bound cannot cross the gap. Each occurrence
now has its own legitimate z. For 0.10 ≤ Δ < 0.15 both
sides of the gap are required. At Δ ≥ 0.15 the two
middle positions can also be on the same side.

### Contradictions, zero and wrap

* `touch` checks z in [0.01,0.04] and [0.04,0.06].
  At Δ = 0 only 0.04 works. Move the second interval
  right by 10⁻¹⁸ in `miss` and the first change becomes
  exactly 10⁻¹⁸, included. In `opposite` the second
  interval is [−0.04,−0.01], requiring Δ ≥ 0.02.
* In `conflict` the same endpoints ±0.15 give P,U
  and U,N. At one zero the steps would be identical.
  For Δ > 0 and κ = 0.04 choose m = p = 0.15 and
  zeros −e,+e with 0 < e ≤ min(0.02,Δ/2). Both
  observations fit. In `conflict-equal` κ = 0 forces
  the midpoint at both checks. No change allowance helps.
* In `strict-from-zero` the first check fixes 0, the
  second has unrestricted positions with U,U at 0.15
  and the third needs equal magnitudes 0.14+z strictly
  above 0.15. Two transitions require Δ > 0.005.
* In `zero-from-zero` the second endpoints coincide
  at 0.03. This requires Δ ≥ 0.03 with both steps zero.
  The exact target separates without extra counts.
  Resolving a zero step in `zero-resolved` is impossible.
  The different `near-zero` target with the A shift
  range and 0 ± 10⁻¹⁸ allows even four counts to match.
* At z = 0 the forward endpoint 0.4 in
  `half-open-from-zero` gives a half step, which cannot
  be P. Arbitrarily small positive motion suffices.
  `forward-half-from-zero` needs Δ ≥ 0.02 with x = h
  at first contact. `backward-half-from-zero` needs
  Δ ≥ 0.01 with y = h there. Both wrap to −0.4.
  An exact forward half step with P in `half-impossible`
  fails for all Δ.
* In `at-radius-limit` the raw endpoints 0.8 and 0 with
  magnitudes h give z = h. Shifting both right by 10⁻¹⁸
  in `outside-limit` cannot be repaired by wrapping a
  position. In `full-change` the required sequence
  (−h,h) admits only the closed upper endpoint Δ = 0.8.


## Reader

Run the [reader](../../../physics_first/ring_lag_sequence_query.py)
at the repository root. Use the [replay environment](#clean-replay).
For a short example, run the first two B commands below and look
at the **least** column. Then look at the individual ranges and
the example for tile 4. A possible match there is enough to lose
the one-count guarantee, even when tile 2 still separates.

For each named scenario, `--list` gives its name and the
[cases](cases.csv) and [steps](steps.csv) give its inputs.
You may override the fixed `--mismatch` κ or `--rho` ρ.
The reader always gives the answer over the entire range
0 ≤ Δ ≤ 2ρ. Add `--delta` to inspect one value.

* The default problem is `pairs`. Use `--problem original`
  for an identified original. The defaults `--measurement
  position` and `--horizontal hidden` use positions without
  knowledge of horizontal alignment. Use `combined` only
  with both signed changes, `known` if alignment is known.
  Restrict with `--map NAME WIDTH_MM` or `--order ID`.
  Check [scopes](scopes.csv) and the [order index](orders.csv).
* The columns are `none`, `lower`, `two`, `all`. Each cell gives
  the number of orders in the union, its maximum disjoint
  count, and the largest disjoint count at any **one** setting.
  The least choice is the first empty list, or `fail` if even
  all four counts can match. Local costs enumerate the least
  choices found at individual settings. An impossible history,
  an impossible target and a missing signed link are distinct
  from an empty list in an eligible comparison.
* Select the counts actually saved with `--counts` (default
  `two`). The verdict says whether they separate or allow
  a match somewhere or throughout the possible settings.
  Use `--ids` for union IDs and IDs at each tile. Full list
  and maximum tiles are in the same four-column order.
  A dash indicates that no tile attains that whole list.
  A joint tile of `none` means the four requirements cannot
  be met together. The numbers refer to [tiles](tiles.csv)
  for a named target. A custom target gets its own numbering.
* At a specified Δ the regions are alternatives. All
  inequalities inside one region must hold simultaneously.
  Each reachable tile gives an example band. There the two
  counts per cell are orders and disjoint comparisons.
  For the ordered model, inspect the raw assignment and
  signed changes, and where possible the target offsets and
  up to `--limit` detailed matches per tile (default one).
  A limit of zero leaves the calibration witnesses in place.
* Use `--support` with `--delta` for the individual ranges
  of the zᵢ for **each matching geometry** at the saved choice.
  A range is a projection, so independently picking one value
  from each can fail. `--edges m p` fixes both distances.
  With `--calibration` omit the target and selection options.
  Support then refers to the entire history alone.
* `--compare` adds the two [interval controls](#two-interval-controls).
  These have no claim to a physical sequence at a displayed
  band. To recover the R434 comparisons, use the ordered
  model at Δ = 0 and Δ = 2ρ.

### Does the middle check change the decision?

    python -BS -m physics_first.ring_lag_sequence_query --list
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-near --measurement combined --counts lower --delta .015 --support --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-middle --measurement combined --counts lower --delta .015 --support --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-far --measurement combined --counts lower --delta .015 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-middle --measurement combined --counts two --delta .015 --map narrow 0 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-interval-ends --measurement combined --counts lower --delta .005 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-near --measurement combined --delta .015
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-middle --measurement combined --counts all --delta .015 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-far --measurement combined --delta .015 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-interval-ends --measurement combined --delta .005
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-near --delta .015 --counts lower
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-middle --delta .015 --counts all --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-middle --delta .015 --edges .20 .10 --calibration --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-once --measurement combined --delta .01
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-twice --measurement combined --delta 1/150

### Is there a positive margin?

Use the first two commands to compare zero and a strictly
positive allowance at the same ρ. In the next two compare
contact with a point immediately beyond it, keeping the new
endpoint intervals fixed.

    python -BS -m physics_first.ring_lag_sequence_query --scenario B-shared --measurement combined --counts lower --delta 0 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-shared --measurement combined --counts lower --delta 1/1000000000000000000 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-margin --measurement combined --counts lower --delta .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-margin --measurement combined --counts lower --delta .010000000000000001 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-shared --measurement combined --counts two --order 13285 --delta .04 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-shared --measurement combined --edges .20 .10 --delta .01 --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-shared --mismatch 1/40 --rho 3/100 --measurement combined --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-shared-limit --measurement combined --delta .02
    python -BS -m physics_first.ring_lag_sequence_query --scenario pinned-zero --measurement combined --delta 0 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-relaxed --measurement combined --delta .01 --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-reversed --measurement combined --delta .01 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-repeat --measurement combined --delta .01 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-positive --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-negative --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-sum --measurement combined --delta .8 --compare --limit 0

### Which lists can coexist?

Compare the third number in the `all` column before and after
Δ leaves zero. Inspect the tile IDs as well as the maxima.

    python -BS -m physics_first.ring_lag_sequence_query --scenario four-counts --counts all --delta 0 --support --ids --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-counts --counts all --delta .01 --support --ids --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-counts --counts all --horizontal known --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-counts --counts all --problem original --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-counts-limit --counts all --delta .02 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-margin --counts all --delta .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-repeated --counts all --delta .01
    python -BS -m physics_first.ring_lag_sequence_query --scenario four-sum --counts all --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario different-maxima --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario different-lists --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario same-maxima --compare

### Endpoints and missing information

In the first two queries, ask about the shared endpoint
and then the separate endpoint of a single fixed record.
Compare the isolated contacts with the singleton. The
last four queries distinguish three different map widths
and a positional order without an eligible signed link.

    python -BS -m physics_first.ring_lag_sequence_query --scenario A-pin --measurement combined --counts all --delta 0 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-pin --measurement combined --counts all --delta .06 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-pin --measurement combined --counts lower --delta 0 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-pin --measurement combined --counts lower --delta .06 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-open --measurement combined --counts all --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-open --measurement combined --counts lower --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-contact --measurement combined --support --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-contact --measurement combined --support --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-interval --measurement combined --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-isolated --measurement combined --counts all --delta .04 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-isolated --measurement combined --counts lower --delta .04 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-singleton --measurement combined --counts lower --delta .02 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-stages --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-stages-from-zero --measurement combined --delta .0295
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-stages-from-zero --measurement combined --delta .08 --counts all
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-stages-from-zero --measurement combined --delta .081 --counts all --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario fixed-22 --order 22 --delta 0 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario fixed-1893 --order 1893 --delta 0 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-pin --problem original --measurement combined --horizontal known --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-pin --map narrow 0 --measurement combined --counts none --delta 0 --ids
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-pin --map narrow .1875 --measurement combined --order 16435 --counts none --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario A-pin --map narrow .5 --measurement combined --order 19375 --counts lower --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario B-pin --measurement combined --order 22 --delta 0

### Gaps, contradictions and exact zero

Read the support of the middle check in the second
command. Try both sides of the gap in the repeated
case. In `miss` the positive gap is only 10⁻¹⁸ µm.

    python -BS -m physics_first.ring_lag_sequence_query --scenario split-middle --calibration --delta .10 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario split-middle --calibration --delta .15 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario split-repeat --calibration --delta .10 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario split-repeat --calibration --delta .15 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario touch --calibration --delta 0 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario miss --calibration --delta 1/1000000000000000000 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario opposite --calibration --delta .02 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario strict --calibration --delta 0 --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario strict-from-zero --calibration --delta .005 --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario gap --calibration --delta 0 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario conflict --calibration --delta .001 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario conflict-equal --calibration --delta .04 --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario wrong-reading --compare
    python -BS -m physics_first.ring_lag_sequence_query --scenario empty --delta 0 --edges 0 0 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario zero --measurement combined --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario zero-from-zero --measurement combined --delta .03
    python -BS -m physics_first.ring_lag_sequence_query --scenario near-zero --measurement combined --delta 0 --counts all
    python -BS -m physics_first.ring_lag_sequence_query --scenario zero-resolved --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario unrestricted --calibration --delta .8 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario missing-edge --delta 0 --compare --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario full-change --calibration --delta .8 --support

### Does a half step wrap?

    python -BS -m physics_first.ring_lag_sequence_query --scenario at-radius-limit --measurement combined --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario outside-limit --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario forward-half --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario backward-half --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-open --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-unresolved --delta 0 --edges .4 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-impossible --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-or-ordinary --edges .4 0 --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-or-ordinary --edges .2 .4 --calibration --delta 0
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-open-from-zero --calibration --delta 0 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario half-open-from-zero --calibration --delta .001 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario forward-half-from-zero --calibration --delta .02 --support
    python -BS -m physics_first.ring_lag_sequence_query --scenario backward-half-from-zero --calibration --delta .01 --support

### Enter your own observations

Enter lengths in µm as exact decimals or fractions. Attach
a negative fraction to its option with `=` outside a pair.
For a custom history supply `--mismatch` and `--rho`.
Repeat `--pair` in order. Zero such options gives the
empty history. Each quoted observation has this format.

    "lo hi  D+ reading+ error+  D- reading- error-  r+lo r+hi r-lo r-hi"

Use N, U, P or the full direction names. Use −0.4 for
a half-step reading. Omit all four raw limits together
for unrestricted endpoints. A custom target needs
`--a` and `--b` (or `--exact` for fixed s), `--bound` ν,
`--direction`, `--reading` ℓ and `--radius` η. The last
is a circular error. The zero radius ρ is linear.

The first two commands reproduce `B-shared` and `B-margin`
at the same Δ. The third records two checks forcing the
full change. The fourth leaves endpoint positions free.
The last has no calibration pairs.

    python -BS -m physics_first.ring_lag_sequence_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --delta .01 --support --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --pair "0 .4 P 0 .4 U 0 .4 .10 .10 -.14 -.06" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --delta .01 --support --limit 0
    python -BS -m physics_first.ring_lag_sequence_query --pair "0 0 U 0 0 U 0 0 -.4 -.4 -.4 -.4" --pair "0 0 U 0 0 U 0 0 .4 .4 .4 .4" --mismatch .4 --rho .4 --calibration --delta .8 --support
    python -BS -m physics_first.ring_lag_sequence_query --pair ".15 .25 P .175 .025 N -.2 .05" --mismatch 0 --rho .02 --delta 0 --calibration --support
    python -BS -m physics_first.ring_lag_sequence_query --mismatch 0 --rho 0 --exact=-7/20 --bound .2 --direction unresolved --reading .075 --radius .0755 --delta 0 --order 1893 --ids

## Independent checks

The [main calculation](../../../physics_first/ring_lag_sequence_constraints.py)
propagates inequalities on successive prefixes. To check it
independently, use [a graph on the raw variables](../../../tests/ring_lag_sequence_oracle.py)
with a separate vertex for **each** zero. Retain all step
magnitudes through the first closure. Do not supply the
inequalities from that propagation to the graph.

### Paths with a known number of transitions

For every combination of circular components, use the
[R434 graph](../../../tests/ring_lag_zero_oracle.py).
Give each real variable two vertices, representing v and
−v. Give the constant zero one vertex, its own opposite.
Initially constrain the zeros by h. Use the actual raw
positions, so for example r₊ = x + z bounds the difference
between x and −z, and r₋ = z − y bounds that between z and y.
The components also specify which edge to use for a positive
step exactly at the wrap. Keep κ and any known edges.

A bound vᵢ − vⱼ ≤ c gives the arcs j → i and −i → −j
of length c. Flag both for a strict bound. Add lengths along
paths and carry a strict flag if any arc is strict. When
lengths tie, retain the strict path. An impossible cycle
has negative length or zero length with a strict flag.

This criterion is sufficient too. In a finite graph with no
such cycle, shorten the strict arcs by one common sufficiently
small positive amount. Only finitely many simple cycles can
limit this choice. Each affected cycle has positive slack.
Shortest paths from a new common source now give feasible
potentials u. The reflected potentials −u(−i) work as well
because the arcs are paired. Averaging the two potentials
gives opposite values at opposite vertices and zero at the
fixed vertex, and preserves all strict conditions.

Close this graph before adding transition arcs. Keep the
resulting distances among zero, the two edges and the
signed zᵢ. Paths through the magnitudes have already been
included. To impose the actual radius add arcs of length ρ
in both directions between zero and each signed zᵢ. A simple
cycle using a new arc goes through zero. Test the best
return from each end, including an optional new arc back
to zero. In the absence of a forbidden cycle, each distance
is the better of the old distance and a path via zero, with
at most one new arc on either side. For an empty history an
unused zero variable has no bearing on the result.

Next add both directions between consecutive z vertices
of the same sign, each of length Δ. Write D₀ for the
closed distances before these additions. Compute the
constant part of the shortest walk with exactly k new
arcs by the recurrence

    Dₖ(i,j) = min { Dₖ₋₁(i,u) + D₀(v,j)  over transition arcs u → v }.
    Actual length = Dₖ(i,j) + kΔ.

The graph uses integer arithmetic for these comparisons.
After clearing denominators, ordinary lengths are even.
For the recurrence it stores the negative constant with
one added if strict. When adding two strict paths count
that extra unit just once.

With N observations, k ≤ 2N suffices. Every transition
departs from one of the 2N signed z vertices. A simple
path or simple cycle uses each such departure at most once.
A forbidden walk would contain a forbidden simple cycle.
Once those are excluded, removing cycles can only improve
a shortest path, preserving strictness on a tie. Thus test

    Dₖ(i,i) + kΔ ≥ 0

on all diagonals, requiring > for a flagged distance.
Intersect with [0,2ρ]. The largest lower requirement gives
the first history for this branch. At a tie, a single
strict requirement excludes contact. Check the upper
endpoint even for a strict lower requirement at 2ρ.

### Test a tile or ask for a position

Write the sides of a tile as bounds vᵢ ≤ bᵢ on signed
edge variables, keeping their open ends. Each adds arcs
0 → i and −i → 0. Again any new simple cycle uses zero.
For every pair of sides, including a side paired with
itself, require

    bᵢ + Dₖ(i,−j) + kΔ + bⱼ ≥ 0.

Require > if either side or the path is strict. This
also detects a forbidden cycle using only one new arc.
Concatenate that cycle with its reflection, using the
same bound twice. A negative or strict zero cycle stays
forbidden. Conversely every failed pair gives a forbidden
walk. There is no need to enumerate combinations of
more than two sides. At k = 0 reject a failed test
irrespective of Δ. At k > 0 the test is another lower
bound on Δ. Take the earliest permissible branch, with
contact included if **any** branch at that level includes it.

Insert both signs of both edge coordinates with their
bounds set to the coordinates themselves to recover the
entire feasible set in (m,p,Δ). Alternatively, add just
one new bound on a signed position at a specified Δ.
Its self-pair gives a lower limit on that bound of
−(Dₖ(i,−i)+kΔ)/2. Pairing it with a tile side adds
−Dₖ(i,−j)−kΔ−bⱼ. Keep the strongest, with flags, and
apply the same test to the opposite sign for the upper
end. Each branch is convex. Merge across branches without
filling gaps or losing isolated points. For the two
independent interval controls, test each side against the
corresponding marginal. Close a marginal only in the
closed control. Preserve strict tile sides and the
original test for whether a branch exists.

### Check all three coordinates at once

The [archive tests](../../../tests/test_ring_lag_sequence_archive.py)
compare the graph projection with [every saved component](constraints.csv)
over the **whole** range of Δ for all 72 scenarios.
The [set comparison](../../../tests/ring_lag_sequence_regions.py)
tests inclusion in both directions with integer determinants.
Intersect triples of independent bounding planes and keep
vertices satisfying the weak inequalities. The domain
is bounded. Even a nonempty flat face, segment or point
of this system has vertices determined by triples.

A required strict row tight at all vertices makes the
original system empty. Otherwise the average of the
vertices satisfies every strict row at once. This also
tests the existence of contact on a specified face.
A vertex violating a weak bound by a positive amount
still violates it a short way toward an actual point.
To exclude a union, branch on the **first** violated
inequality in each alternative, retaining the preceding
rows and flipping inclusion on the negated row. Continue
with the remaining alternatives. This detects a missing
single point as well as an open region.

For an independent check at fixed m,p, use the
[direct position test](#at-known-edges) on every saved
band example, including hypothetical ones, and the nine
points of {0,h/2,h}² for each history. Compare the first
Δ and its inclusion against the graph. Check the
unrestricted histories and the R434 endpoints separately.

### Absolute marks and disjoint comparisons

The [absolute mark checks](../../../tests/check_ring_lag_sequence.py)
retain the common saved assignments of the two explanations.
For each side, enumerate the mark possibilities cut by the
true centers, grid spacings, direction categories, wrap,
true bound and reading. Intersect the two sets at **one
band** before taking a union over bands. Repeat on a second
partition of the edges, using the singleton contacts and
open gaps of the absolute marks. For each complete answer
find the first Δ from the graph, retaining impossible
targets as a separate outcome. Compare with the production
tiles and their contact flags. Check the lists at contact
and between every two changes. Re-read every saved
assignment, endpoint, signed change and absolute witness,
including both relative orders where required.

Retain the [R432 graph certificates](../r432/groups.csv).
A matching supplies the lower bound on a disjoint count.
A vertex cover of equal size supplies the upper bound.
Include map identity in each vertex, check the matching
for disjointness and the cover against every edge. Keep
relative orders of the same comparison together. Recover
all 3,344 certificates for 38 lists across 88 selections,
the 8,976 earlier minima, order identities and signed
products. Each individual list used here has such a
certificate. The four lists as a tuple need not have
occurred before.

For each interval and selection use the four union
certificates and then the four local ones **on every
reachable target tile**. A tile attaining a maximum gives
the lower bound. All local covers together prove that
no other tile does better. To test joint attainment,
look for a single tile furnishing all four whole lists
or all four maxima, as appropriate. Keep that tile fixed
across maps for an overall claim. In [the 26-comparison
example](#twenty-or-twenty-six), certificates 1534, 1547
and 1539 give 16, 20 and 26. At Δ = 0 the last is for the
union only. For positive Δ it also describes tile 6.

### Extended checks

The seven families below test specific consequences of
the proofs. Counts of changes refer to these constructed
cases. They provide no frequencies for a tank experiment.

* **Direct lattice.** At ρ = 0.2, take the nine bands on
  {0,0.2,0.4}² and three κ values 0, 0.2 and 0.4. For
  each, use all ordered triples of 12 distinct observations
  with exact endpoint positions. Enumerate the allowable z
  values directly from x, y, signs and κ. Minimize over
  the middle z the larger of its distances to the two end
  sets. The single-check ends are multiples of 0.05. By
  the [known-edge formula](#at-known-edges), first Δ values
  are multiples of 0.025, so probe these and the intervening
  0.0125 steps. At a probe the reachable ends are multiples
  of 0.0125. A lattice of pitch 0.00625 therefore also
  represents every open gap. Of 46,656 triples with band
  and cap, 31,114 admit a sequence. Check a witness for each.
  There are 7,498 strict thresholds. Whole reversal preserves
  every threshold. Exchanging checks two and three changes
  9,258 of them.
* **Ranked contacts.** Use 10,804 arrangements of bracket
  and circular contacts, nine direction pairs and three
  caps. Vary the raw interval pattern and put a pinned zero
  at one end. The other check must pass the R434 position
  test at radius Δ, up to the fixed h. Compare first
  changes, position sets and bands. Of 291,708 histories,
  66,961 are feasible, including 2,736 with disconnected
  position sets. These counts use selected raw intervals
  for each order of contacts.
* **Two observations.** Use every unordered pair with
  replacement from 72 observations, with κ = 0, 0.1, 0.4
  and ρ = h. Check reversal too. Of 7,884 histories, 2,666
  fit at Δ = 0 and 3,416 at 2ρ. The extra 750 include
  496 strict first changes and 499 positive infima, with
  overlap. Compare the entire edge regions and individual
  position sets at the probes and check 9,752 witnesses.
* **Histories crossed with targets.** Cross the 72 histories
  with 231 targets. For 16,632 combinations check 132,192
  tile thresholds, 61,152 intervals and 166,140 probes
  across the three models, with 76,814 physical assignments.
  The ordered reachable tiles change in 3,432 combinations.
  The endpoint unions differ in 2,740. In 105 possible
  probes no single tile attains the whole union. On the
  common probes, tight intervals change the union 98 times
  and closing their ends changes it a further 1,143 times
  relative to tight intervals.
* **Different spacings and order.** Test 4,096 histories
  with 12,946 observations. Use constructed paths, translate
  both endpoints of selected checks, and include repeated
  readings. Check the fixed-band formula, 23,564 complete
  band comparisons, full reversal, and the reversed sequence
  of individual supports at the selected Δ. Of 1,771 histories
  with at least four observations, 938 have different
  reachable-tile intervals after exchanging checks two and
  three. Both limiting edge regions stay the same.
* **Absolute marks.** Use 106,025 settings and all 28
  combinations of geometry and saved counts for 2,968,700
  decisions. Validate the known sequence, test each returned
  band against the absolute marks and recompute the union.
  When a match needs another band, check the marks where
  that match actually occurs. Verify the two true offsets
  against the common direction and reading and reconstruct
  the common saved record.
* **Reader.** The [output check](../../../tests/ring_lag_sequence_reader.py)
  parses every line of 427 calibration answers and 36,704
  selected queries. Use four saved choices, 80 map-specific
  selections at one probe per choice and scenario and eight
  overall selections at every probe. Read all intervals
  in every query. Check eligibility, thresholds, band
  regions, maxima, actual records, changes and marginal
  positions, including both interval controls where applicable.

## Reading the tables

The 20 CSV files contain 60,671 data rows. Lengths in the
calibration and target are exact fractions in µm. A 1 in
`left` or `right` includes that end. For thresholds, `>=`
includes contact and `>` excludes it. `never` rules out
the event throughout [0,2ρ]. A `no link` entry means
the signed selection has no eligible comparison. The modes
are `ordered`, `tight` and `closed`. In particular, `closed`
names an interval control and says nothing about whether
a given threshold is attained.

| Starting point | Rows | Contents |
|---|---:|---|
| [cases](cases.csv) | 72 | One named history and target, fixed κ and ρ |
| [steps](steps.csv) | 155 | Checks in order, with intervals for both raw positions |
| [windows](windows.csv) | 471 | Components from the bracket and each circular reading, including intersections for equal magnitudes, before raw positions and directions |
| [scopes](scopes.csv) | 88 | Two problems, ten maps plus overall, two measurements, two horizontal assumptions. Eligibility precedes the positional restrictions. IDs list survivors. |
| [endpoints](endpoints.csv) | 253 | R434 scenario and sample numbers with tile sets for shared and separate zeros at the earlier ρ |
| [unrestricted](unrestricted.csv) | 301 | R433 scenario and sample numbers and κ, with raw endpoints unrestricted. Checked again at ρ = 0 and h. |

| Results throughout the range | Rows | Contents |
|---|---:|---|
| [constraints](constraints.csv) | 613 | Ordered model. Within each component every row requires term ≤ base + rate × Δ. Use < for `strict` = 1. The term `zero` means 0. Take the union of components within the domain. |
| [tiles](tiles.csv) | 280 | Bounds on m,p, first Δ in each mode, target feasibility at that tile, geometry lists and local costs |
| [orders](orders.csv) | 1,512 | First matches by geometry for the listed IDs, subject to selection. Signed IDs and links correspond in order. |
| [onsets](onsets.csv) | 19,008 | First history, target and each match by scenario, mode and scope |
| [ranges](ranges.csv) | 318 | Intervals of Δ with fixed reachable tile set, state, union lists and costs. A joint tile attains the unfiltered union. |
| [by_map](by_map.csv) | 22,792 | All 259 possible-target intervals crossed with 88 scopes. Join by scenario, mode, interval and scope. |

In `by_map`, read vectors in cost order 0,1,2,4.
`groups` indexes the [R432 certificates](../r432/groups.csv)
of the four union graphs. `orders` and `disjoint` give the
sizes and maximum disjoint counts in those graphs.
`attainable` gives the four actual maxima. `full_tiles`
gives a tile attaining each whole list, or 0 when none
does. `best_tiles` gives tiles attaining the maxima. Blank
`joint_lists` or `joint_maxima` in an eligible row means
there is no single tile achieving that condition. Look up
each local graph with its own geometry list at that scope.
Read `least` for the guarantee across settings and
`local_costs` for what happens at the individual settings.

| At selected changes | Rows | Contents |
|---|---:|---|
| [summary](summary.csv) | 1,281 | 427 samples in three modes with Δ in `change`. Includes every entry point and a probe between successive entries, plus selected examples. |
| [bands](bands.csv) | 1,200 | Alternatives at a sample. Each populated cell is an upper condition on the term in its heading. |
| [pieces](pieces.csv) | 3,174 | One band per reached tile, target feasibility and, for ordered examples, the largest absolute change used |
| [positions](positions.csv) | 2,264 | Individual zᵢ intervals over a whole ordered tile, one row per connected part. They need not be independent. |
| [assignments](assignments.csv) | 2,217 | One actual path per ordered tile. `difference` is the absolute magnitude mismatch. `change` is the signed change in z from the preceding pair, blank for the first. |
| [offsets](offsets.csv) | 1,024 | All allowed true-offset intervals at the example ordered bands with possible target |
| [results](results.csv) | 3,336 | One row for each of four choices at each possible ordered target example. Match each listed geometry to its witness in order. |
| [witnesses](witnesses.csv) | 312 | Distinct two-explanation mark records by ID. Here `delta` is the earlier **grid pitch** of 0.8 µm. Look up the transition limit in `summary`. |

Join the last group by scenario, sample and mode, then
tile where present. Pair numbers link back to the steps.
The [worked case](#follow-one-match-from-the-raw-record)
uses `B-middle`, sample 4, ordered tile 4 and choice
`two`. The position ranges allow alternatives to the one
listed path. A blank witness list with a possible target
means that no geometry matches for that choice.

## What is hardest to do in water?

**Producing the flow.** Can different launches repeat the
gap, tilt, circulation and core profiles together at a common
age? In the [9 mm model](../OVERVIEW.md) the partner slows
spreading by 8.28 mm²/s and the area still grows by 0.50 mm²/s.
This calculation adds no launch or evolution evidence.

**Measuring it.** Could independent timed zero checks
through the filled tank support the small changes required
here? Preserve the raw endpoint intervals, actual zero
readings and their uncertainties, times, order, approaches,
directions, brackets and circular readings. Keep the
direction and phase references fixed. Check drift and
approach effects separately from horizontal alignment and
independent redrawing.

There are two different questions for the laboratory.

* **Can the observations fit?** The first feasible Δ is a
  lower requirement. A fit supplies one possible path.
  It cannot certify that the apparatus followed that path.
* **Do independent checks bound every change?** If an
  independent measurement at every observation puts zᵢ
  in a closed interval [Lᵢ,Uᵢ], a sufficient upper bound
  for that transition is

      max(Uᵢ₊₁ − Lᵢ, Uᵢ − Lᵢ₊₁).

  Those are the two farthest opposite endpoints. This
  bound is sharp if all combinations of the intervals
  are allowed. With additional dependencies it can be
  conservative. Check the absolute radius separately.
  For example, successive checks of the *same* indicated
  zero with ±0.005 µm uncertainty allow 0.010 µm between
  them. Only if such coverage holds at **every** check
  can this argument by itself certify that limit.

Returning to the initial position at the end is consistent
with a larger excursion in between. An extra observation
also adds a transition in this model, even if it has
the same fields as another one. Times would be needed to
relate changes to elapsed durations. No drift rate, bias,
accuracy, probability or equipment tolerance has been
measured here.

## Clean replay

For the prerequisite comparison verify 46,598 earlier
entries and the 29 R374 interruption hashes, then reproduce
[R434](../r434/REPLAY.md#clean-replay) from a fresh disk
export including its 32 extended checks and 75 reader
commands. Bind the [plan](PLAN.md) and [inputs](inputs.sha256)
before the new calculation.

For R435 start in the root of a fresh disk export of this
result. Use the [recorded environment](resources.txt).
The [driver](replay.sh) uses the [common setup](../r387/phases.sh).
Supply WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON
if needed. Put the numerical Python first on PATH and use
the same SciPy directory on PYTHONPATH for reader and
extended checks. Plotting uses the separate plot Python
with PYTHONPATH unset. Keep numerical libraries at one
thread, use disk scratch, and limit address space to
1,536 MiB (`ulimit -v 1572864` in Bash). Run each command
**separately in order**, allowing at most 420 seconds
per command and phase. Keep raw logs local with UTC,
elapsed clocks, peak memory and exit status. The
[signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional.

    timeout 420 bash docs/physics-first/r435/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r435/replay.sh maps
    timeout 420 bash docs/physics-first/r435/replay.sh traces
    timeout 420 bash docs/physics-first/r435/replay.sh comparisons
    timeout 420 bash docs/physics-first/r435/replay.sh response
    timeout 420 bash docs/physics-first/r435/replay.sh rounding
    timeout 420 bash docs/physics-first/r435/replay.sh recording
    timeout 420 bash docs/physics-first/r435/replay.sh starts
    timeout 420 bash docs/physics-first/r435/replay.sh intervals
    timeout 420 bash docs/physics-first/r435/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r435/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r435/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r435/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r435/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r435/replay.sh lag_band
    timeout 420 bash docs/physics-first/r435/replay.sh lag_report
    timeout 420 bash docs/physics-first/r435/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r435/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r435/replay.sh lag_mismatch
    timeout 420 bash docs/physics-first/r435/replay.sh lag_zero
    timeout 420 bash docs/physics-first/r435/replay.sh lag_sequence
    timeout 420 bash docs/physics-first/r435/replay.sh tests

The first phase runs the 2,666 prerequisites. The rebuilds
compare all 586 previous products and 21 new ones byte for
byte. Check the direct R375 and R376 tables at the maps
step and the R405 primal and dual audit at response. The
last phase repeats the prerequisites and adds 91 tests for
2,757 total. The driver checks prior entries, interruption
hashes, 1,490 inputs and 40 results at each end of every
phase. Then run the [52 extended parts](#extended-checks).

    timeout 420 python -BS -m tests.check_ring_lag_sequence lattice0
    timeout 420 python -BS -m tests.check_ring_lag_sequence lattice1
    timeout 420 python -BS -m tests.check_ring_lag_sequence lattice2
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks0
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks1
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks2
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks3
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks4
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks5
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks6
    timeout 420 python -BS -m tests.check_ring_lag_sequence ranks7
    timeout 420 python -BS -m tests.check_ring_lag_sequence history
    timeout 420 python -BS -m tests.check_ring_lag_sequence cross0
    timeout 420 python -BS -m tests.check_ring_lag_sequence cross1
    timeout 420 python -BS -m tests.check_ring_lag_sequence cross2
    timeout 420 python -BS -m tests.check_ring_lag_sequence cross3
    timeout 420 python -BS -m tests.check_ring_lag_sequence cross4
    timeout 420 python -BS -m tests.check_ring_lag_sequence cross5
    timeout 420 python -BS -m tests.check_ring_lag_sequence spacings0
    timeout 420 python -BS -m tests.check_ring_lag_sequence spacings1
    timeout 420 python -BS -m tests.check_ring_lag_sequence spacings2
    timeout 420 python -BS -m tests.check_ring_lag_sequence spacings3
    timeout 420 python -BS -m tests.check_ring_lag_sequence spacings4
    timeout 420 python -BS -m tests.check_ring_lag_sequence spacings5
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks0
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks1
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks2
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks3
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks4
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks5
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks6
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks7
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks8
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks9
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks10
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks11
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks12
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks13
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks14
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks15
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks16
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks17
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks18
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks19
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks20
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks21
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks22
    timeout 420 python -BS -m tests.check_ring_lag_sequence marks23
    timeout 420 python -BS -m tests.check_ring_lag_sequence reader0
    timeout 420 python -BS -m tests.check_ring_lag_sequence reader1
    timeout 420 python -BS -m tests.check_ring_lag_sequence reader2
    timeout 420 python -BS -m tests.check_ring_lag_sequence reader3

Repeat all 103 [reader commands](#reader) in order under
the same limits. Compare the SHA-256 of concatenated
standard outputs to the [verification record](resources.txt).
For the second digest precede each standard output with
a UTF-8 line containing a dollar sign, one space, the
unindented command exactly as printed including its quotes,
and LF. Concatenate with no additional separators.
