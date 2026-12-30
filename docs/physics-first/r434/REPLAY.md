# One physical zero across the calibration history

[Report](../RING_LAG_ZERO.md) · [Figure](lag_zero.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

Scientific R434 keeps one observed target, one direction band
and one fixed bound on the mismatch of each pair of opposite
steps. This time the observations also give intervals for the
two actual endpoint positions. How much uncertainty in the
physical zero can the record tolerate? Can all the possible
matches occur at one setting?

* [One count or four](#one-count-or-four) gives a two-line
  test for the decisive corner in Narrow B.
* [Twenty out of twenty-six](#twenty-out-of-twenty-six)
  separates the list of possibilities from a list that can
  occur together.
* [Reader](#reader) accepts named examples or your own
  observations. [Reading the tables](#reading-the-tables)
  explains the links between a threshold, actual endpoints,
  a pair of readings and the order certificates.

## Fixed comparison

The [input check](../../../physics_first/ring_lag_zero_inputs.py)
verifies the 1,452 bound inputs and reconstructs [scientific
R433](../r433/REPLAY.md), comparing all 16 tables with 15,029
rows field by field. Keep the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions
per outline, both origins, 0.500 mm pitch and correction,
traversals, support, decisions and numerical allowances.
Use the same [two problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
within each map.

* **Pairs.** Compare 146 incompatible pairs against 1,023
  accurate pairs, excluding 1,831 others. In an accurate pair
  both estimates are within 1% of the modeled slowing of
  initial spreading. No one slowing is within 1% of both
  estimates in an incompatible pair, even with numerical
  allowances. Keep both relative orders of 14,925 comparisons.
  Reverse both sides together. Exchange starts and ends,
  negate all four movements and both signed changes in
  circulation, and retain the reference counts.
* **Identified original.** Drawing 0 stays first. Compare
  100 misses with 138 moved passes, keeping 1,380 comparisons.
  Exclude two open readings and ten unchanged originals.

This retains all 31,230 [order identities](../r405/orders.csv).
Positions plus both signed changes leave 377 eligible orders
for pairs and 49 for originals. Preserve the [common numerical
assignments](../r397/REPLAY.md), [joint products, residuals
and exclusions](../r398/REPLAY.md). Both starting heights
and the movements leave 66 positional orders for pairs in
[seven geometries](../r432/geometry.csv) and no surviving
order for identified originals. With the signed changes the
surviving orders for pairs are 13285, 16435 and 19375, all
geometry 1425 on Narrow at 0, 0.1875 and 0.5 mm. Keep links
76, 76 and 69 and [both products](../r432/circulation.csv)
1/1 and 1/2 for each. The three comparisons are disjoint.
The two horizontal assumptions agree for these signed orders.

## What the record contains

Keep the [R433 observation](../r433/REPLAY.md#what-the-record-contains).
Lengths below are in µm unless otherwise stated. Use g = 0,
one stationary grid per explanation, reuse and ties up.

    δ = 0.8            h = δ/2 = 0.4
    mark(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u)      distance(t,r) = |wrap(t−r)|
    −h ≤ a ≤ s ≤ b ≤ h        −h ≤ ℓ < h
    0 ≤ m,p,ν,η,κ,ρ ≤ h.

Here u and v are the facing and far vertical phases. Each
explanation can use its own s in the same closed [a,b] with
both reference centers at −s. Keep the two endpoints −h and
+h of the shift domain distinct. One horizontal phase serves
both sides of an explanation. Known alignment shares the phase
between explanations as well. Hidden alignment allows the two
phases to differ.

Keep both starting heights, relative to the reference marks
at −s, and all four signed movements in facing horizontal,
facing vertical, far horizontal, far vertical order. The three
reference points −1−s, −s, 1−s supply two gap counts per side.

| Choice | Cost | Extra counts saved |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower and upper facing, lower and upper far |

There is one target with true bound ν, direction d, reading
ℓ and circular error radius η. For **each** explanation the
same true offset λ must meet all three constraints

    |λ| ≤ ν              distance(λ,ℓ) ≤ η
    d = N   negative     λ < −m
    d = U   unresolved   −m ≤ λ ≤ p
    d = P   positive     λ > p.

The two explanations can have different λ. One fixed band
[−m,p] applies throughout. A known m,p further constrains
the fit. It never overrides contradictory observations.

### Raw positions on a linear scale

Let z be the coordinate of the independently checked physical
zero. Use the same z in [−ρ,ρ] for the entire finite history.
Keep the origin for direction and phase unchanged. Each
observation has its own r₊ and r₋, even on a repeat. For one
pair suppress its index and write

    A ≤ r₊ ≤ B             C ≤ r₋ ≤ D
    x = r₊ − z             y = z − r₋
    0 ≤ l ≤ x,y ≤ uₛ ≤ h     |x−y| ≤ κ
    distance(+x,ℓ₊) ≤ η₊    distance(−y,ℓ₋) ≤ η₋.

The bracket [l,uₛ] is common to the two magnitudes within
that pair. The cap κ is supplied and fixed for the history.
Test its two reported directions at wrap(+x), wrap(−y)
respectively. Both half steps represent −h. In particular
x = h uses the **negative** edge. Zero is unresolved. The
raw positions and the mismatch use linear distances. Only
the offsets and reading errors wrap.

**Separate zeros** allow zᵢ in [−ρ,ρ] for each pair. The two
steps in that pair still share zᵢ. The band stays common
to all pairs. This is a relaxation. Neither model estimates
a bias, approach effect or drift.

## Exact joint conditions

### A direct check at a known band

First test the directions and readings separately for each
magnitude inside its bracket. At fixed m,p this gives a
finite union of intervals on each side. Use each component
pair X,Y in turn, with the actual open or closed ends. Let
+ denote interval addition here and form

    X′ = X ∩ (Y + [−κ,κ])      Y′ = Y ∩ (X + [−κ,κ]).

Drop empty pairs. Write X′ with endpoints x₀,x₁ and Y′ with
endpoints y₀,y₁. The **entire zero set** for this component
pair is the intersection

    [A−x₁, B−x₀]  ∩  [C+y₀, D+y₁]
       ∩  [(A+C−κ)/2, (B+D+κ)/2]  ∩  [−ρ,ρ].

In the first two intervals take the inclusion flag from the
magnitude endpoint used in that expression. The last two
intervals are closed. Union over component pairs and intersect
the resulting sets across observations. For separate zeros
each observation needs only a nonempty set of its own.

To see sufficiency, intersect X′ with [A−z,B−z] and Y′
with [z−D,z−C]. The first two tests give nonempty intervals.
The lower end of either must be within κ of or below the
other's upper end. Comparing the original magnitude limits
uses X′,Y′. Comparing one new limit with one old limit follows
because every member of X′ is within κ of some member of Y′
and conversely. That leaves the two comparisons between new
limits. These give exactly the third interval. At equality
the witnesses must include the touching endpoints.

With exact endpoints and κ = 0 this fixes z at their
midpoint and both magnitudes at half their separation.
For ρ = 0 both models must take z = 0. With unrestricted
endpoints one can use [−h,2h] and [−2h,h]. For any z in
[−h,h] and any previously admissible displacements, r₊ = z+x
and r₋ = z−y then fit. Conversely removing these positions
recovers R433. This holds for every κ and ρ, including both
limits of each. The [unrestricted checks](unrestricted.csv)
repeat the 301 stored bounds for all 69 R433 histories.

### Solve for the band as well

The [calibration](../../../physics_first/ring_lag_zero.py)
works directly in m,p,z,x,y. Split the bracket and each
circular reading at their true contacts and split off x = h.
On an ordinary forward component P requires p < x, U requires
x ≤ p and N is impossible. At x = h, N requires m < h and U
requires m = h. P is impossible there. For the backward step
use m < y for N and y ≤ m for U, even at h. P is impossible.
Add

    A ≤ x+z ≤ B           C ≤ z−y ≤ D
    x−y ≤ κ               y−x ≤ κ.

All rows now have at most two signed terms with coefficients
±1, against rational right sides. The [elimination](../../../physics_first/ring_lag_zero_constraints.py)
compares every lower bound on a variable to every upper
bound. If either bound is strict the resulting comparison
is strict. Keep rows independent of that variable. This is
exact over the reals. A nonempty interval has a witness,
including an isolated point when both ends include it.
Opposite terms cancel, doubled terms divide by two, and
when constants tie the strict row is stronger. Reject false
constant comparisons. These steps preserve the row form.

1. Eliminate x and y within a reading component pair. Union
   the surviving pieces for an observation.
2. For a **shared zero** intersect all these unions in m,p,z,
   including [0,h] on both edges and [−h,h] on z. Keep z
   until every observation is included. For a **separate
   zero per pair** first add zᵢ ≤ ρ and −zᵢ ≤ ρ within that
   observation and eliminate zᵢ. Intersect in m,p,ρ with
   0 ≤ ρ ≤ h. Keep a supplied edge pair in either case.
3. At a specified radius impose |z| ≤ ρ and eliminate z
   in the shared model. In the other model substitute ρ.
   The remaining sets can require bounds on m+p as well
   as m−p. Components may overlap. Discard empty pieces,
   duplicates and literal inclusions. Count each reachable
   target tile once.

Identical observations with independent endpoints impose
identical sets, so intersecting once is enough. Reconstruction
keeps every occurrence. For an empty history the original
square or supplied band remains. A contradictory history
stays empty. The procedure is finite for a finite history.
The number of component combinations can grow with the
history. No fixed sample grid or rounding tolerance enters
a feasibility decision.

### From a feasible tile to actual positions

Intersect a surviving band component with the target tile.
Choose m in the resulting projection, then p **in that
section**. Two independently chosen midpoints need not
work. With those edges fixed, recover z from the true
intersection, or each zᵢ from its own allowed set. Use zero
if available and otherwise a component midpoint. Given z
intersect each admissible X,Y with [A−z,B−z] and [z−D,z−C].
Choose x within κ of the second interval, then y there
within κ of this x. Rebuild r₊ and r₋ and read both directions
and both circular errors again. The target witnesses use
these very same edges.

## Where each answer first becomes possible

For a fixed target the [R431 inverse](../r431/REPLAY.md)
partitions the entire edge square into disjoint rectangles
called tiles. Each has constant target feasibility and four
constant lists of matching geometries, one per saved choice.
Keep even the tiles where the target is impossible. They
can still certify a consistent history. The [audit](../../../physics_first/ring_lag_zero_audit.py)
intersects the exact joint conditions with each tile.

For a shared zero project each intersection onto z. A
nonempty interval meeting 0 admits radius zero. An interval
strictly to one side first becomes possible at the absolute
value of its nearer endpoint, with that endpoint's inclusion
flag. This includes an open end at zero. For separate zeros
project onto ρ directly and take the lower end with its flag.
An empty projection gives `never`.

Represent each threshold as (radius, strict), ordered first
by radius and then with inclusion before strictness. Take
the minimum for alternatives and maximum for simultaneous
**independent** requirements on the radius. Thus

* the earliest history uses any tile,
* the earliest target uses any feasible tile,
* each first match uses any tile containing that order
  at the saved choice.

A tile once reachable remains reachable as ρ increases. The
old assignment still fits. Sort the actual entry events and
include 0 and h. A closed event precedes the point at that
radius and an open event follows it. Opposite flags at the
same radius can make a singleton stage. The [ranges](ranges.csv)
are maximal intervals with the same set of reachable tiles.
Every order list, combination of lists, minimum and maximum
below is constant there. Assignments need only be constant
in feasibility. Numerical witnesses can vary within a stage.

A missing signed link is recorded separately. Where the
history or target is impossible, say which fails first.
Only then, for an eligible comparison with a feasible record,
distinguish a possible match from separation. A choice may
match at some settings and separate at others.

## Which shortcuts survive?

### Fix the zero first

For one fixed z the feasible edge pairs are closed under
coordinatewise maximum. Here is a proof that also constructs
the calibration steps. Given two fits take the larger m, the
larger p and, separately for each observation, the larger x
and the larger y. Each new magnitude is one of the originals
and still fits its bracket, reading and raw position interval
at this z. Their difference is still at most κ because

    max(x₁,x₂) ≤ max(y₁,y₂) + κ     and conversely.

An unresolved ordinary step remains within its edge. For a
strict resolution the new magnitude is at least the one
that beat the larger edge. If the forward maximum reaches
h, an unresolved answer already had m = h in that fit,
while a negative forward answer required both fits to
have m < h. The wrap therefore respects the construction.
A fixed externally given band also respects it. The proof
works for a fixed **vector** of separate zeros as well.

At an unresolved target increasing the edges can only add
true offsets. Take one witness per match among the four
finite lists at this z. Their coordinatewise maximum then
realizes the entire union at one band. Each order may use
its own pair of explanations. A possible target with empty
lists needs just one feasible witness. At a negative or
positive target it is enough to take the smallest relevant
edge among the witnesses and keep its actual partner.

These arguments do not assume a closed calibration set.
For a finite feasible history without supplied edges,
both edges can still be positive. If an edge is zero,
increase it below every magnitude resolved on that side,
or to h/2 if there are no such resolutions. Keep the zero,
endpoints and magnitudes fixed. All unresolved answers persist.

### Allow the zero to vary

**A resolved target retains the one-band result** over any
family of feasible settings. The preceding argument using
one relevant edge still applies. It also works for an
unresolved report whose possible true offsets all lie on
one side of zero, using the largest relevant edge among
actual witnesses.

For an unresolved target in general, associate with each
match the exact set of z at which it occurs in some band.
These are unions of [tile projections](zeros.csv) clipped
to [−ρ,ρ]. A collection of matches can occur together at
one z and one band **if and only if their zero sets have
a common point**. Necessity follows from the definition.
For sufficiency fix that common point, then use the maximum
construction. Include the target zero set if the collection
is empty. Use the selected orders after filtering for map,
problem, measurement and horizontal alignment. Intersect
the whole sets, retaining gaps and endpoint flags.

Equivalently, in either physical model, inspect the local
lists in each reachable target tile. The union is attainable
exactly when some tile has it. One tile can give a full
list for one choice, a different tile for another. All four
lists together require a **single** tile. Checking this
directly avoids constructing large sets of vectors in the
separate model. A tile can be reached by different settings,
but every match in its lists can use the same setting.

**The least cost sufficient throughout is always the largest
local cost**, with `fail` above four. At each setting the
nested lists can only lose orders as more counts are saved.
The choices that have any match form an initial segment
of the four choices. Their union across settings is the
longest such segment and a real setting attains it. This
proves the cost claim without assuming that the identities
of all matches coexist. For the signed selection here all
surviving orders have one geometry. A setting giving its
last possible match also realizes all four signed lists.

### Tight intervals and closing the ends

After the complete shared fit at the specified radius, form
the smallest individual m and p intervals, with the true
attainment flags, and allow their product. Keep an empty
fit empty. The second control closes both intervals. Neither
control provides physical calibration witnesses for new
settings.

* At a **fixed zero**, the tight intervals preserve the
  target and the four unions. For an unresolved target choose
  two actual fits reaching at least the proposed m and p,
  respectively. Combine them by the maximum construction.
* Over **varying zeros** a resolved target keeps the same
  unions even with closed intervals. Each match at a newly
  closed minimum uses two true offsets with strict slack in
  that edge. A nearby actual edge still works. The same
  argument applies to target feasibility.
* For an unresolved target, **tight** intervals still preserve
  target feasibility. One true offset tests at most one edge,
  which a real setting can reach or exceed. A match can need
  two opposite offsets at once. The tight intervals can then
  add orders and change the least cost. Closing the ends can
  even admit an impossible target. For instance an exact
  P,N pair of magnitude 0.10 forces p < 0.10, excluding an
  unresolved exact target at +0.10. Closing the p interval
  admits it.

The product controls have exact thresholds too. For a tile
I × J ask separately whether some fitted m clears the lower
end of I and some fitted m clears the upper end in the
opposite direction. Keep each endpoint flag of I. Do the
same for p and J. These four tests are necessary and sufficient
for the product to intersect the tile. In one dimension they
are precisely the two overlap conditions between intervals.
Each can use its own setting. Project each test onto z and
take its first radius, then take the latest of the four.

For the closed control, at a given radius a nonempty convex
component has closure given by weakening its strict rows.
Indeed a segment from any relaxed point towards a true point
satisfies the original strict rows immediately. The projection
of that closure is closed because the domain is bounded. Keep
the tile test itself unchanged. Each component must **also**
be genuinely nonempty at that radius. Take the later of its
original onset and its relaxed side-test onset before taking
the earliest alternative for that side. This prevents a
vanished component from being created by closing it. Finite
unions suffice throughout.

## One count or four

Use [Narrow B](../r431/REPLAY.md#the-two-offsets-in-example-b)
with the signed changes. Take s in [−0.001,0.001], ν = 0.20,
direction U, ℓ = +0.35 and η = 0.25. Before applying the
direction the possible offsets are {−0.20} ∪ [0.10,0.20].
The point comes from 0.35 + 0.25 − 0.80 = −0.20.
The [four tiles](tiles.csv) for this target give

| Conditions | Allowed portions | Least for the signed orders |
|---|---|---|
| m < 0.20 and p < 0.10 | Neither | Impossible target |
| m < 0.20 and p ≥ 0.10 | Positive only | 1 |
| m ≥ 0.20 and p < 0.10 | Negative point only | 0 |
| m ≥ 0.20 and p ≥ 0.10 | Both | 4 |

In `B-shared` set κ = 0. Each pair has bracket [0,h]
and readings 0 ± h. These impose only the directions.
The raw intervals are closed.

| Pair | Directions | r₊ | r₋ | Common magnitude |
|---|---|---|---|---|
| 1 | P,U | 0.11 | [−0.15,−0.07] | 0.11−z |
| 2 | P,N | [0.15,0.23] | −0.19 | 0.19+z |

The two remaining endpoints give −0.02 ≤ z ≤ 0.02.
The directions require

    p < 0.11−z ≤ m < 0.19+z.

In particular **m+p < 0.30**. Even the corner (0.20,0.10)
fails. At z = 0 use m = 0.11, p = 0.10. At z = 0.02 use
m = 0.20, p = 0.08. Both edge thresholds can be reached,
one at a time. The positive-only tile is available even
at zero radius. The negative-only tile needs ρ > 0.01.
Thus one count is necessary and sufficient throughout for
every radius. At ρ = 0.02 the precise set shown in the
[figure](lag_zero.png) is

    0.09 ≤ m < 0.21      0 ≤ p < 0.13
    p < m                 m+p < 0.30.

The two strict inequalities p < 0.11−z and m < 0.19+z use
only the exact forward endpoint in pair 1 and the exact
backward endpoint in pair 2. They hold for **every κ**.
The witnesses at κ = 0 persist as κ grows. Hence the signed
minimum stays one, even at κ = h in `B-relaxed`.

Let each pair have its own zero. Now use z₁ = 0 and
0.01 < z₂ ≤ min(ρ,0.02). At m = 0.20, p = 0.10 all four
direction tests pass and the two sides of the target are
available together. At ρ ≤ 0.01 the second observation
forces m < 0.20. This proves the **strict** threshold for
all κ. The tight intervals of the **shared** calibration
also first admit this corner above 0.01. At ρ = 0.01 their
m supremum is 0.20 and is excluded, so closing it moves
the event to equality.

Neither relaxation implies the other. In `B-sum` a single
P,N observation has r₊ = 0.15 and r₋ = −0.15, κ = 0.20.
It forces m+p < 0.30 even with separate zeros. Tight edge
ranges first admit the corner above ρ = 0.05. Conversely
`B-pin` below admits it with separate zeros while the tight
ranges of the shared fit exclude it for every radius.

### Actual steps, positions and saved fields

Use sample 4 at ρ = 0.02 in `B-shared`. The
[assignments](assignments.csv) and [results](results.csv)
give the following witnesses.

* Shared tile 2 uses m = 0.15, p = 0.115, z = −0.0125.
  The two equal step magnitudes within each pair are 0.1225
  and 0.1775 respectively. [Witness 92](witnesses.csv) for
  geometry 1425 has both true offsets 0.1075, starts (−1,0)
  and movements (0,2,0,−1). The two lower facing counts
  are 1 and 2.
* Separate tile 4 uses m = 0.205, p = 0.115 and zeros
  −0.0125 and +0.0175. Its endpoint pairs are (0.11,−0.135)
  and (0.225,−0.19). The magnitudes are 0.1225 and 0.2075.
  [Witness 98](witnesses.csv) has true offsets 0.1075 and
  −0.20, errors 0.2425 and 0.25, shifts +0.0005 and
  −0.0005, starts (−1,0) and movements (0,2,0,−2). The
  four counts are (2,1,2,1) against (2,1,1,1). Both save
  (2,1) under `two`. Lower far distinguishes them.

These are examples of the positive results. Exclusion requires
checking all the mark possibilities.

## Twenty out of twenty-six

For `four-counts` take target 140 of the [R431 grid](../r431/edges.csv).
Use s in [0.05,0.225], ν = 0.20, U, ℓ = −0.3125 and η = 0.2875.
Before the direction test, λ lies in [−0.20,−0.025] ∪ {+0.20}.
Keep positions alone, hidden horizontal alignment and all four
counts. Set κ = 0 with the same broad bracket and readings
as in `B-shared`.

| Pair | Directions | r₊ | r₋ | Common magnitude |
|---|---|---|---|---|
| 1 | U,N | [0,0.08] | −0.04 | 0.04+z |
| 2 | P,N | 0.21 | [−0.25,−0.17] | 0.21−z |

The endpoint intervals imply −0.02 ≤ z ≤ 0.02 and

    m < 0.04+z ≤ p < 0.21−z.

The six [target tiles](tiles.csv) give three geometries at
`all`. For each row the zero set follows by combining its
requirements with the displayed inequalities.

| Geometry | Requirements at the target | [Possible zeros](zeros.csv) | Orders |
|---|---|---|---:|
| 177 | m ≥ 0.025 and p ≥ 0.20 | (−0.015,0.01) | 6 |
| 481 | m ≥ 0.025 | (−0.015,0.02] | 10 |
| 1577 | m > 0.05 | (0.01,0.02] | 10 |

For instance 177 needs 0.025 < 0.04+z and 0.20 < 0.21−z.
For 1577 we need 0.05 < 0.04+z. The first and last rows
meet neither at z = 0.01 nor anywhere else. At z = 0.01 the
middle group is possible. Negative z alone cannot produce
the last group.

| Zero radius | All possible orders | Disjoint in their union | Most disjoint at one setting |
|---|---:|---:|---:|
| 0 ≤ ρ ≤ 0.01 | 16 | 16 | 16 |
| 0.01 < ρ ≤ 0.4 | 26 | 26 | 20 |

These bounds are attained. At ρ = 0.02, sample 4 in
[pieces.csv](pieces.csv) uses

* tile 4 at z = 0 with m = 0.0375, p = 0.20625.
  [Witnesses 175 and 169](witnesses.csv) cover geometries
  177 and 481. Witness 175 uses +0.20 and −0.03125,
  starts (0,1), movements (0,2,0,−2) and four ones
  in both explanations.
* tile 5 at z = 0.0175 with m = 0.055, p = 0.125.
  Witnesses 181 and 182 cover 481 and 1577. Witness 182
  uses −0.0525 in both explanations, starts (0,0),
  movements (0,2,−2,0) and counts (1,2,2,1) in both.

At any ρ > 0.01 choose 0.01 < z ≤ min(ρ,0.02).
Then m between 0.05 and 0.04+z and p = 0.10 suffice for
all 20 in the last two rows. With separate zeros one can
use that z for the first pair and 0 for the second,
p = 0.20 and the same m. Now all 26 fit together. The
tight intervals of the shared history also admit that
corner. Known horizontal alignment leaves just the six
orders of 177. With both signed changes there are no
four-count matches for either alignment. In that signed
selection two counts can still match and four suffice.

### Different questions about simultaneous attainment

Read the following rows in [by_map.csv](by_map.csv) at
scope 41, `shared`, interval 2. Each uses positions alone
with hidden horizontal alignment. All four choices are
always in the order 0, 1, 2, 4.

| History | Radius | Can each full list occur separately? | All four lists at one setting? | All four disjoint maxima at one setting? |
|---|---|---|---|---|
| `B-shared` | > 0.01 | Yes | No | No |
| `different-maxima` | > 0.075 | Yes | No | No |
| `different-lists` | > 0.0875 | Yes | No | Yes |
| `same-maxima` | > 0.0125 | No | No | Yes |
| `four-counts` | > 0.01 | No | No | Yes |

For `same-maxima` the one-count union has 46 orders. No
single list has them all. Its disjoint count of 30 can still
be reached at one setting. In `four-counts` even the
disjoint count of the four-count union exceeds the true
maximum. Tile 5 attains the four **actual maxima** together.
The union, maximum and joint-list questions therefore need
separate answers.

## Both original records

These examples retain the [two R433 targets and original
step readings](../r433/REPLAY.md#worked-narrow-records).
Keep both signed circulation changes. For A use s in
[−0.35,−0.25], ν = 0.25, N, ℓ = −0.175 and η = 0.0255.
The [negative-edge test](../r431/REPLAY.md#the-negative-edge-in-example-a)
gives `fail` for m < 0.15, cost 2 for 0.15 ≤ m < 0.2005
and an impossible target for m ≥ 0.2005. B uses the
[unresolved target above](#one-count-or-four).

Fix κ = 0.06. One pair has specified raw endpoints. The
other has exactly known magnitudes e with readings +e and
−e and no reading error. For that pair take r₊ in
[e−w,e+w] and r₋ in [−e−w,−e+w]. It enforces |z| ≤ w.
The [raw inputs](steps.csv) are

| Record | Pair with specified endpoints | Bracket | Forward | Backward | Other pair |
|---|---|---|---|---|---|
| A | (+0.17,−0.17) | [0.10,0.20] | U +0.175 ± 0.025 | U −0.15 ± 0.05 | e = 0.20, P,N |
| B | (+0.18,−0.18) | [0.15,0.25] | P +0.175 ± 0.025 | N −0.20 ± 0.05 | e = 0.10, U,U |

For A the first pair has x = 0.17−z, y = 0.17+z and
requires p ≥ x, m ≥ y. The exact pair forces m,p < 0.20.
The possible z before the extra position check are
(−0.03,0.02]. A four-count match needs z < −0.02.
At −0.02 the lowest m is exactly 0.15, so two counts work.

For B the second pair has x = 0.18−z, y = 0.18+z and
requires p < x, m < y. The exact pair forces m,p ≥ 0.10.
The possible z before the extra position check are
[−0.02,0.03]. The negative target point needs m ≥ 0.20,
hence z > 0.02. At +0.02 the upper limit on m is still
strict. One count works.

| History | w | Shared zero up to ρ = 0.02 | Shared zero above 0.02 | Separate zeros above 0.02 |
|---|---:|---|---|---|
| `A-pin` | 0.02 | 2 | 2 | Even 4 can match |
| `B-pin` | 0.02 | 1 | 1 | 4 |
| `A-open` | 0.03 | 2 | Even 4 can match | Even 4 can match |
| `B-open` | 0.03 | 1 | 4 | 4 |

In `A-interval` replace the forward endpoint by [0.15,0.20],
retain r₋ = −0.17, set κ = h and remove the position limits
on the exact pair. The zero set extends to (−0.05,0.03),
but y = 0.17+z still puts the signed change in cost strictly
above ρ = 0.02.

### Isolated contacts

Use κ = 0.04, unrestricted endpoints on the exact pair and
the [R433 contact readings](../r433/REPLAY.md#isolated-contacts)
on the other pair.

* In `A-contact`, x = 0.17, r₊ in [0.13,0.20], r₋ = −0.17.
  The backward circular reading +0.25 ± 0.38 and bracket
  [0.13,0.20] give y = 0.13 or y in [0.17,0.20].
  The upper cap excludes y = 0.20. Hence z is in
  {−0.04} ∪ [0,0.03). Only the isolated point allows
  m < 0.15. There even all four counts can agree.
* In `B-contact`, x = 0.18, r₊ in [0.15,0.22], r₋ = −0.18.
  The backward reading +0.20 ± 0.38 and bracket [0.15,0.22]
  give y in [0.15,0.18] or y = 0.22. Thus z is in
  [−0.03,0] ∪ {0.04}. Only +0.04 permits m ≥ 0.20,
  changing the least choice from one to four.

Both changes occur at **ρ ≥ 0.04**. Filling in a gap,
discarding a singleton or testing only interior points
would change the answer.

### History, target and match

In `A-stages`, κ = 0.13. The unresolved pair has x = 0.23,
r₊ in [0.10,0.23] and r₋ = −0.23. Its backward reading
−0.16 ± 0.06 gives 0.10 ≤ y = 0.23+z ≤ 0.22. Therefore
−0.13 ≤ z ≤ −0.01 and m ≥ y.

| Radius | First possible event or decision |
|---|---|
| [0,0.01) | Impossible history |
| [0.01,0.0295] | History possible, target impossible |
| (0.0295,0.03] | Target possible, two counts suffice |
| (0.03,0.08] | More positional matches, still two for the signed orders |
| (0.08,0.4] | All three signed orders can match even with four counts |

The target needs m < 0.2005 and the four-count match needs
m < 0.15. Their strict thresholds follow immediately. The
different calibration in [R433](../r433/REPLAY.md#history-target-and-saved-choice)
had the same numerical limits on **κ**. Here κ is fixed
and the varying quantity is a position radius.

### Conflicts, zero and wrap

* In `touch` two checks at magnitude 0.10 allow z in
  [0.01,0.04] and [0.04,0.06]. Only +0.04 works. Moving the
  second interval right by 10⁻¹⁸ µm gives `miss`. No common
  zero works at any radius. With separate zeros the new
  history starts at 0.04 + 10⁻¹⁸ inclusive.
* In `conflict`, the same endpoints +0.15 and −0.15 have
  P,U and U,N answers. A common zero would force the same
  steps to give opposite answers at one band. For any ρ > 0,
  choose zeros −e,+e with 0 < e ≤ min(ρ,0.02) and use
  m = p = 0.15. Both pairs fit at κ = 0.04. In
  `conflict-equal`, κ = 0 forces both zeros back to zero.
  Separate zeros cannot rescue that case.
* In `strict`, U,U at 0.15 forces m,p ≥ 0.15. The P,N
  pair has equal magnitudes 0.14+z, requiring z > 0.01,
  and its forward position caps z at 0.04 inclusive.
  In `gap`, the possible z form [−0.20,−0.05] ∪ [0.05,0.20].
* In `zero` the endpoints coincide at +0.03, so z = 0.03
  and both steps vanish. Resolving either is impossible.
  An exact zero target in that case separates with no extra
  counts. The distinct `near-zero` target uses the A shift
  range and an unresolved reading 0 ± 10⁻¹⁸. Even four
  counts can agree.
* `half-open` has r₊ = 0.4 and P forward. At zero radius
  x = h would wrap to −h. The allowed z are (0,0.20].
  With U,U in `half-unresolved`, z = 0 works with m = h.
  `half-or-ordinary` admits a forward half step at z = −0.02
  and an ordinary step at z = 0. `forward-half` permits only
  z = 0.02. `backward-half` first fits at z = −0.01.
* In `at-radius-limit`, endpoints 0.8 and 0 and magnitudes
  h force z = h. Moving both endpoints right by 10⁻¹⁸
  gives `outside-limit`. No wrap on the linear scale can
  restore the history. An input half-step reading uses −0.4.

## Reader

Run the [reader](../../../physics_first/ring_lag_zero_query.py)
from the repository root with the recorded numerical Python.
Use exact decimals or fractions. Outside a quoted pair, attach
a negative fraction to its option with an equals sign. For
each `--pair` give

    "lo hi  D+ reading+ error+  D- reading- error-  r+lo r+hi r-lo r-hi"

Use N, U, P or the full names. A half-step reading is −0.4.
Repeat the option for each observation. Omit all four raw
limits for unrestricted positions. No pairs means an empty
history. Supply `--mismatch` for your own observations.
A named example includes κ, which an explicit `--mismatch`
overrides. The first line of the calibration always shows κ.
Use `--radius` for the **circular reading error η** and
`--rho` for the **linear zero radius ρ**.

The output covers the full range of ρ with first possible
history, target and matches. The four columns give

    number of orders in the union / maximum disjoint in that graph /
    most disjoint at a single setting.

The least choice sufficient throughout is the first column
without a match, or `fail` if all four can match. Local costs
list all minima at possible settings. The saved choice defaults
to `two`. Only those counts are available in the record.
`--ids` lists the matching orders for the saved choice. The
four tile numbers in each list follow the same choice order
as the four columns. A dash means no single tile gives that
whole list. `none` next to a joint tile means no such tile.
These tile numbers refer to [tiles.csv](tiles.csv) for the
named target. The reader computes tiles for custom targets too.

* `--support` shows the entire z set for each geometry of
  the selected orders at the saved choice. Intersect with
  [−ρ,ρ] for a specified radius.
* `--rho` adds the actual edge regions and one example per
  reachable tile. Read the regions as alternatives. All
  inequalities within one region apply together. At one
  tile the columns give orders / disjoint. The example
  includes raw positions, displacements, allowed offsets
  and up to `--limit` actual order witnesses per physical
  tile, one by default. Set the limit to zero to omit only
  those order details.
* `--compare` includes the separate-zero model and the two
  edge-range controls. The latter show hypothetical settings
  without claiming calibration witnesses.
* `--edges` gives known m,p in that order.
  `--calibration` checks just the history and omits the
  target and order selection.

### The signed corner

    python -BS -m physics_first.ring_lag_zero_query --list
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --measurement combined --counts lower --rho .02 --compare --limit 0
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --measurement combined --counts lower --rho .01 --compare --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --measurement combined --counts none --rho .02 --support --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --measurement combined --counts two --rho .02 --compare --order 13285
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --measurement combined --edges .20 .10 --rho .02 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --edges .11 .10 --rho 0 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --edges .20 .08 --rho .02 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario B-shared --mismatch 1/40 --measurement combined --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario B-relaxed --measurement combined --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario B-sum --measurement combined --rho .05 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario B-reversed --rho .02 --counts lower --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario B-repeat --rho .02 --counts lower --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario B-positive --support --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario B-negative --support --compare

### Simultaneous matches

    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --rho .02 --support --limit 0
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --rho .01 --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --rho .02 --order 177
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --rho .02 --order 1577
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --horizontal known --ids --support
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --measurement combined --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --compare --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario four-counts --counts all --edges .055 .125 --rho .02 --support
    python -BS -m physics_first.ring_lag_zero_query --scenario four-repeated --counts all --rho .02 --compare --limit 0
    python -BS -m physics_first.ring_lag_zero_query --scenario four-sum --counts all --rho .075 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario different-maxima --rho .1 --ids --limit 0
    python -BS -m physics_first.ring_lag_zero_query --scenario different-lists --rho .1 --ids --limit 0
    python -BS -m physics_first.ring_lag_zero_query --scenario same-maxima --counts lower --rho .02 --ids --limit 0

### Original Narrow readings and isolated contacts

    python -BS -m physics_first.ring_lag_zero_query --scenario A-pin --measurement combined --rho .02 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario A-pin --measurement combined --rho .021 --compare --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario B-pin --measurement combined --counts lower --rho .02 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario B-pin --measurement combined --counts lower --rho .021 --compare --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario A-open --measurement combined --rho .021 --counts all
    python -BS -m physics_first.ring_lag_zero_query --scenario B-open --measurement combined --rho .021 --counts two
    python -BS -m physics_first.ring_lag_zero_query --scenario A-interval --rho .03 --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario A-contact --rho .04 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_zero_query --scenario B-contact --rho .04 --measurement combined --counts lower --support
    python -BS -m physics_first.ring_lag_zero_query --scenario A-stages --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario A-stages --rho .01 --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario A-stages --rho .0295 --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario A-stages --rho .08 --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario A-stages --rho .081 --measurement combined --counts all

### Contradictions, zero and the wrap

    python -BS -m physics_first.ring_lag_zero_query --scenario touch --calibration --rho .04 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario miss --calibration --rho .040000000000000001 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario opposite --calibration --rho .01 --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario strict --calibration --rho .01
    python -BS -m physics_first.ring_lag_zero_query --scenario gap --calibration --rho .05
    python -BS -m physics_first.ring_lag_zero_query --scenario conflict --rho 1/1000000000000000000 --calibration --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario conflict-equal --rho .4 --calibration --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario wrong-reading --compare
    python -BS -m physics_first.ring_lag_zero_query --scenario empty --rho 0 --edges 0 0
    python -BS -m physics_first.ring_lag_zero_query --scenario zero --rho .03 --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario near-zero --rho .03 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_zero_query --scenario zero-resolved --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario at-radius-limit --rho .4 --measurement combined
    python -BS -m physics_first.ring_lag_zero_query --scenario outside-limit --rho .4 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario forward-half --rho .02 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario backward-half --rho .01 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario half-open --rho 0 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario half-unresolved --rho 0 --edges .4 0
    python -BS -m physics_first.ring_lag_zero_query --scenario half-impossible --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario half-or-ordinary --rho .02 --edges .4 0 --calibration
    python -BS -m physics_first.ring_lag_zero_query --scenario half-or-ordinary --rho 0 --edges .2 .4 --calibration

### Selections, exact positions and custom observations

The first four signed queries below include actual links
and the case of a missing link. The last four commands
supply their own observations. They reproduce `B-shared`,
show the effect of closing a strict edge, fix the zero at
the midpoint of two exact positions and remove all raw
position restrictions from the original B steps.

    python -BS -m physics_first.ring_lag_zero_query --scenario B-pin --map Narrow 0 --measurement combined --counts none --rho 0 --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario B-pin --map Narrow .1875 --measurement combined --order 16435 --counts none --rho 0
    python -BS -m physics_first.ring_lag_zero_query --scenario A-pin --map Narrow .5 --measurement combined --order 19375 --counts lower --rho 0
    python -BS -m physics_first.ring_lag_zero_query --scenario A-stages --map upper 0 --measurement combined --rho .1
    python -BS -m physics_first.ring_lag_zero_query --scenario B-pin --problem original --measurement position --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario B-pin --problem original --measurement combined --horizontal known --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario fixed-22 --order 22 --rho .02 --ids
    python -BS -m physics_first.ring_lag_zero_query --scenario fixed-1893 --order 1893 --rho .02 --ids
    python -BS -m physics_first.ring_lag_zero_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --rho .02 --compare --limit 0
    python -BS -m physics_first.ring_lag_zero_query --pair ".1 .1 P .1 0 N -.1 0 .1 .1 -.1 -.1" --mismatch 0 --exact 0 --bound .2 --direction unresolved --reading .1 --radius 0 --rho 0 --compare
    python -BS -m physics_first.ring_lag_zero_query --pair "0 .4 P 0 .4 N 0 .4 .24 .24 -.16 -.16" --mismatch 0 --calibration --rho .04
    python -BS -m physics_first.ring_lag_zero_query --pair ".1 .1 U .1 0 U -.1 0" --pair ".15 .25 P .175 .025 N -.2 .05" --mismatch .001 --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --rho 0 --ids

## Independent checks

### Keep every displacement in a signed graph

The [independent calculation](../../../tests/ring_lag_zero_oracle.py)
keeps m,p, both true magnitudes for **every** observation
and a shared z or all the individual zᵢ. It uses [direct
circular tests](../../../tests/ring_lag_steps_oracle.py)
at reading and bracket endpoints and in every intervening
gap. Take products of those components and split the forward
half step. This route does not eliminate either step before
combining the observations.

Make a vertex for each sign of every coordinate and one
vertex 0. Write v(−i) = −v(i). For each bound

    v(i) − v(j) ≤ c

insert j → i and −i → −j, both of weight c. Carry the
strict flag for <. This handles sums by reversing the sign
of one variable. For example the upper forward position
uses x minus (−z), while the upper backward position uses
z minus y. Start with the supplied edge constraints and
each zero bounded by h.

Compute all shortest paths D(i,j) with rational lengths
and a flag. At equal length a strict path wins. A concatenated
path is strict if either part is strict. With a common
denominator, store twice the integer distance minus one for
a strict bound. Summing two odd values requires adding one
back to mark strictness only once.

A negative cycle or a strict zero cycle contradicts the
inequalities. Conversely, in their absence one can reduce
every strict weight by the same sufficiently small positive
quantity. There are finitely many simple cycles, and each
with any strict term has positive slack. Ordinary shortest
path potentials then solve the tightened constraints. If
w is such a potential, so is the reflected potential
−w(−i) by the mirror arcs. Their average gives a valid
signed assignment, with 0 fixed at zero. Thus a successful
graph test really gives a simultaneous fit.

### Add the radius without scanning it

Any added upper bound v(i) ≤ bᵢ is the pair of arcs
0 → i and −i → 0 of weight bᵢ. Lower limits use the
opposite vertex. A newly forbidden simple cycle must go
through vertex 0. It can use at most two new arcs. The
complete tests, using the **original** graph distances, are

    bᵢ + D(i,−j) + bⱼ ≥ 0       for every i,j, allowing i = j.

Require a positive sum if either added bound or the shortest
path is strict. A cycle using just one new arc is covered
by i = j. The old path via 0 has length at most twice the
one-sided return distance, by reflection. Conversely any
failed test gives a forbidden closed walk and therefore a
forbidden cycle.

For a tile take bᵢ equal to its signed upper bounds on m,p
and use bᵢ = ρ at **both signs** of every zero. The tests
contain 0, 1 or 2 copies of ρ. Reject a false constant.
The remaining lower limits on ρ and 0 give a single first
radius with its exact flag. Remove thresholds outside [0,h]
and take the earliest branch. For a fixed shared zero
replace its two signed upper bounds by +z and −z. This
gives the [entire zero intervals](zeros.csv). For a point
on any of the remaining axes insert its two exact bounds.
This independently describes the full joint regions.

For an upper limit on a signed coordinate v(s), its exact
supremum is D(−s,s)/2 with the shortest path's flag. Adding
the return arc from s to −s tests the proposed lower bound
directly. An excluded supremum can be approached from below.
After inserting upper bounds bᵢ, provided the system remains
feasible, the new supremum is

    min( D(−s,s)/2,  minᵢ [bᵢ + D(i,s)] ).

Indeed the shortest path either avoids the new arcs or
passes through 0. By reflection the best cost on each
side through 0 is the same. It is the smaller of D(0,s)
and the indicated minimum over i. The old direct bound
already covers the route through 0 without new arcs.
Tied paths keep strictness. With radius arcs only, the
second term is ρ plus a constant. Negating the coordinate
gives its infimum. These formulas check the two interval
controls without using the production side tests. For
closed intervals ignore unattained edge limits only after
requiring a true fit at that radius.

The graph comparison checks inclusion in both directions
for whole unions of regions in two or three coordinates.
To test a candidate outside a union, require it to violate
at least one row in each alternative. First drop entailed
rows and disjoint alternatives. An alternative entailed
in full leaves no outside point. Split the remaining test
by the **first** violated row, keeping preceding rows true.
Negate < to ≥ and ≤ to >. The same signed graph tests each
resulting conjunction. Deduplicate identical alternatives.
This keeps open faces and isolated points while avoiding
repeated work where exclusions overlap. A regression test
uses six overlapping open half spaces covering a cube
except for a single point.

### Absolute marks and position checks

The [archive tests](../../../tests/test_ring_lag_zero_archive.py)
use [absolute mark cycles](../../../tests/ring_lag_plan_cycles.py).
Start with both explanations on the actual grid. Split at
true center, spacing, wrap, category, bound and reading
contacts. For each explanation retain its bits for possible
common records at true offsets satisfying the observation.
Intersect the two bit sets **at one band**. This preserves
each common saved assignment. Taking a union over bands
before that intersection can combine incompatible settings.

An independent edge grid takes every singleton and every
open gap of the resulting absolute cuts. On each rectangle,
test the raw graph for the first radius. Group by the actual
four lists, keeping impossible targets separate. Check
all the production tiles as well, including their exact
boundary flags. The two partitions give the same answers,
thresholds and intervals. Reconstruct the support of each
match from the absolute rectangles, independently of the
production tiles. Test simultaneous attainment again by
intersecting the zero sets.

At each saved radius compare the **whole** edge regions to
the graph description. Check all raw endpoints, both step
magnitudes, cap, directions, circular readings, zero radius
and equality of the shared zeros. Additionally use the
[direct position formula](#a-direct-check-at-a-known-band)
for every distinct saved edge pair, including hypothetical
controls, and the nine pairs on {0,h/2,h}² per history.
Compare its entire shared zero set and both first radii
with the graph. This tests a known band even if it is
incompatible with the history.

The [ordinary tests](../../../tests/test_ring_lag_zero.py)
also compare the full three-coordinate regions with and
without supplied edges, recover the unrestricted limit at
additional κ values, and test tiny gaps, half steps, invalid
inputs and the reader.

### Matching and cover certificates

Retain the [R432 groups](../r432/groups.csv) reconstructed
from the earlier studies. Each group includes its list of
order IDs, a matching and a vertex cover. The vertices are
the two sides of the comparison problem on the same map.
For the surviving pairs the incompatible vertices are
distinct. One edge per distinct accurate vertex gives a
matching. All the accurate vertices used give a cover of
the same size. Check the saved matching for disjointness
and the saved cover against every edge, including covers
that use both sides. This certifies both bounds. Preserve
the map in the vertex identity and treat relative orders
as the same underlying comparison where appropriate.

The archive verifies all 3,344 earlier certificates for
38 lists in 88 selections, the eligible populations,
signed products, order identities and 8,976 earlier minimum
rows. Every **individual** list needed for the 43 histories
has one of those 38 certificates. A new combination of four
lists need not have an earlier profile. Look up the four
graphs separately for each union and for **every local
tile**. The general reader computes directly from the
selected orders and does not assume that the list has an
archived number.

On a radius interval, take the largest local matching for
each choice. Its tile gives the lower bound. All the local
covers give the upper bound. Test separately for equality
of the whole order lists and simultaneous attainment of all
four maxima. Repeat within each map and overall using the
same tile index for every map at a setting. Adding maxima
from different settings on different maps would not prove
attainment. For [the 26-order example](#twenty-out-of-twenty-six)
the all-map certificates for tiles 4 and 5 and the union
are 1534, 1547 and 1539. They give 16, 20 and 26 respectively.
Only the first two are needed to reach the stated maxima
on the two successive ranges.

### Extended checks

The [extended suite](../../../tests/check_ring_lag_zero.py)
uses seven families. These finite cross-checks exercise the
continuum proofs. They do not model a distribution of
measurement errors.

* **Endpoints.** Enumerate all closed forward and backward
  raw intervals with ends on the 0.2 µm lattice from −h to
  2h and −2h to h respectively. Use all nine direction pairs,
  three κ values, the full bracket and readings 0 ± h.
  Try the nine lattice bands. With those bands the component
  bounds are lattice values. The direct position formula
  puts every z cut on a half tick. Test each such point and
  each intervening quarter tick. At these z the magnitude
  limits lie on quarter ticks. The closed difference bound
  shifts them by an integral number of ticks. A feasible
  x can therefore be chosen at a contact or halfway between
  consecutive quarter ticks, and y can be chosen on that
  same eighth-tick grid. For the latter, an endpoint from
  x ± κ is included, or a strict original quarter-tick
  endpoint can be avoided by one eighth tick. Enumerate
  x and y directly using integer coordinates, then read
  directions and compare the entire z sections. This gives
  3,238,704 decisions on 21,168 histories.
* **Ranks.** Use all 10,804 earlier weak orders of the six
  bracket and circular reading endpoints, nine direction
  pairs and κ = 0,h/3,h. Vary raw interval patterns across
  these regular representatives. Compare full signed
  regions for both models on 291,708 histories. The weak
  orders classify the earlier window contacts only.
* **History.** Check every unordered pair with repetition
  from 72 observations, at κ = 0,h/4,h. Among 7,884 cases
  2,666 have a shared fit and 3,416 fit with separate zeros.
  Separate zeros give an earlier onset in 763, including
  750 that have no common fit at any radius.
* **Cross.** Combine all 43 histories with the 231 R431
  targets. Check all four models, every tile and every
  distinct answer on the absolute cells. Read each exact
  event and a point inside each intervening gap.
* **Spacings.** Use 4,096 deterministic histories with
  uneven rational spacings, known contacts, repeats,
  gaps of 10⁻¹⁸ µm and displaced endpoints. Repeat the
  region and threshold comparisons. Pin the supplied
  band in every eighth history as an additional test.
* **Marks.** Keep all 106,025 [absolute settings](../../../tests/ring_lag_edges_cycles.py)
  used for the R433 construction check. Give each of three
  opposite pairs raw positions around a known zero, using
  the unequal magnitudes at the centers of the two step
  readings. Recover that setting without supplying the
  edges to the calibration. Also test every reachable
  tile at its radius. Read the 28 geometry and count
  decisions per setting. For each match check the marks
  in both orders, including extra matches at their own
  actual bands. Never require one fictitious band for
  the union.
* **Reader.** [Parse the output](../../../tests/ring_lag_zero_reader.py)
  in all 88 scopes and at all four saved choices. Test
  every sample radius for the overall selections and
  cycle through the radii for the individual maps. Read
  the full timeline each time. Check thresholds, flags,
  minimum costs, local and union lists, matching counts,
  zero sets and assignments. Re-read all printed examples
  for the overall paired selections including reversals
  and signed products. The suite covers 21,856 queries
  and 253 calibration-only cases.

The [verification record](resources.txt) gives all part
timings, counts and transcript digests.

## Reading the tables

Use exact fractions. Each interval has lo, hi, left, right.
A 1 includes that end. In the threshold columns `>=` includes
the printed radius, `>` excludes it and `never` includes no
radius through h. `no link` means there is no eligible signed
comparison in the selection. Modes are `shared`, `separate`,
`tight`, `closed`. The 18 tables contain 50,137 data rows.

| Inputs and checks | How to read them |
|---|---|
| [cases](cases.csv) | The 43 histories and targets, one fixed κ per history |
| [steps](steps.csv) | The 66 pairs in observation order, including raw endpoint bounds |
| [windows](windows.csv) | 197 bracket and circular reading components before testing directions and raw positions. The common window is the intersection for equal steps. |
| [scopes](scopes.csv) | 88 selections. Two problems × eleven map selections × two measurement choices × two horizontal assumptions. Eligibility precedes the movement and alignment restrictions. The explicit IDs are survivors of those restrictions. |
| [unrestricted](unrestricted.csv) | 301 checks against the R433 history and sample numbers. All four modes checked at ρ = 0 and h. Reachability stays constant in ρ within each mode. The table gives the shared result. |

| Exact results for every radius | How to read them |
|---|---|
| [tiles](tiles.csv) | 165 rectangles, their feasibility at the target, four geometry lists, costs and first radius in each model |
| [zeros](zeros.csv) | 740 components of actual shared zero sets for the history, target, tile or match. No rows for an empty set. Clip by [−ρ,ρ]. |
| [orders](orders.csv) | 1,204 geometry rows. The four first-match conditions apply to each listed order under its eligibility and alignment conditions. Signed IDs and links correspond in order. |
| [onsets](onsets.csv) | 15,136 rows giving the first history, target and matches by scenario, mode and scope |
| [ranges](ranges.csv) | 318 reachability intervals with tile numbers, state, union lists and costs. The joint column names a tile attaining the unfiltered union when one exists. |
| [by_map](by_map.csv) | 21,296 rows for the 242 possible-target intervals across the 88 selections. Use scenario, mode, interval and scope. |

For `by_map`, read every vector in 0,1,2,4 order. `groups`
points into [R432 groups](../r432/groups.csv) for the four
**union** graphs. `orders` and `disjoint` are their sizes and
disjoint counts. `attainable` gives the four actual maxima.
`full_tiles` gives a tile attaining each whole list or 0
if none does. `best_tiles` gives one attaining each maximum.
A blank `joint_lists` or `joint_maxima` in an eligible row
means no single tile achieves that joint condition. The
remaining columns give the least choice sufficient throughout
and all local costs. Use the same scope and the geometry list
of each reachable tile to retrieve its local graph and cover.
For `no link` the graph references remain but the decision
and witness vectors are empty.

| Samples and witnesses | How to read them |
|---|---|
| [summary](summary.csv) | 1,012 rows. Use scenario, sample and mode to locate a radius, reachability interval and union. All four modes use the same sample grid within a scenario. |
| [bands](bands.csv) | 857 edge regions at the sampled radii. Apply each printed upper bound to the signed expression named by the column. For example `neg_m` with `<=-1/10` requires m ≥ 0.10. Blank means no row. Take the union of the regions. |
| [pieces](pieces.csv) | 2,231 representative m,p pairs, one per reachable tile. Add tile to the sample key. Only the shared physical model has a single zero field here. |
| [assignments](assignments.csv) | 1,789 physical observations. Add pair to the piece key. Check z, r₊, r₋, magnitudes, difference, wrapped offsets and errors. |
| [offsets](offsets.csv) | 975 actual allowed target intervals at the physical sample points |
| [results](results.csv) | 3,348 rows. Add choice to the piece key. Read geometry and witness numbers in parallel. |
| [witnesses](witnesses.csv) | 371 distinct mark assignments. Join by witness ID. Check its direction and errors at each use. Read only the fields retained by that choice. |

Each radius grid includes 0, h, every tile entry radius
across the four modes and a point inside every intervening
gap, plus worked contacts. The [builder](../../../physics_first/ring_lag_zero_check.py)
and [figure check](../../../physics_first/plot_ring_lag_zero.py)
require the actual records and certificates. Sampling
illustrates the exact intervals. It does not set their ends.

## What is hardest to do in water?

**Production.** Do the gap, tilt, circulation and core
profiles repeat together at the same age across launches?
The [modeled 9 mm comparison](../OVERVIEW.md) still leaves
the enclosed area growing at 0.50 mm²/s despite 8.28 mm²/s
less spreading. There is no new evidence here about the
launches or later evolution.

**Measurement.** Do the independent zero checks through the
filled tank refer to one stable physical position over the
history? Save the original coordinate scale, both endpoint
intervals, all zero readings with their uncertainties, times,
directions of approach, step brackets and circular readings.
Keep the same phase convention. An uncertainty in the
coordinate of that physical zero constrains the two steps
in opposite ways. It does not translate either target grid.

There is a quick check before using directions or readings.
For one pair the zero must lie in

    [A−uₛ, B−l] ∩ [C+l, D+uₛ] ∩ [(A+C−κ)/2, (B+D+κ)/2].

This is the [fixed-band calculation](#a-direct-check-at-a-known-band)
with just the two identical brackets. Intersect across the
history and with all independent zero checks. An empty
intersection contradicts the common-zero model already.
A nonempty intersection leaves the full calibration and
target tests to do. It cannot prove physical stability.

In particular, two positions checked at separate times
might each be plausible while their joint use changes the
minimum from four counts to one. Preserve the sequence so
a common zero can be challenged by timed checks. Compare
both approaches for hysteresis. Check drift, horizontal
alignment and independent redrawing separately. The [R433
error bound](../r433/REPLAY.md#what-is-hardest-to-do-in-water)
still applies to a single pair. An error affecting only
the zero enters twice, while a common translation of all
three positions cancels. These are model consequences.
They establish no accuracy, probability or equipment
tolerance in water.

## Clean replay

Before new science verify 45,109 entries and 29 separate
R374 interruption hashes. Reproduce [R433](../r433/REPLAY.md#clean-replay)
from a fresh export including its 26 extended checks and
64 reader commands. For R434 use a fresh disk export containing
the results here. Run each command **separately in order**
from its root. The [driver](replay.sh) uses the [common
setup](../r387/phases.sh). Set WATER_PYTHON, WATER_SCIPY_PATH
and WATER_PLOT_PYTHON as needed for the [recorded environment](resources.txt).
Use one numerical thread, disk scratch, 1,536 MiB address
space and 420 s per command and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r434/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r434/replay.sh maps
    timeout 420 bash docs/physics-first/r434/replay.sh traces
    timeout 420 bash docs/physics-first/r434/replay.sh comparisons
    timeout 420 bash docs/physics-first/r434/replay.sh response
    timeout 420 bash docs/physics-first/r434/replay.sh rounding
    timeout 420 bash docs/physics-first/r434/replay.sh recording
    timeout 420 bash docs/physics-first/r434/replay.sh starts
    timeout 420 bash docs/physics-first/r434/replay.sh intervals
    timeout 420 bash docs/physics-first/r434/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r434/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r434/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r434/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r434/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r434/replay.sh lag_band
    timeout 420 bash docs/physics-first/r434/replay.sh lag_report
    timeout 420 bash docs/physics-first/r434/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r434/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r434/replay.sh lag_mismatch
    timeout 420 bash docs/physics-first/r434/replay.sh lag_zero
    timeout 420 bash docs/physics-first/r434/replay.sh tests

Require 45,109 prior entries, 29 interruption hashes, 1,452
inputs and 37 result hashes before and after each of the 21
phases. Keep 2,590 prerequisite tests, 567 earlier products,
the 13 direct R375 and R376 tables and the R405 primal and
dual audit. The 18 new tables and [figure](lag_zero.png)
bring the total to 586 products. Repeat the prerequisites
with 76 new tests for 2,666 targeted tests. Run groups of
2,056, 46, 54, 55, 52, 60, 64, 71, 65, 67 and 76 tests in
separate processes to release caches.

Run all 32 extended parts separately under the same limits
using the numerical Python with the standard library and
`ulimit -v 1572864`. Numbered parts partition a family by
the zero-based index modulo its part count. Sum each key
across parts and compare with the [recorded totals](resources.txt).

    timeout 420 python -BS -m tests.check_ring_lag_zero endpoints
    timeout 420 python -BS -m tests.check_ring_lag_zero ranks0
    timeout 420 python -BS -m tests.check_ring_lag_zero ranks1
    timeout 420 python -BS -m tests.check_ring_lag_zero ranks2
    timeout 420 python -BS -m tests.check_ring_lag_zero ranks3
    timeout 420 python -BS -m tests.check_ring_lag_zero ranks4
    timeout 420 python -BS -m tests.check_ring_lag_zero history
    timeout 420 python -BS -m tests.check_ring_lag_zero cross0
    timeout 420 python -BS -m tests.check_ring_lag_zero cross1
    timeout 420 python -BS -m tests.check_ring_lag_zero cross2
    timeout 420 python -BS -m tests.check_ring_lag_zero cross3
    timeout 420 python -BS -m tests.check_ring_lag_zero cross4
    timeout 420 python -BS -m tests.check_ring_lag_zero spacings0
    timeout 420 python -BS -m tests.check_ring_lag_zero spacings1
    timeout 420 python -BS -m tests.check_ring_lag_zero spacings2
    timeout 420 python -BS -m tests.check_ring_lag_zero marks0
    timeout 420 python -BS -m tests.check_ring_lag_zero marks1
    timeout 420 python -BS -m tests.check_ring_lag_zero marks2
    timeout 420 python -BS -m tests.check_ring_lag_zero marks3
    timeout 420 python -BS -m tests.check_ring_lag_zero marks4
    timeout 420 python -BS -m tests.check_ring_lag_zero marks5
    timeout 420 python -BS -m tests.check_ring_lag_zero marks6
    timeout 420 python -BS -m tests.check_ring_lag_zero marks7
    timeout 420 python -BS -m tests.check_ring_lag_zero marks8
    timeout 420 python -BS -m tests.check_ring_lag_zero marks9
    timeout 420 python -BS -m tests.check_ring_lag_zero marks10
    timeout 420 python -BS -m tests.check_ring_lag_zero marks11
    timeout 420 python -BS -m tests.check_ring_lag_zero marks12
    timeout 420 python -BS -m tests.check_ring_lag_zero marks13
    timeout 420 python -BS -m tests.check_ring_lag_zero marks14
    timeout 420 python -BS -m tests.check_ring_lag_zero marks15
    timeout 420 python -BS -m tests.check_ring_lag_zero reader

Repeat all 75 [reader commands](#reader) in order with the
same limits. For the transcript digest prepend to each
standard output a UTF-8 line containing a dollar sign, one
space, the unindented command exactly as printed including
its quotes, and LF. Concatenate without extra separators
and take SHA-256. Also check the digest of the concatenated
standard outputs alone in the same order.
