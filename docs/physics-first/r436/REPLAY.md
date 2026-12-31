# What can independent readings of the zero guarantee?

[Report](../RING_LAG_READINGS.md) · [Figure](lag_readings.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

**Scientific R436 · Request R451.** How large could the
biggest step of the physical zero have been? If we answer
that question exactly, can we safely discard the original
readings when we decide which counts suffice?

Keeping a correct upper bound on motion is conservative.
It can lose a guarantee. In [Narrow B](#the-informative-check),
with both signed changes in circulation, the lower facing
count alone works through a reading error of 0.020 µm.
Keeping just the sharp bound reduces that margin to
0.005 µm. With the middle reading alone, the margin is
still 0.020 µm. With the four other readings alone,
even zero reading error leaves a four-count requirement.

* [Fixed record](#what-the-record-contains) and [fixed
  calibration](#independent-zero-readings) define the
  one varying quantity ε.
* [Sharp upper bound](#the-largest-change-over-all-fits)
  and [first possible match](#first-history-target-and-match)
  give exact rules, including open ends.
* [Worked records](#the-informative-check) cover both Narrow
  examples, [one band](#one-band-for-both-checks), [an
  excluded limit](#why-contact-matters), [the strict
  corner](#the-narrow-b-corner) and [a simultaneous
  maximum](#sixteen-twenty-or-twenty-six).
* [Reader](#reader), [table guide](#reading-the-tables),
  [independent verification](#independent-checks) and
  [clean replay](#clean-replay) give the evidence.
* [Water questions](#what-is-hardest-to-do-in-water)
  distinguish the launch from the measurement.

## What the record contains

First recover [R435](../r435/REPLAY.md). The [reconstruction](../../../physics_first/ring_lag_readings_inputs.py)
checks 1,531 inputs and reconstructs the 20 R435 tables
with 60,671 rows field by field. Keep the [ten modeled
velocity maps](../r379/REPLAY.md#recover-the-measurement-first)
at a 9 mm gap, their placements, averaging widths and
point repeats. Keep five positions per outline, both
origins, the 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances.

### Two questions within a map

An accurate pair of tracings puts both estimates of the
initial slowing of spreading within 1% of its modeled
value. For an incompatible pair no one slowing can fit
both to that accuracy, including the numerical uncertainty.
Can an incompatible pair and an accurate pair leave the
same record? When the original is known, could a miss and
a moved pass look alike with that original first?

| [Comparison](../r395/REPLAY.md#two-disjoint-groups-at-a-time) | Kept | Excluded | Eligible orders before positions | With signed changes required |
|---|---|---|---:|---:|
| Pairs | 146 incompatible and 1,023 accurate | 1,831 others | 14,925 × 2 | 377 |
| Identified original | 100 misses and 138 moved passes | 2 open readings and 10 unchanged originals | 1,380 | 49 |

For pairs use both relative orders. A reversal exchanges
the ends on both sides together and negates all four
movements and both signed changes in circulation. Keep
the counts and exchange the start and end marks. For the
identified-original problem keep drawing 0 first.

Preserve all [31,230 order identities](../r405/orders.csv),
the [common numerical assignments](../r397/REPLAY.md) and
[joint products, residuals and exclusions](../r398/REPLAY.md).
The starting heights and movements leave 66 possible orders
in [seven geometries](../r432/geometry.csv) for pairs and
none for identified originals. Requiring both signed changes
leaves these three disjoint orders in geometry 1425. Each
has the same positional test under either horizontal assumption.

| Narrow map width (mm) | Order | [Signed link](../r432/circulation.csv) | Joint products |
|---:|---:|---:|---|
| 0 | 13285 | 76 | 1/1 and 1/2 |
| 0.1875 | 16435 | 76 | 1/1 and 1/2 |
| 0.5 | 19375 | 69 | 1/1 and 1/2 |

### Marks, directions and circular readings

Except where marked otherwise, lengths are in µm. Retain
the [same phases and signs](../r435/REPLAY.md#what-the-record-contains).

    δ = 0.8                  h = δ/2 = 0.4             g = 0
    mark(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u)             distance(t,r) = |wrap(t−r)|

Use ties up and reuse. Each explanation has its own
stationary grid with facing and far phases u and v,
and its own s in the same closed [a,b] within [−h,h].
Keep −h and h as different possible shifts. Both centers
are at −s. The horizontal phase applies to both sides.
Known alignment also shares it between explanations.
Hidden alignment lets the two explanations differ.

Save both starting heights and the signed horizontal and
vertical movements on each side, facing first. The three
reference marks on a side lie at −1−s, −s and 1−s.
Differences of successive indices give the two counts.
Here are the only nested choices.

| Column | Extra reference counts | Cost |
|---|---|---:|
| `none` | None | 0 |
| `lower` | Lower facing | 1 |
| `two` | Lower facing and upper far | 2 |
| `all` | Lower and upper on both sides | 4 |

Use only the column actually saved to decide an existing
record. In the combined measurement also use both signed
changes in circulation. Entries in other columns describe
what that choice would have done.

The target gives a true bound ν, a direction, a circular
reading ℓ in [−h,h) and closed circular error η, with
ν and η in [0,h]. In each explanation the **same** true
offset λ must meet all three requirements.

    |λ| ≤ ν             distance(λ,ℓ) ≤ η
    N   negative        λ < −m
    U   unresolved      −m ≤ λ ≤ p
    P   positive        p < λ

The explanations can have different λ. Both use **one**
band [−m,p] including its ends, with m,p in [0,h]. Keep
this band through every calibration check. Known values
of m,p are additional constraints. The same condition
applies when testing whether matches on several maps can
occur together.

## Independent zero readings

At check i, zᵢ is the position of the physical zero on
a *linear* scale used for two opposite steps. Each check
has its own two closed raw endpoint intervals. The same
zᵢ applies to both steps. Suppress i within a pair.

    A ≤ r₊ ≤ B                 C ≤ r₋ ≤ E
    x = r₊ − z                 y = z − r₋
    0 ≤ l ≤ x,y ≤ uₛ ≤ h       |x−y| ≤ κ
    distance(+x,ℓ₊) ≤ η₊       distance(−y,ℓ₋) ≤ η₋

Keep the common bracket [l,uₛ] of that pair. Test the
specified directions at wrap(+x) and wrap(−y). Both
half steps give −h. Neither the raw endpoint coordinates
nor z wrap. The direction and grid phase references stay
fixed as z moves.

Keep the finite list in acquisition order. A repeat is
a new observation with its own endpoints, zero and place
in the list. Fix ρ and κ in [0,h]. At a predetermined
subset of the checks supply independent modeled readings
cᵢ in [−ρ,ρ] of that **same** zero. Impose

    −ρ ≤ zᵢ ≤ ρ           at every check
    |zᵢ − cᵢ| ≤ ε          only where cᵢ was supplied
    0 ≤ ε ≤ 2ρ            common closed error allowance.

Only ε varies. The [examples](../../../physics_first/ring_lag_readings_cases.py)
fix c before testing the target. There is no path, speed,
bias, approach effect or probability model. Independence
here means each error can take any value in its allowed
interval, subject to all the physical observations. Raw
brackets, directions, mismatch, zero radius and circular
errors remain in force. An omitted cᵢ allows the entire
radius before applying the rest of the calibration.
A reading of 0 with zero error fixes zᵢ exactly.

The first 72 histories retain the [R435 inputs](../r435/cases.csv)
and put cᵢ = 0 everywhere. Additional cases omit, displace
or reverse readings and test isolated and strict limits.
[Cases](cases.csv) and [step rows](steps.csv) specify all
98 histories, including the empty one. A blank reading
means unobserved.

### Four uses of the same calibration

Define D to be the largest |zᵢ₊₁−zᵢ| in a fit. Use D = 0
for fewer than two checks. For a feasible history let
B(ε) be the supremum of D over **all** its sequences and
bands, with a flag for whether any fit reaches it. Do
this before applying the target. Write S(ε) for the
bound from reading intervals alone.

| Mode | Calibration used in the target test |
|---|---|
| `readings` | Retain each reading and its own inequality. No external motion limit. |
| `sharp` | Drop the readings. Require D ≤ B if attained, D < B otherwise. |
| `closed` | Drop the readings. Require D ≤ B even at an open end. |
| `intervals` | Drop the readings. Require D ≤ S. |

All three controls first require the original calibration
to be feasible at this ε. Each then uses the original
[R435](../r435/REPLAY.md#the-exact-sequence-test) raw
observations, ρ, κ, order, given edges and common band.
A control can supply a real sequence that misses one or
more of the discarded readings. Its decision measures
what follows from the weaker information.

If no readings are present, or at ε = 2ρ, every position
in the radius meets every applicable reading. All modes
recover R435 at Δ = 2ρ. Even a smaller sharp limit in
this situation already holds for the full set of histories.
The [endpoint comparison](endpoints.csv) checks this on
every example. With ρ = 0 there is just one error value.

## The largest change over all fits

### Start with independent intervals

At a measured check intersect [−ρ,ρ] with [cᵢ−ε,cᵢ+ε].
At an unmeasured check take [−ρ,ρ]. Write [Lᵢ,Uᵢ] for the
result. The exact answer from these intervals alone is

    S(ε) = maxᵢ max(Uᵢ₊₁−Lᵢ, Uᵢ−Lᵢ₊₁)

or 0 without a transition. Both ends are closed and the
intervals alone permit those two endpoints simultaneously.
In particular, two readings of 0 give 2 min(ε,ρ), and a
pair of missing readings gives 2ρ. The complete history
can exclude just the endpoint, reduce the number, or even
be impossible. S remains defined when the history fails.
No motion guarantee is reported from a failed history.

### Keep a common band

The [calculation](../../../physics_first/ring_lag_readings.py)
uses [two-term inequalities](../../../physics_first/ring_lag_zero_constraints.py)
with rational coefficients and exact strictness. First
split the two circular windows at the wrap and separate
the positive half step. In an ordinary forward component
require x ≤ p for U, x > p for P. At x = h require
x ≤ m for U, x > m for N. The backward test always
uses y ≤ m for U, y > m for N. Remove impossible directions.

For each combination of windows, insert the raw endpoint
rows, both mismatch inequalities and the direction tests.
Use [R434's elimination](../../../physics_first/ring_lag_zero.py)
of x and y. Add ±z ≤ ρ and, if measured,

    z − ε ≤ c            −z − ε ≤ −c.

Every row is an upper bound, strict or weak, on the sum
of at most two signed coordinates. Combine every lower
bound on the coordinate being removed with every upper
bound. Either strict row makes their comparison strict.
Cancel opposites and halve repeated terms, including
their right sides. A false constant makes the component
empty. These comparisons are sufficient because the
remaining possible values of that coordinate form an
interval with the specified ends. Take the union over
components, retaining isolated points.

Eliminate the local z of each pair before intersecting
all its alternatives with the running feasible set in
(m,p,ε). Include the original edge square or fixed point
and the closed ε domain. Keep overlapping alternatives
as a union. It is safe to remove duplicates, infeasible
components and literal inclusions. The [complete result](constraints.csv)
is a set of inequalities for each surviving component.
Every feasible point of a component remains feasible
at every larger ε in the domain. All reading rows relax.

For a single position put that pair back into the full
region. For a change put **both** neighboring pairs back,
using z for the first zero and w for the second. Give
each its own window choice. This is exact even if earlier
simplification discarded an alternative. At a fixed
(m,p,ε) every other observation already has a fit and
the restored checks can use any of their individual
fits there. There is no other constraint on motion.
Project out m and p only **after** this intersection.
The result is a union of regions in (z,w,ε).

### A sharp signed bound on one component

First fix ε where a component is nonempty. For w−z
let a = inf z and b = sup w from its two individual
projections. Denote any explicit upper bound on w−z
by d. In that component

    sup(w−z) = min(b−a, d)

with the d term omitted when absent. There can also be
bounds on z+w and on z−w. Here is why the formula works.

1. Set aside the upper bound on w−z for a moment.
   The corner (a,b) obeys every other weak inequality
   and the weak forms of the remaining strict ones.
   An upper bound on z+w holds by approaching w = b and
   decreasing z to a. A lower bound holds by approaching
   z = a and increasing w to b. Bounds on z−w and the
   individual coordinates hold as well. When both
   individual endpoints are included, this argument
   uses actual points and respects every strict bound
   just considered.
2. If b−a is below d or d is absent, this puts the
   corner in the closure of the full component. At a tie,
   equality requires both individual endpoints and the
   explicit cap to include it. If either endpoint is
   missing, equality at b−a is impossible.
3. When d cuts off that corner, join any actual point
   to (a,b). Up to the first intersection with w−z = d
   all other inequalities hold, strictly wherever required.
   An included d can be reached, an open d approached.
   In every closure argument, a segment from an actual
   point gives feasible points arbitrarily near the limit.

Exchange z and w for the opposite sign. The proof is
local to **one** component. Taking endpoints across
components, or before imposing the common band, need
not work.

### The complete upper profile

In the projection onto one signed coordinate and ε, an
upper bound has the form a or a+ε. Only the reading
inequalities mix ε with another coordinate and each
has coefficient −1 on the left. Eliminating coordinates
preserves the two-term form. Two such ε terms combined
without another coordinate give a limit on ε alone.
An explicit difference bound is constant. Thus for one
orientation in one component the answer is

    minⱼ (aⱼ + bⱼ ε)         bⱼ in {0,1,2}

starting at that component's first feasible ε, which
may be open. At the minimum **every** tied bound must
include equality to attain it. For the whole history
take the maximum over both signs, all adjacent pairs
and all active alternatives. At that maximum **any**
tied alternative that attains it suffices. A finite
maximum commutes with the supremum over fits. The other
changes need not reach their separate extrema together.

The [profile routine](../../../physics_first/ring_lag_readings_bounds.py)
uses component entries, 0, 2ρ and all intersections of
distinct slopes. It examines each exact event and each
open interval between events. Branch availability and
the ordering of lines are constant on the open intervals.
The [profile rows](profiles.csv) give the winning formula,
contact, transition and sign on the entire domain.
The numerical bound is nondecreasing as ε increases.
An activation may change the value abruptly or just
change contact. A missing initial segment means the
history is infeasible there.

To test an externally specified **closed** cap Δ₀, a
feasible history certifies it precisely when B ≤ Δ₀.
For a strict requirement D < Δ₀, equality B = Δ₀ works
only when B is unattained. These two answers differ even
when the numerical value of the supremum stays fixed.

### Construct actual fits

At fixed ε and a named winning transition, impose the
oriented lower bound equal to B if attained. Otherwise
require the oriented change to exceed B−τ for any
positive rational τ. Restore the two checks in the
full band region and solve. Pick m from its projection,
then p from its section at that m, then z and w in
their successive sections. Each other zero can be
chosen from its own set at that **same** band. Recover
x,y from the original windows and raw intervals with
the mismatch cap. Finally set r₊ = z+x and r₋ = z−y.
This constructs an actual whole-history fit, including
all raw positions.

A different question asks for the **smallest possible**
D. At a specified ε insert every reading before applying
the [R435 recurrence](../r435/REPLAY.md#unknown-edges-and-all-changes-at-once).
For a candidate cap Δ at fixed m,p, widen the reachable
position intervals at check i by Δ at both ends, keeping
their contact flags. Intersect with the allowed sets at
i+1. Trace back through the nonempty sets to choose one
sequence. For unknown m,p keep those coordinates through
the recurrence and eliminate the earlier zero at each
step. The resulting linear inequalities give the infimum
and whether it can be reached.

The [motion table](motion.csv) distinguishes these two
ends. A smallest feasible cap given by a strict inequality
has no minimum. The [fits](fits.csv) and [raw observations](extremes.csv)
attain included ends or come strictly within 10⁻⁶ µm of
an excluded end. That distance is used only for examples.
The proof and all thresholds are exact. The checks also
exercise much smaller positive distances.

## First history, target and match

The [comparison](../../../physics_first/ring_lag_readings_audit.py)
uses [R431's inverse construction](../r431/REPLAY.md)
on the edge square. A tile is a rectangle with specified
open and closed sides. Throughout a tile, target feasibility
and all four lists of matching geometries are constant.
The actual admissible offsets and the phases witnessing
a match can change within a tile.

### With the readings

Intersect each whole-history component in (m,p,ε) with
the tile. Retain even tiles where the target is impossible.
Project onto ε. The first nonempty interval gives the
threshold and its contact. When several alternatives have
the same lower limit, any one containing the limit suffices.
Use `never` for no solution. A later increase in ε preserves
the entire earlier fit.

### Keeping only a bound

First get the [R435 threshold](../r435/REPLAY.md#when-each-answer-becomes-possible)
on D for this tile, with no independent readings. Write d
for the infimum and retain whether a fit has D = d. Suppose
the upper end supplied by the history at ε is B. Reach
the tile precisely if a history exists, the tile has a
finite d and

    B > d       or       B = d and both ends include equality.

The criterion compares two different sets of sequences.
One supplies the total allowance. The other must reach
the tile under that allowance after discarding the readings.
They need not have a common band or a common sequence
with one another. Within each test all observations still
have to work together.

To find the first ε exactly, consider one oriented limit
with lines a+bε and domain starting at e. Start with
that entry and its flag. Require **all** the lines to be
at least d, strictly greater if d is excluded or if this
line is strict. For b > 0 the new lower limit is (d−a)/b
with the same strictness. For b = 0 the test always holds
or rules out the alternative. Take the largest lower
limit, strict if any tied condition is strict. Intersect
with [0,2ρ]. Minimize over orientations, transitions and
components, including a tied end if any alternative includes
it. This computes the first ε for `sharp` without fitting
a curve through samples.

For `closed` treat the upper lines as weak in this test.
Keep any strictness of d **and** the original entry into
each branch. For `intervals` use S instead. For every
control also require the actual history to have started.
The sets of admissible tiles are nested at every ε.

    readings ⊆ sharp ⊆ closed ⊆ intervals

A stricter equality rule can keep a tile out even when
no numerical value changes. An infeasible target can
become possible after information is discarded. If the
target is possible in the full test, discarding information
can only keep or increase the minimum cost, counting
`fail` as higher than 4.

### How to use an open upper limit in R435

A closed cap uses R435 directly. For a strict upper end
B, a band qualifies if it works at *some* Δ < B.
Each R435 projected component has finitely many rows

    term ≤ a + b Δ          or          term < a + b Δ

where b ≥ 0. At Δ = B make every row with b > 0 strict.
Keep every other row unchanged. Include rows whose left
side is identically zero. This is necessary for a
smaller Δ. It is sufficient because each positive-slope
row has strictly positive slack. With finitely many
rows one can choose the same sufficiently small reduction
for all of them. A feasible open upper bound on a
nonnegative D has B > 0.

For an actual band in that region compute its own R435
lower limit. It is strictly below B. Use the midpoint
of those two numbers as a closed cap and recover the
whole sequence. The [assignments](assignments.csv)
therefore give real examples even in the controls.
The [tile examples](pieces.csv) identify which independent
readings these particular examples miss. A miss by one
example alone does not prove an exclusion. The projected
tile thresholds settle that question.

### Decisions and simultaneous attainment

Sort all tile entries for a mode and example. At equal
values apply inclusive entries first and strict entries
only after the point. Keep all singletons, even at 0 or
2ρ. The [ranges](ranges.csv) are maximal for an unchanged
set of reachable tiles. For each event take the first
entry over the following tiles.

| Event | Which tiles? |
|---|---|
| History possible | Any tile |
| Target possible | A tile permitting the report |
| Match for a specific eligible order | A feasible tile with its geometry in the selected count column |
| A collection of matches together | One feasible tile containing every required geometry in the respective column |

An impossible history, impossible target and absent
signed link carry distinct messages. For an eligible
selection with a feasible target, a saved choice separates
when its union of possible orders is empty. Otherwise
a match occurs at some or all feasible settings. The first
empty column in cost order gives the least choice sufficient
throughout. If even the last column admits a match,
the answer is `fail`.

There is always a witness for the largest local cost.
At each setting the choices admitting any match form an
initial segment. The union of these segments is the
longest of them. That argument gives no guarantee that
one setting realizes **every order** in the union.

For a specified map selection use the [R432 graphs](../r432/groups.csv)
indexed by the actual geometry lists. Their matchings give
disjoint comparisons. Equal-size vertex covers prove the
upper bounds. Do this separately for the union and for
each feasible tile. The largest local matching is the most
that can happen together. All four order lists occur
together if some single tile has all four union lists.
All four actual maxima occur together if some single
tile reaches all four local maxima. These are distinct
tests. The [per-map table](by_map.csv) gives the attaining
tiles or a certificate of absence by exhaustion.

Why does one tile suffice? Every admitted point of it
supports its entire set of geometry lists. At one such m,p
take one actual zero sequence and set of raw endpoints.
Keep them across the maps. For each order use its own
two explanations, with the required alignment, shifts,
offsets, signed products and saved marks. No step
assignment has to change to realize another order there.
Conversely, a joint setting belongs to some one tile.
Marginal intervals for the zᵢ cannot prove this condition.

With a fixed sequence the [coordinatewise maximum
argument](../r435/REPLAY.md#one-setting-and-the-union)
for calibrated bands still applies. For a resolved
target the smallest relevant edge among finitely many
actual witnesses also works across sequences. With both
signed circulation changes the only surviving geometry
is 1425. A tile for its last matching choice realizes
all four lists together. For a general unresolved target
with positions alone we must test each local list.

## The informative check

Retain [both original Narrow reports](../r435/REPLAY.md#both-original-records).
Use both signed changes in circulation unless specified.
All lengths below are in µm. Both horizontal assumptions
give the same signed decisions.

| Record | s | ν | Direction | ℓ | η |
|---|---|---:|---|---:|---:|
| A | [−0.35,−0.25] | 0.25 | N | −0.175 | 0.0255 |
| B | [−0.001,0.001] | 0.20 | U | +0.35 | 0.25 |

Set ρ = 0.03 and κ = 0.06. At the informative check
the endpoints are exact. The other checks have known
magnitudes e, exact readings +e and −e and the indicated
directions.

| Record | Informative endpoints | Bracket | Forward reading | Backward reading | Other checks |
|---|---|---|---|---|---|
| A | (+0.17,−0.17) | [0.10,0.20] | U +0.175 ± 0.025 | U −0.15 ± 0.05 | e = 0.20, P,N |
| B | (+0.18,−0.18) | [0.15,0.25] | P +0.175 ± 0.025 | N −0.20 ± 0.05 | e = 0.10, U,U |

In `A-middle` and `B-middle` the informative pair comes
third. Exact raw endpoints ±e at checks 1 and 5 fix the
zero at 0. At 2 and 4 the raw positions allow the full
radius. First let all five independent readings be 0.

* In A the informative check requires 0.17−z₃ ≤ p and
  0.17+z₃ ≤ m. The other checks require both edges
  below 0.20. Thus −0.03 < z₃ ≤ 0.02 before using c₃.
  The [negative target](../r431/REPLAY.md#the-negative-edge-in-example-a)
  has a four-count match for m < 0.15. This can happen
  exactly when z₃ can be **below −0.02**. Otherwise
  two counts suffice. At z₃ = −0.02 we still need
  m ≥ 0.15.
* In B we need p < 0.18−z₃ and m < 0.18+z₃. The other
  checks require m,p ≥ 0.10. Before using c₃ we have
  −0.02 ≤ z₃ ≤ 0.03. A match with the lower count
  needs m ≥ 0.20. This can happen exactly when z₃ can
  be **above +0.02**. At equality we would need both
  m ≥ 0.20 and m < 0.20. See [the corner](#the-narrow-b-corner)
  for all four tiles.

With c₃ = 0 both decisions first worsen at ε **strictly**
above 0.02. The sharp upper limit on motion in both
examples is 2 min(ε,0.03). Below 0.03 choose opposite
endpoints at the informative check and one loose neighbor,
using the negative sign in A and the positive sign in B
at check 3. In B equality remains possible for larger ε.
In A the limiting −0.03 is excluded and +0.03 cannot
occur at check 3. Every interior transition touches
check 3. Neither outer transition can exceed 0.03.
Consequently the upper end 0.06 in A is open.

An R435 fit can move from 0 to the informative position
in two transitions and return in two. Its smallest cap
permitting the extra match has infimum 0.01, excluded.
Thus the sharp bound alone protects the cheaper choice
through ε = **0.005**. A fit with D = 0 exists throughout
in both examples. Its existence cannot certify a zero
motion limit.

### Keep just the critical reading

At ε = 0, two histories have the same upper bound 0.03.
In one history keep only c₃ = 0. In the other omit c₃
and keep all four other readings at 0. For every ε both
upper limits equal 0.03 + min(ε,0.03). In B both are
attained. Yet only the first history protects one count
through 0.02. In that history a neighbor is free. In
the second the informative zero has no reading.

In A the numerical upper limits still agree. Their
contacts differ below 0.03. With just the middle reading
take z₂ = 0.03 and z₃ = −ε to attain 0.03+ε. Omit
the middle reading instead and the same limit requires
z₃ = −0.03, which the calibration excludes. From 0.03
onward both limits are open.

| Readings in order | Last ε protecting two in A | Last ε protecting one in B |
|---|---:|---:|
| 0, 0, 0, 0, 0 | 0.020 | 0.020 |
| ?, ?, 0, ?, ? | 0.020 | 0.020 |
| 0, 0, ?, 0, 0 | Never | Never |
| 0, 0, +0.010, 0, 0 | 0.030 | 0.010 |
| 0, 0, −0.010, 0, 0 | 0.010 | 0.030 |

Every numerical endpoint in this table is included.
The last two rows move the reading toward one adverse
side and away from the other. The readings are fixed
inputs. No sequence was fitted to choose them.

### Move the check and keep its reading

Permuting the observations with their own cᵢ preserves
the set of feasible bands and all direct decisions.
At fixed m,p,ε the checks are independent. The definition
of D still involves adjacency, and a control using just
one cap still has to meet the R435 requirement in that
order. A complete reversal preserves both tests.

For the following B examples all readings are 0. The
informative check and the reference magnitudes stay
the same. The direct one-count margin is **0.020** in
every row.

| Scenario | R435 caps permitting a lower-count match | Last ε protecting one count using only the sharp limit |
|---|---|---|
| `B-near`, `B-far` | > 0.020 | 0.010 |
| `B-middle`, `B-once` | > 0.010 | 0.005 |
| `B-twice` | > 1/150 | 1/300 |
| `B-interval-ends` | > 0.005 | 0.0025 |
| `B-pin` | > 0 | 0 |
| `B-open` | ≥ 0 | Never |

The near and far cases put the informative check adjacent
to an exact endpoint. In `B-once` and `B-twice` a fixed
start precedes one or two loose checks and then the
informative pair. The interval ends allow each endpoint
zero anywhere in [−0.01,0.01]. The two-check `B-pin`
allows the other zero through ±0.02 and `B-open` through
±0.03. Their A counterparts have the same corresponding
thresholds where present.

### What the saved fields change

These are the [overall scopes](scopes.csv) 41–44 for the
two middle cases. Costs are reference counts. A `fail`
means that even keeping all four would allow a match.

| Case | Error interval | Positions, hidden x | Positions, known x | Combined, either x |
|---|---|---:|---:|---:|
| A | [0,0.020] | 4 | 4 | 2 |
| A | (0.020,0.060] | fail | fail | fail |
| B | [0,0.020] | 2 | 1 | 1 |
| B | (0.020,0.060] | fail | 4 | 4 |

The signed links matter. At ε = 0.010 in B, positions
alone with hidden alignment have 10 orders that still
match at `lower`. The signed selection excludes them.
At `none` all three Narrow orders can match even with
both signed changes.

### Follow the extra match

Read `B-middle`, sample 4, at ε = 0.010. The [extreme
assignments](extremes.csv) include two fits.

| D | m | p | z₁, z₂, z₃, z₄, z₅ |
|---:|---:|---:|---|
| 0 | 0.140 | 0.140 | 0, 0, 0, 0, 0 |
| 0.020 | 0.135 | 0.145 | 0, +0.010, −0.010, 0, 0 |

Only tile 2 is reachable with the readings. Discard
them and retain D ≤ 0.020. The [sharp control](pieces.csv)
also reaches tile 4. One setting there has m = 0.205,
p = 0.1275. Its [raw sequence](assignments.csv) is

    z       0      0.01375     0.0275    0.0125    0
    change        +0.01375    +0.01375  −0.015    −0.0125

The largest change is 0.015. Checks 2, 3 and 4 miss
their readings. At check 3, x = 0.1525 and y = 0.2075.
Both exceed their respective edges. Their difference
0.055 is within κ. The two raw endpoints remain +0.18
and −0.18.

Look up `sharp`, tile 4, choice `two` in [results](results.csv).
Geometry 1425 uses [witness 52](witnesses.csv).

| Quantity | First explanation | Second explanation |
|---|---|---|
| Facing and far phases | 799/4000, 627/2000 | 1601/4000, 801/4000 |
| Shift s | +1/2000 | −1/2000 |
| Horizontal phase | 0 | 0 |
| True offset | +91/800 | −1/5 |
| Circular error | 189/800 | 1/4 |
| Four reference counts in order | 2, 1, 2, 1 | 2, 1, 1, 1 |

Both explanations start at (−1,0) and record movements
(0,2,0,−2). Both save counts 2 and 1 at `two`. The
unsaved lower far count differs. Reversing both sides
together starts at (1,−2) and negates the movements.
The same calibration supports all three Narrow orders
and both products per signed link. At `all` geometry
1425 is absent and the signed selection separates.
The [figure](lag_readings.png) uses these actual sequences.

## One band for both checks

Take `common-band`. Fix ρ = 0.02 and κ = 0.04. Both
brackets are [0,h] and the circular readings allow
every value. Both cᵢ are 0.

| Check | Raw endpoints | Directions | Step magnitudes |
|---:|---|---|---|
| 1 | +0.16, −0.16 | P,N | 0.16−z₁, 0.16+z₁ |
| 2 | +0.15, −0.15 | U,U | 0.15−z₂, 0.15+z₂ |

For any two zeros in the radius the mismatch cap holds.
For one band the required intervals are

    0.15 + z₂ ≤ m < 0.16 + z₁
    0.15 − z₂ ≤ p < 0.16 − z₁.

Both are nonempty exactly when |z₂−z₁| < 0.01. At
ε = 0.02 both [individual ranges](positions.csv) are
the full [−0.02,0.02]. Set the other zero equal to the
desired position to see this. Their opposite endpoints
would give a change of 0.04, impossible at one band.

| Error ε | Sharp test on D | Interval limit S |
|---|---|---|
| [0,0.005) | D ≤ 2ε | 2ε |
| [0.005,0.020) | D < 0.010 | 2ε |
| [0.020,0.040] | D < 0.010 | 0.040 |

For any proposed change d in the permitted range choose
z₁ = −d/2 and z₂ = d/2. Taking the two lower edges works.
Thus every stated limit is sharp. At ε = 0.005 the two
upper numbers agree while contact differs.

* In `partial-band` remove the second reading. Already
  at ε = 0, z₁ = 0 and any |z₂| < 0.01 works. The sharp
  limit stays open at 0.01.
* In `displaced-band` take c₁ = −0.02, c₂ = +0.02.
  The least possible signed gap from the intervals alone
  is 0.04−2ε. It must be strictly less than 0.01. The
  history first fits for ε > 0.015. At or below that
  value none of the controls can report a target.
  At larger ε the upper limit is still open at 0.01.

The common band considerably tightens the motion limit
in this example. Every feasible version keeps the same
one-count decision for the signed B target, including
the controls. An improvement in the bound need not
change a saved choice.

## Why contact matters

In `B-open-limit` set ρ = κ = 0.04. Keep the B target.
The first check fixes z₁ = 0 with raw endpoints ±0.14,
both exact magnitudes 0.14 and directions U,U, so
m,p ≥ 0.14. The second pair has r₊ in [0.14,0.22],
r₋ = −0.18 and bracket [0.14,0.22]. Use P with
+0.18 ± 0 and N with +0.20 ± 0.38.

Then x = 0.18 and y = 0.18+z₂. The backward circular
window permits y ≤ 0.18 or y ≥ 0.22 in this bracket.
The negative direction requires y > m ≥ 0.14. The
complete set of second positions before its reading is

    (−0.04,0] ∪ {+0.04}.

Every one works, for example with m = p = 0.14.
Only +0.04 can permit m ≥ 0.20, and it does so with
m = 0.21 and p = 0.16. That is the extra match.

Take c = (0,−0.02). The positive point costs exactly
0.06 of reading error. As the error grows, the negative
part approaches −0.04 but never contains it.

| Error ε | Sharp upper end for D | Attained? | Can one count match with the readings? |
|---|---|---|---|
| [0,0.02) | 0.02+ε | Yes | No |
| [0.02,0.06) | 0.04 | No | No |
| [0.06,0.08] | 0.04 | Yes | Yes |

A numerical supremum of 0.04 therefore gives **two**
answers at different ε. If we close it by default,
the isolated point enters immediately at ε = 0.02.
The independent intervals alone allow S = 0.02+2ε
through 0.02 because they ignore the raw pin on z₁.
They admit the extra match from ε = 0.01.

| Information kept | One count suffices | Four needed |
|---|---|---|
| Both readings | [0,0.06) | [0.06,0.08] |
| Sharp limit with contact | [0,0.06) | [0.06,0.08] |
| Sharp number with equality allowed | [0,0.02) | [0.02,0.08] |
| Closed interval bound | [0,0.01) | [0.01,0.08] |

At sample 5, ε = 0.02. The [signed changes](changes.csv)
give (−0.04,0]. The closed control's [tile 4](pieces.csv)
takes z₂ = 0.04 and misses reading 2. Sample 9, ε = 0.06,
adds exactly {0.04} to the signed changes. It preserves
the gap from 0. Reversing both checks and their readings
in `B-open-reverse` negates the signed change and preserves
all four decisions.

## The Narrow B corner

Before testing direction, the allowed true offsets for
target B are {−0.20} ∪ [0.10,0.20]. The isolated value
comes from 0.35 + 0.25 − 0.80. The unresolved band
gives [four tiles](tiles.csv).

| Tile | Negative edge | Positive edge | Allowed part | Signed minimum |
|---:|---|---|---|---|
| 1 | m < 0.20 | p < 0.10 | Empty | Impossible target |
| 2 | m < 0.20 | p ≥ 0.10 | Positive only | 1 |
| 3 | m ≥ 0.20 | p < 0.10 | Negative point only | 0 |
| 4 | m ≥ 0.20 | p ≥ 0.10 | Both | 4 |

Use `B-shared` with ρ = 0.02 and κ = 0. Brackets and
circular windows allow all magnitudes. These are the
[previous two checks](../r435/REPLAY.md#the-narrow-b-corner).
Here their zeros can differ freely within the radius and
reading intervals.

| Check | Directions | r₊ | r₋ | Equal magnitudes |
|---:|---|---|---|---|
| 1 | P,U | 0.11 | [−0.15,−0.07] | 0.11−z₁ |
| 2 | P,N | [0.15,0.23] | −0.19 | 0.19+z₂ |

The band must satisfy p < 0.11−z₁ ≤ m < 0.19+z₂.
For tile 4 this requires **z₁ < 0.01 < z₂**. Conversely,
given this strict crossing choose m = 0.20 and p = 0.10.
All remaining conditions hold throughout the specified
radius.

With c = (0,0), tile 2 already works at zero error.
Tile 4 first enters strictly above 0.01. For instance
take z₁ = 0 and z₂ = min(ε,0.02). The sharp bound is
2 min(ε,0.02), attained, with the same value from
independent intervals. The bound alone admits tile 4
at **every positive ε**, however small. Drop the readings
and set z₁ = 0.01−d, z₂ = 0.01+d for d = min(ε,0.01).
At ε = 0 a common position can already be away from
zero. Tile 3 is then possible as well as 2, while the
signed minimum across all settings is still 1.

### Displace the readings

Here are the exact decisions from the individual readings.
An endpoint shown as a bracket belongs to that entry.

| Name suffix | c₁, c₂ | Before four counts are necessary | Four needed |
|---|---|---|---|
| Original | 0, 0 | 1 on [0,0.01] | (0.01,0.04] |
| `-low` | −0.01, −0.01 | 1 on [0,0.02] | (0.02,0.04] |
| `-line` | +0.01, +0.01 | Impossible target at 0 | (0,0.04] |
| `-high` | +0.02, +0.02 | 0 counts on [0,0.01] | (0.01,0.04] |
| `-up` | 0, +0.02 | None | [0,0.04] |
| `-down` | +0.02, 0 | Impossible target on [0,0.01] | (0.01,0.04] |
| `-unread` | ?, ? | None | [0,0.04] |

At the exact line both strict comparisons fail at their
respective thresholds. Only tile 1 is possible. Above
the line a target using the isolated negative point alone
can already separate at zero counts. These examples explain
why a test of the target must precede any claim of separation.

## Sixteen, twenty or twenty-six

For `four-counts` use positions alone with hidden horizontal
alignment. Set s in [0.05,0.225], ν = 0.20, direction U,
ℓ = −0.3125 and η = 0.2875. Fix ρ = 0.02 and κ = 0.
Use all four counts. The brackets and circular readings
allow all magnitudes before applying the other tests.

| Check | Directions | r₊ | r₋ | Equal magnitudes |
|---:|---|---|---|---|
| 1 | U,N | [0,0.08] | −0.04 | 0.04+z₁ |
| 2 | P,N | 0.21 | [−0.25,−0.17] | 0.21−z₂ |

Thus m < 0.04+z₁ ≤ p < 0.21−z₂. The [six target tiles](tiles.csv)
give these three geometries in the last column.

| Geometry | Edge conditions within the calibration | Disjoint orders |
|---|---|---:|
| 177 | m ≥ 0.025 and p ≥ 0.20 | 6 |
| 481 | m ≥ 0.025 | 10 |
| 1577 | m > 0.05 | 10 |

With both readings 0 and ε ≤ 0.01, the first two
geometries can occur together, for instance with both
zeros 0, m = 0.0325 and p = 0.205. The third is
impossible because 0.04+z₁ ≤ 0.05. At any ε > 0.01
let d = min(ε−0.01,0.01) and use

    z₁ = 0.01+d     z₂ = 0.01−d
    m = 0.05+d/2    p = 0.20.

Tile 6 then gives all 26 together. The strict
requirements here are z₁ > 0.01 for 1577 and z₂ < 0.01
for 177.

Now keep just the sharp change limit. At zero reading
error, D = 0 only forces z₁ = z₂. It loses the common
location. A low common location gives 177 with 481.
A high one gives 1577 with 481. The union has all 26
but the strict requirements exclude attaining them all
at one location. As soon as ε > 0 the change allowance
is positive. In the formula above take d = min(ε,0.01)
to attain all 26 under this allowance.

Read [scope 41](scopes.csv) of [by_map](by_map.csv).
Vectors are in cost order 0,1,2,4.

| Information | ε | Union orders | Disjoint in union | Most disjoint together | All four lists | All actual maxima |
|---|---|---|---|---|---|---|
| Readings | [0,0.01] | 56,46,46,16 | 30,30,30,16 | 30,30,30,16 | Tile 4 | Tile 4 |
| Readings | (0.01,0.04] | 56,46,46,26 | 30,30,30,26 | 30,30,30,26 | Tile 6 | Tile 6 |
| Sharp limit | {0} | 56,46,46,26 | 30,30,30,26 | 30,30,30,20 | None | Tile 5 |
| Sharp limit | (0,0.04] | 56,46,46,26 | 30,30,30,26 | 30,30,30,26 | Tile 6 | Tile 6 |

Check [sample 1](pieces.csv). At zero error the direct
tile 4 has witnesses 159 and 153 for 177 and 481. The
sharp control's tile 5 uses m = 0.055, p = 0.125 and
both zeros 0.0175. It misses both readings. Witnesses
173 and 174 give 481 and 1577. With c = (0.02,0)
in `four-counts-down`, tile 6 uses m = 0.055, p = 0.205
at zero error. Its [three witnesses](witnesses.csv)
203, 173 and 174 give all 26, with the same band and
sequence for every map.

With exact readings (0.02,0.02) there are 20 together.
With (0.01,0.01) only the 10 from 481 remain. With
the horizontal alignment known only the six orders of
177 can survive at `all` in the original example. With
both signed changes no four-count match remains.
The single check in `four-sum` can never give all 26
together, even when all 26 are in its union. See the
[fixed-sum obstruction](../r435/REPLAY.md#check-the-settings).

## Other contacts and failures

### Singletons

* In `A-isolated` and `B-isolated` a reference pins its
  zero at 0. The [split readings](../r435/REPLAY.md#when-equality-decides)
  put the informative zero in {−0.04} ∪ [0,0.03)
  in A and [−0.03,0] ∪ {0.04} in B. Only the isolated
  value allows the adverse match. With readings 0
  this first happens at ε = 0.04. The interval limit
  alone allows D = 0.04 already at ε = 0.02.
* In `B-singleton` the zeros are 0.02, 0 and the
  informative B position. All readings are 0. The
  history needs ε ≥ 0.02 and the adverse match needs
  ε > 0.02. Only ε = 0.02 gives a feasible history
  and a one-count guarantee. The interval bound loses
  that single point.
* In `full-change-swap` the raw endpoints pin −h then
  +h while c is (+h,−h). Only ε = 2h works. The
  change is exactly 0.8 µm. These positions remain
  distinct even though both circular half steps give −h.
  In `pinned-zero`, ρ = 0 leaves just ε = 0.

### History, target and link

In `A-stages` one unresolved pair has x = 0.23 and
y = 0.23+z in [0.10,0.22], so z is in [−0.13,−0.01].
Use c = 0. At m ≥ y the negative A target requires
m < 0.2005. More positional matches enter below 0.20.
A four-count match with both signed changes requires
m < 0.15. Thus the observed error alone gives the
following stages, also valid in `A-stages-from-zero`
with its smaller radius and preceding pin.

| ε | Result with readings |
|---|---|
| [0,0.01) | Impossible history |
| [0.01,0.0295] | History possible, impossible target |
| (0.0295,0.03] | Signed minimum 2 |
| (0.03,0.08] | Additional positional matches, signed minimum 2 |
| Above 0.08 through 2ρ | Even four counts can match |

In `A-stages` there is **no transition**. D = 0 on
every fit. Keeping just this fact loses the position
restriction entirely once the history is feasible. The
target and the four-count match then enter together at
0.01. In `A-stages-from-zero` the extra pin makes
the movement equal to |z|, and the sharp bound retains
the direct decision.

For the combined measurement on Upper at width 0 there
is no eligible signed link. The first two impossible
statuses take precedence. Once the target is possible
the reader reports the missing link. For an eligible
identified-original selection the positional test
separates because no order survives it.

### Separate readings and repeated checks

In `split-middle` the outer zeros are pinned at −0.10
and +0.10. The middle projection is
[−0.10,−0.05] ∪ [0.05,0.10] once ε ≥ 0.10. Either
individual transition can be zero. One middle position
must serve both. The least possible D is 0.15 and the
largest 0.20. In `split-repeat` the two middle checks
can take −0.05 and +0.05. The smallest possible D falls
to 0.10 while the largest stays at 0.20.

* `touch` first fits at ε = 0.04. The second interval
  in `miss` starts 10⁻¹⁸ µm higher. Its threshold
  increases by exactly that amount.
* `conflict` needs ε > 0 and permits every positive
  change cap at every feasible ε. No fit is stationary.
  With κ = 0 in `conflict-equal` there is no fit even
  at the maximum error.
* `zero` has both raw positions at 0.03. The steps
  must vanish. A resolved direction in `zero-resolved`
  is impossible. `forward-half` and `backward-half`
  enter at 0.02 and 0.01 including contact. The forward
  +h and backward −h both test the negative edge.
  `half-open` requires positive error. `outside-limit`
  remains outside the radius by 10⁻¹⁸ µm.

## How often the fixed examples differ

These counts describe the 98 named comparisons. Each
example counts at most once per column if the two tests
differ anywhere on [0,2ρ]. They describe a deliberately
chosen set of cases, with related cases and reversals.

| From → to | Reachable tiles | Union of geometry lists | Target feasibility | Least, hidden x | Least, known x | Least, signed |
|---|---:|---:|---:|---:|---:|---:|
| Readings → sharp | 51 | 47 | 4 | 31 | 37 | 32 |
| Sharp → closed | 2 | 2 | 0 | 2 | 2 | 2 |
| Closed → intervals | 6 | 6 | 1 | 6 | 6 | 6 |
| Readings → intervals | 57 | 53 | 5 | 37 | 43 | 38 |

Compare the three least-choice columns only where **both**
versions admit the target at the same ε, pooling the maps
for pairs. Hidden and known x use positions alone. Signed
uses both circulation changes with either alignment.
A `fail` is a distinct outcome. The four changes in target
feasibility in the first row are `A-stages`, `B-margin`,
`B-shared-down` and `B-shared-line`. The two changes
when closing the sharp limit are the two orders of
`B-open-limit`.

Of the 98 histories, 93 fit somewhere. In 27 the sharp
number is smaller than the independent interval bound
somewhere. In 16 an upper end is open somewhere. These
categories overlap. A single stationary fit and a moving
fit coexist at the same error in 59 examples. It suffices
to check coexistence at ε = 2ρ because increasing ε
retains every earlier fit. None of these numbers
estimates an experimental frequency.

## Reader

Run the [reader](../../../physics_first/ring_lag_readings_query.py)
from the repository root in the [replay environment](#clean-replay).
Start with the first `B-middle` command. The two examples
under **Small change** and **Large change** fit the same
observations. In the four decision tables compare the
**least** column. Inspect tile 4 of the sharp comparison
and its missed readings. The next two commands remove
different observations of the zero while keeping all
five pairs of endpoints.

* Select one of the [histories](cases.csv). The [steps](steps.csv)
  include the fixed readings. To change those alone,
  use `--zeros` followed by one quoted list, in order,
  with `?` at every unobserved check. Use `--unread`
  to remove all readings. The named examples also allow
  overrides of `--rho` and `--mismatch`.
* The reader shows the entire error range. Use `--epsilon`
  to inspect one value too. The top two profiles concern
  the **history alone**. A number from the reading intervals
  alone can exist even for an impossible history. At a
  specified error, read the least possible change cap and
  the sharp upper limit separately. An example near an
  excluded end is within 10⁻⁶ µm. The inequalities give
  the exact answer.
* Use `--compare` for the three [bound-only tests](#four-uses-of-the-same-calibration).
  They keep the raw pairs and can lose specific zero readings.
  Each example shows the actual D and which readings it
  misses. An empty list of misses in one example makes
  no claim about the rest of that tile.
* Defaults are `--problem pairs --measurement position
  --horizontal hidden --counts two`. Choose `original`
  for an identified original, `combined` when both signed
  changes in circulation are available and `known` for
  known horizontal alignment. Restrict to `--map NAME
  WIDTH_MM` or `--order ID`. See the [selections](scopes.csv)
  and [orders](orders.csv).
* Each decision table is indexed by the error ε.
  A cell such as `26/26/20` gives the number of possible
  orders, the largest disjoint subset of that union and
  the largest disjoint count at **one** setting. Read the
  four columns `none`, `lower`, `two` and `all` in that order.
  The least sufficient choice is the first empty list,
  with `fail` if even four counts can match. Local costs
  give the possible least choices at individual settings.
  The verdict concerns the counts actually saved.
* A dash in the list of tiles means no one tile realizes
  that whole list. A joint tile of `none` means no one tile
  meets all four conditions. Use `--ids` to compare the
  union IDs with each tile's matching IDs. At a given
  setting each cell gives just orders and disjoint count.
  `--limit` sets the number of detailed matches per tile.
  Zero still prints the calibration assignments.
* Regions are alternatives. All rows within a region
  apply together. `--edges m p` fixes both distances.
  With `--support` and `--epsilon` read the individual
  zero projections for each geometry at the selected
  choice with readings retained. The coordinates depend
  on one another. `--calibration` omits the target and
  selection options. Support then covers the whole
  calibration.

### Which checks matter?

    python -BS -m physics_first.ring_lag_readings_query --list
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --measurement combined --counts lower --epsilon .01 --compare --support --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle-only --measurement combined --counts lower --epsilon .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle-missing --measurement combined --counts lower --epsilon 0 --compare --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle-plus --measurement combined --counts lower --epsilon .01 --support
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle-minus --measurement combined --counts lower --epsilon .03 --support
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --measurement combined --map narrow 0 --counts two --epsilon .01 --compare --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --measurement combined --order 13285 --counts two --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --measurement combined --horizontal known --counts lower --epsilon .02 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --counts all --epsilon .02 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --edges .20 .10 --epsilon .02 --calibration --support
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --unread --epsilon 0 --calibration --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-near --measurement combined --counts lower --epsilon .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-far --measurement combined --counts lower --epsilon .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-interval-ends --measurement combined --counts lower --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-once --measurement combined --counts lower --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-twice --measurement combined --counts lower --epsilon 1/150 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-singleton --measurement combined --counts lower --epsilon .02 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-isolated --measurement combined --counts lower --epsilon .04 --compare --support
    python -BS -m physics_first.ring_lag_readings_query --scenario A-middle --measurement combined --counts all --epsilon .01 --compare --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario A-middle-only --measurement combined --counts all --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-middle-missing --measurement combined --counts all --epsilon 0 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-middle-plus --measurement combined --counts all --epsilon .03 --support
    python -BS -m physics_first.ring_lag_readings_query --scenario A-middle-minus --measurement combined --counts all --epsilon .01 --support
    python -BS -m physics_first.ring_lag_readings_query --scenario A-near --measurement combined --counts all --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-far --measurement combined --counts all --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-interval-ends --measurement combined --counts all --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-isolated --measurement combined --counts all --epsilon .04 --compare --support

### Which limits include contact?

    python -BS -m physics_first.ring_lag_readings_query --scenario common-band --calibration --support --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario displaced-band --calibration --support --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario partial-band --calibration --support --epsilon .01 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-open-limit --measurement combined --counts lower --compare --epsilon .02 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-open-reverse --measurement combined --counts lower --compare --epsilon .02 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-open-limit --measurement combined --counts lower --compare --epsilon .06
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared --measurement combined --counts lower --compare --epsilon .01 --support
    python -BS -m physics_first.ring_lag_readings_query --scenario B-relaxed --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-reversed --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-repeat --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-positive --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-negative --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-sum --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-limit --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-margin --measurement combined --counts lower --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-line --measurement combined --counts lower --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-high --measurement combined --counts lower --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-low --measurement combined --counts lower --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-up --measurement combined --counts lower --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-down --measurement combined --counts lower --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-shared-unread --measurement combined --counts lower --compare --epsilon 0

### Can all the orders occur together?

    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts --counts all --compare --epsilon 0 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts --counts all --compare --epsilon .01 --support
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts --counts all --compare --epsilon .015 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts --counts all --compare --epsilon 0 --horizontal known
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts --counts all --compare --epsilon 0 --problem original
    python -BS -m physics_first.ring_lag_readings_query --scenario four-repeated --counts all --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario four-sum --counts all --compare --epsilon .04
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-limit --counts all --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario four-margin --counts all --compare --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-line --counts all --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-high --counts all --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-low --counts all --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-up --counts all --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-down --counts all --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario four-counts-unread --counts all --compare --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario different-maxima --counts all --compare --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario different-lists --counts all --compare --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario same-maxima --counts all --compare --epsilon .4

### History, target or missing link?

    python -BS -m physics_first.ring_lag_readings_query --scenario A-stages --measurement combined --counts all --epsilon .0295 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-stages --measurement combined --map upper 0 --epsilon .08
    python -BS -m physics_first.ring_lag_readings_query --scenario A-stages-from-zero --measurement combined --counts all --epsilon .08 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-interval --measurement combined --counts all --epsilon .04
    python -BS -m physics_first.ring_lag_readings_query --scenario A-pin --measurement combined --counts lower --map narrow .5 --order 19375 --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-pin --measurement combined --counts none --map narrow 0 --epsilon 0 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-pin --measurement combined --problem original --horizontal known --epsilon 0 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario B-pin --measurement combined --order 22 --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-pin --problem original --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario A-open --measurement combined --epsilon .03 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-open --measurement combined --epsilon .03 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario A-contact --measurement combined --epsilon .02 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario B-contact --measurement combined --epsilon .02 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario fixed-22 --order 22 --epsilon 0 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario fixed-1893 --order 1893 --epsilon 0 --ids
    python -BS -m physics_first.ring_lag_readings_query --scenario missing-edge --epsilon .02 --ids

### Contradictions, repeats and endpoint positions

    python -BS -m physics_first.ring_lag_readings_query --scenario empty --calibration --support --epsilon 0
    python -BS -m physics_first.ring_lag_readings_query --scenario touch --calibration --support --epsilon .04
    python -BS -m physics_first.ring_lag_readings_query --scenario miss --calibration --support --epsilon .040000000000000001
    python -BS -m physics_first.ring_lag_readings_query --scenario opposite --calibration --support --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario strict --calibration --support --epsilon .05
    python -BS -m physics_first.ring_lag_readings_query --scenario strict-from-zero --calibration --support --epsilon .05
    python -BS -m physics_first.ring_lag_readings_query --scenario gap --calibration --support --epsilon .15
    python -BS -m physics_first.ring_lag_readings_query --scenario conflict --calibration --support --epsilon 1/1000000000000000000 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario conflict-equal --calibration --support --epsilon .04
    python -BS -m physics_first.ring_lag_readings_query --scenario wrong-reading --calibration --support --epsilon .8
    python -BS -m physics_first.ring_lag_readings_query --scenario split-middle --calibration --support --epsilon .1 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario split-repeat --calibration --support --epsilon .1 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario full-change --calibration --support --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario full-change-swap --calibration --support --epsilon .8
    python -BS -m physics_first.ring_lag_readings_query --scenario at-radius-limit --calibration --support --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario outside-limit --calibration --support --epsilon .8
    python -BS -m physics_first.ring_lag_readings_query --scenario pinned-zero --calibration --support --epsilon 0 --compare
    python -BS -m physics_first.ring_lag_readings_query --scenario unrestricted --calibration --support --epsilon .1 --compare

### Zero and the wrap

    python -BS -m physics_first.ring_lag_readings_query --scenario zero --calibration --support --epsilon .03
    python -BS -m physics_first.ring_lag_readings_query --scenario near-zero --calibration --support --epsilon .03
    python -BS -m physics_first.ring_lag_readings_query --scenario zero-resolved --calibration --support --epsilon .8
    python -BS -m physics_first.ring_lag_readings_query --scenario zero-from-zero --calibration --support --epsilon .03
    python -BS -m physics_first.ring_lag_readings_query --scenario forward-half --calibration --support --epsilon .02
    python -BS -m physics_first.ring_lag_readings_query --scenario backward-half --calibration --support --epsilon .01
    python -BS -m physics_first.ring_lag_readings_query --scenario half-open --calibration --support --epsilon .0001
    python -BS -m physics_first.ring_lag_readings_query --scenario half-unresolved --calibration --support --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario half-impossible --calibration --support --epsilon .8
    python -BS -m physics_first.ring_lag_readings_query --scenario half-or-ordinary --calibration --support --epsilon .4
    python -BS -m physics_first.ring_lag_readings_query --scenario half-open-from-zero --calibration --support --epsilon .03
    python -BS -m physics_first.ring_lag_readings_query --scenario forward-half-from-zero --calibration --support --epsilon .02
    python -BS -m physics_first.ring_lag_readings_query --scenario backward-half-from-zero --calibration --support --epsilon .01

### Enter your own observations

Use exact fractions or decimals in µm. For a custom
history set `--mismatch` κ and `--rho` ρ. Repeat `--pair`
once per check, in order. No pairs gives an empty history.
Omitting `--zeros` on a custom history leaves every zero
unread. A quoted pair has these fields.

    "lo hi  D+ reading+ error+  D- reading- error-  r+lo r+hi r-lo r-hi"

Use N, U, P or the full direction names. Use −0.4 at
either half step. Omit all four endpoint limits together
for unconstrained positions. For a custom target give
`--a` and `--b` or `--exact` for a fixed s. Give `--bound`
ν, `--direction`, `--reading` ℓ and `--radius` η. That
last option is the circular error on the target, separate
from the radius and reading error on the linear scale.
Attach a leading negative fraction to its option with `=`.

The first command recreates the B corner with two zero
readings of 0. The next two replace only the readings in
named histories. The fourth pins opposite raw zeros with
a reversed indication. The last two exercise unrestricted
endpoints and an empty history.

    python -BS -m physics_first.ring_lag_readings_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --zeros "0 0" --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --epsilon .01 --compare --support --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario B-middle --zeros "? ? 0 ? ?" --measurement combined --counts lower --epsilon .01 --compare --limit 0
    python -BS -m physics_first.ring_lag_readings_query --scenario split-middle --zeros="-.1 ? 1/10" --calibration --epsilon 0 --support
    python -BS -m physics_first.ring_lag_readings_query --pair "0 0 U 0 0 U 0 0 -.4 -.4 -.4 -.4" --pair "0 0 U 0 0 U 0 0 .4 .4 .4 .4" --zeros ".4 -.4" --mismatch .4 --rho .4 --calibration --epsilon .8 --support
    python -BS -m physics_first.ring_lag_readings_query --pair ".15 .25 P .175 .025 N -.2 .05" --mismatch 0 --rho .02 --epsilon 0 --calibration --support
    python -BS -m physics_first.ring_lag_readings_query --mismatch 0 --rho 0 --exact=-7/20 --bound .2 --direction unresolved --reading .075 --radius .0755 --epsilon 0 --order 1893 --ids

## Independent checks

The [production calculation](../../../physics_first/ring_lag_readings.py)
eliminates step magnitudes early and [bounds the changes](../../../physics_first/ring_lag_readings_bounds.py)
on the resulting regions. The [independent calculation](../../../tests/ring_lag_readings_oracle.py)
retains both step magnitudes, uses shortest paths on
the raw observations and tests a proposed change by
adding two arcs. It does not assume the possible slopes
of the answer or use the production split into target
tiles to find the first occurrences of the saved answers.

### Raw constraints as paths

For each combination of circular components use one
[R434 graph](../../../tests/ring_lag_zero_oracle.py).
For every edge distance, step magnitude and zero position
introduce two vertices, representing the coordinate and
its negative. Denote their values by vᵢ and v₋ᵢ, and set
v₀ = 0. For vⱼ−vᵢ ≤ a put in the arcs i → j and
−j → −i of length a. Mark strict bounds. Thus x+z is
the difference between x and −z, and z−y is the
difference between z and y. Insert the two raw intervals,
both mismatch constraints, brackets and circular
components, direction tests, edge restrictions and
initial zero range [−h,h]. Use one pair of vertices
for the zero of **each** observation. An empty history
uses a harmless auxiliary coordinate.

A path gives an upper bound on the difference between
its end and start. Add the lengths and retain strictness
if any arc is strict. At equal lengths keep the stricter
bound. A negative cycle or a strict zero cycle proves
inconsistency. Conversely, in their absence shorten
every strict arc by the same sufficiently small positive
amount. Only finitely many simple cycles have to be
considered. Every cycle affected has positive slack.
Distances from a new source connected to every vertex
give feasible potentials u. The reflected potentials
−u(−i) work too. Their average has the required opposite
signs and zero at vertex 0. This proves sufficiency,
including degenerate contacts.

Write L(i,j) for shortest length and

    N(i,j) = −L(i,−j).

The path from i to −j requires vᵢ+vⱼ ≥ N(i,j), with
a strict inequality for a marked path. N is symmetric
by reflection. The larger value is stronger. A Boolean
flag at a tied value takes priority when strict.

### Add the readings and test the band

List the external bounds as vᵢ ≤ aᵢ+bᵢε, allowing
several entries with the same i. Include both signs of
every radius constraint with a = ρ and b = 0, both
signs of each available reading with a = ±c and b = 1,
and a dummy bound v₀ ≤ 0. The arcs for one entry
are 0 → i and −i → 0. Test every pair of entries,
including each with itself.

    N(i,j) ≤ aᵢ+aⱼ + (bᵢ+bⱼ)ε

Use strict inequality whenever the old path or a new
bound is strict. These are exactly the extra cycle
tests. A simple cycle through 0 uses at most one new
arc on each side of 0. Using the dummy covers a cycle
with only one. A failed test describes a forbidden
closed walk, which must contain a forbidden simple
cycle. The intersection with [0,2ρ] gives the first
error for that branch, including its contact.

At a feasible error define

    V(i)    = maxₖ (N(i,k) − aₖ − bₖ ε)
    N′(i,j) = max(N(i,j), V(i)+V(j)).

The first quantity negates the shortest length from i
to 0, allowing a new final arc. A shortest path either
uses old arcs alone or can be split at 0. Reflection
gives the second half. This proves the second formula.
Possible repeated vertices in concatenated paths cause
no error since there is no forbidden cycle.

Insert a rectangle in m,p by adding its signed upper
sides vᵢ ≤ uᵢ. Test V(i) ≤ uᵢ for each and
N(i,j) ≤ uᵢ+uⱼ for every pair of sides. Retain strict
flags from all participating rows. This gives the first
ε for the rectangle. To recover the entire projection
pin each edge coordinate in turn and together. The rows
for the two signs of both edges are

    vᵢ ≥ V(i)             vᵢ+vⱼ ≥ N(i,j),

along with the branch's admissible ε range. Expand the
maximum defining V(i) into separate rows. These are
two-term constraints on m,p,ε. At fixed ε and a
feasible rectangle the infimum of a signed zero is

    max(N(i,i)/2, V(i), maxⱼ (N(i,j) − uⱼ)),

where j runs over the rectangle sides. This follows
by adding one more upper bound on vᵢ and testing it
against itself and all previous entries. Apply the
same test to the opposite sign and merge the intervals
across branches. Preserve holes and isolated points.

The [archive checks](../../../tests/test_ring_lag_readings_archive.py)
compare the entire three-coordinate projection with
[the stored inequalities](constraints.csv), in both
directions. To find a point of one component outside
a union, select the first failed row of an alternative,
keep its preceding rows and negate the failed row with
its strictness reversed. Recurse for the other alternatives.
The same cycle test decides each intersection. This can
find a lost point even when every open region agrees.
At fixed edges also compare the raw interval formula
at all saved tile examples and at the nine points of
{0,h/2,h}² for every history.

### Test a signed change directly

To ask if vⱼ−vᵢ can reach q on adjacent zeros, add
j → i and −i → −j of length −q. A simple cycle using
one new arc returns by an old path. One using both
returns by paths i → −i and −j → j. Hence

    q  ≤ −N′(i,−j)
    2q ≤ −N′(i,i) − N′(−j,−j).

A marked return path makes the corresponding bound
strict. These tests are sufficient by the same cycle
argument. Reverse i and j for the other sign. The two
ends give the entire interval of signed changes in
this branch by convexity. With no transition use the
single answer 0.

Every right hand side expands into finitely many affine
upper bounds. For **every** proposed [profile](profiles.csv)
piece, intersect its span and each branch's domain
with the condition that all its bounds permit a change
above the proposed line. Every such intersection must
be empty. For an excluded upper limit even reaching
the line must be impossible. To prove sharpness require
the named transition and sign to supply the entire
span, allowing branches to alternate. For an excluded
end only, weaken the final change inequalities in this
last test. Keep all branch eligibility flags. The
supremum is then approachable from actual points of
the feasible branch. Check joins, coverage and endpoint
ownership separately. Apply analogous tests with just
the radius and reading intervals for the simple profile.

At each [saved error](motion.csv) find the **least**
change cap separately. Keep the reading arcs and use
[walks with an exact number of transition arcs](../r435/REPLAY.md#paths-with-a-known-number-of-transitions).
For n checks at most 2n such arcs occur on a simple
cycle. Compare the first admissible cap, including
strictness, over all branches. Read back both actual
examples, their D and all signed changes. The large
example must also attain or approach the named
transition in the named direction.

For a comparison that discards the readings, start
with the [ordered graph](../../../tests/ring_lag_sequence_oracle.py)
**without** their arcs. Obtain the least cap for a
rectangle or a saved answer. Intersect that threshold
with each signed change test above and the eligibility
of its supplying branch. Equality requires both the cap
threshold and the sharp upper bound to include contact.
When deliberately closing the upper limit, retain any
strictness of the cap threshold. For the interval
comparison use the raw boxes. Take the first eligible
error across the union and require that the original
history can fit at this error. The supplying branch
and the ordered fit can be different. This is precisely
the freedom granted by discarding the readings.

### Absolute marks and disjoint choices

Use [absolute mark cells](../../../tests/ring_lag_mismatch_oracle.py)
to recover which two explanations can give the same
record. Split the edges where the raw mark possibilities
can change. Include the exact contacts as well as the
open intervals between them. Both explanations must
give the correct direction and reading at the same band.
Keep all saved starts, movements, counts and signed
links together. Take the first error of each distinct
complete answer from the raw graph on those rectangles.
Check each [production tile](tiles.csv) at all cells
of the common refinement. The answer and target
feasibility must be constant there. Compare every
threshold, including open contacts and impossible events.
Test each resulting interval and each boundary against
the union, local lists and joint witnesses. Recover
the unrestricted R435 edge set and answers with no
readings and at ε = 2ρ in all four modes.

Check all 31,230 order identities, signed products,
exclusions, absolute mark assignments, both relative
orders where required and all references back to the
original numerical comparisons. Use the [matching and
cover checks](../r435/REPLAY.md#absolute-marks-and-disjoint-comparisons)
on 3,344 certificates for 38 lists in 88 selections
and the earlier 8,976 minima. Recheck each [group](../r432/groups.csv)
at a union or a local tile against the actual eligible
orders. Each disjoint edge set must use distinct vertices
including map identity, and the equal-size cover must
meet every edge. For each possible-target interval
and scope, compare all four lists, four disjoint counts,
the extrema over **whole tiles**, the attaining tiles
and the least choices. Keep the same tile across maps.
This also tests whether all the lists or all the actual
maxima can be obtained simultaneously.

### Extended checks

The [seven families](../../../tests/check_ring_lag_readings.py)
below exercise separate consequences of the proofs.
Counts are for constructed inputs. A probe in one
mode is one check, even when another mode gives
the same result.

* **Known bands.** At ρ = 0.2 take all nine bands
  on {0,0.2,0.4}², each of κ = 0, 0.2, 0.4 and all
  ordered triples of 12 observations for each setting.
  Enumerate the raw zeros independently on a lattice
  of pitch 1/160 µm. The raw limits including mismatch
  midpoints and the readings are multiples of eight
  ticks. Test ε every four ticks. Thus contacts and
  open gaps are distinguishable and at fixed edges
  adjacent extrema can be combined. Of 46,656 triples
  with settings, 31,114 fit somewhere and 2,800 have
  strict entry. Check 793,152 probes with 381,828
  feasible and 64,314 excluded upper ends. Reversal
  preserves the limits. Exchanging the second and
  third checks changes the sequence of limits for 11,622.
* **Contact orders.** Use 10,804 weak orders of bracket
  and circular contacts, nine direction pairs and
  three caps. Vary the raw interval pattern and pin
  an additional observation at zero. Intersect the
  independent R434 projection of the other position
  with its reading interval and check both ends. Of
  291,708 histories, 66,961 fit somewhere, including
  2,736 with disconnected raw projections. The raw
  positions are selected examples for each ordering.
* **Repeated checks.** For every unordered pair with
  repetition from 72 observations use ρ = h and each
  of κ = 0, 0.1, 0.4. Of 7,884 histories, 3,416 fit
  somewhere, 611 enter strictly and 2,561 have a
  positive infimum of admissible ε. Verify the complete
  profiles on 8,606 sharp and 25,905 interval pieces,
  then check band and position sets, signed changes,
  reversal and small and large limits at probes.
* **Histories with targets.** Cross all 98 histories
  with 231 archived targets. On these 22,638 combinations
  check 239,904 tile thresholds, 118,678 intervals,
  316,982 probes across modes and 409,340 actual
  assignments. Of 196,990 probes with an admissible target,
  395 lack a single tile attaining the union. On common
  probes the union changes 2,989 times on keeping just
  the sharp bound, another 76 times when including its
  open end, and 274 times between that closed comparison
  and the interval bound. These counts include newly possible
  targets.
* **Spacing and order.** Use 4,096 constructed histories.
  Displace selected endpoints and vary which readings
  are missing. Recover supplied sequences when the
  endpoints are unchanged. Test the full profiles,
  known-edge formula, marginal positions, signed changes
  and entire feasible band sets, then reverse the order.
  When there are at least four observations, exchange
  checks two and three with their readings. This must
  preserve the decision intervals with the readings
  retained. This holds in all 1,771 eligible histories.
  In 1,004 the upper limit or its contact changes at
  the selected error. Check each new limit independently.
  In all, the 12,946 observations include 1,852 omitted
  zero readings. The probes give 26,398 comparisons
  of entire band sets.
* **Absolute marks.** At 106,025 settings test seven
  geometries and four saved choices for 2,968,700
  decisions. Validate the supplied sequence and the
  answers at actual bands, including a band witnessing
  each extra match in the union. Read the two true
  offsets, common direction, circular reading, saved
  marks and both starts. There are 1,566,223 constructed
  matches and 1,402,477 exclusions. In 25,269 of the
  matches, a different band from the supplied one is
  needed. Check that band with all the calibration
  readings. The two true offsets differ in 67,155
  constructed matches, including 8,342 across the wrap.
* **Reader.** [Parse the output](../../../tests/ring_lag_readings_reader.py)
  of 715 calibrations and 54,240 selections, each
  including the three controls. For each of four
  choices take 80 map-specific selections at one probe
  per scenario and eight overall selections at every
  probe. In each query read the entire sweep, thresholds,
  eligibility, IDs, maxima, profiles, actual assignments
  and missed readings. Check supports and detailed
  records where requested.

## Reading the tables

The 24 CSV files have 159,799 data rows. Use exact
fractions in µm for the target and calibration. In an
interval `left` or `right` equal to 1 includes that
endpoint. In a lower threshold `>=` includes the
limit and `>` excludes it. `never` rules out entry
throughout the domain. `no link` means the signed
selection lacks an eligible comparison.

| Starting point | Rows | What to read |
|---|---:|---|
| [cases](cases.csv) | 98 | History length, target and fixed κ and ρ |
| [steps](steps.csv) | 231 | Ordered pairs with both raw intervals. A blank final reading leaves that zero unobserved. |
| [windows](windows.csv) | 701 | Bracket and circular components before applying raw positions and directions, including common magnitudes |
| [scopes](scopes.csv) | 88 | Two problems, ten maps plus overall, two measurements and two alignment assumptions. Eligibility precedes the position tests. |
| [endpoints](endpoints.csv) | 98 | State and reachable tiles at ε = 2ρ, also obtained with no readings. The 72 earlier examples carry an archive flag. |

The modes are `readings` for the full test, `sharp` for the
change limit with its flag, `closed` for a closed sharp
limit and `intervals` for the simple limit. A mode name
never forces equality at an entry threshold.

| Throughout the error range | Rows | What to read |
|---|---:|---|
| [constraints](constraints.csv) | 1,111 | Three coefficients multiply m,p,ε in that order. Require their sum of products ≤ `bound`, or < for `strict` = 1. Take every row within a component and the union over components. |
| [profiles](profiles.csv) | 395 | Upper bound `base` + `rate` × ε on each span. `attained` records equality of the maximum, distinct from endpoint inclusion in ε. |
| [tiles](tiles.csv) | 396 | Edge rectangles, four first errors, R435 change threshold, target feasibility there, geometry lists and least costs |
| [orders](orders.csv) | 2,744 | First matches by geometry. Use only eligible IDs. The signed order IDs and link numbers pair in order. |
| [onsets](onsets.csv) | 34,496 | First history, target and four saved matches per scenario, mode and scope |
| [ranges](ranges.csv) | 668 | Intervals of ε with fixed reachable tiles, state, union lists and costs. A joint tile here attains the unfiltered union. |
| [by_map](by_map.csv) | 47,168 | Every one of the 536 possible-target intervals with all 88 selections |

Join `by_map` by scenario, mode, interval and scope.
Its vectors follow cost order 0,1,2,4. The four `groups`
index [R432 certificates](../r432/groups.csv) for the
unions. `orders` and `disjoint` give the order counts
and disjoint maxima in the unions. `attainable` gives
the four largest disjoint counts actually possible at
one setting per choice. `full_tiles` identifies where
each whole list occurs, or 0 if nowhere. `best_tiles`
identifies tiles attaining the actual maxima. In an
eligible row a blank `joint_lists` or `joint_maxima`
means no single tile attains the corresponding four
results. For local certificates look up the tile's
geometry lists at the same scope. Compare `least` across
all settings with `local_costs` at individual settings.

| Motion with the readings | Rows | What to read |
|---|---:|---|
| [motion](motion.csv) | 715 | Error, threshold for a small-change fit, sharp upper limit with equality flag, limiting signed transition and simple limit |
| [fits](fits.csv) | 1,296 | Example band and largest change for each end of 648 feasible probes |
| [extremes](extremes.csv) | 3,532 | True zero, both step magnitudes and both raw endpoints for those examples |
| [changes](changes.csv) | 1,151 | Each connected part of the signed change zᵢ₊₁−zᵢ, over all consistent sequences at this error |

Join these by scenario and sample, adding `end` for
the two examples. In the motion and profile tables
transition i with sign +1 means zᵢ₊₁−zᵢ, with −1 its
negative. Transition and sign 0 mean no transition.
An impossible history has no sharp upper limit.

| At selected errors | Rows | What to read |
|---|---:|---|
| [summary](summary.csv) | 2,860 | The same 715 samples in four modes. They include every profile and decision boundary, gaps and selected examples. |
| [bands](bands.csv) | 2,834 | Edge regions. Each populated cell gives an upper bound on the term in its heading. |
| [pieces](pieces.csv) | 6,959 | A band at each reachable tile, actual D, missed reading indices and target feasibility |
| [assignments](assignments.csv) | 16,870 | Raw endpoints, steps, mismatch, offsets and errors. `change` is signed from the preceding check, blank at the first. `reading_error` uses the linear zero reading where available. |
| [positions](positions.csv) | 3,788 | Each connected part of the individual zero projection over a tile with the readings retained |
| [offsets](offsets.csv) | 7,424 | Every allowed true-offset interval at the example band |
| [results](results.csv) | 23,628 | Four choices at each feasible target example. Geometry and witness IDs pair in order. |
| [witnesses](witnesses.csv) | 548 | Distinct absolute two-explanation mark records. Here `delta` is the 0.8 µm grid pitch. |

Join by scenario, sample and mode, then tile where
applicable. A blank list in `results` means the target
can occur but no geometry matches at this choice.
[Follow the extra match](#follow-the-extra-match) uses
`B-middle`, sample 4, `sharp`, tile 4, `two` and
witness 52. Only the direct test supplies `positions`.
Every mode has actual sequences in `assignments`.

## What is hardest to do in water?

**Producing the flow.** Can different launches repeat
the gap, tilt, circulation and core profiles **together**
at a common age? In the [9 mm model](../OVERVIEW.md)
the partner slows spreading by about 8.28 mm²/s while
the area still grows by about 0.50 mm²/s. This calculation
changes how a record is interpreted. It adds no new
launch, evolution or reproducibility evidence.

**Measuring it.** Can a separate observation through
the filled tank locate the same physical zero at the
instant of **each relevant check**? In the five-check B
example the two endpoint positions at check 3 are exact
by assumption. They force x+y = 0.36 µm but leave the
zero and the split between x and y uncertain. An upper
bound on z₃ can exclude the misleading match even when
a larger change elsewhere remains possible. Saving just
the largest change loses both the location and the
check to which that restriction belongs.

1. Keep the two raw endpoint positions and intervals,
   bracket, directions, circular readings and allowances
   for each occurrence. Associate the independent zero
   readings and their uncertainties by time with the
   same physical reference. Preserve missing entries
   and repeats in order. Keep the phase and direction
   references distinct.
2. Compare the smallest possible change with the largest
   allowed by all the observations. A stationary fit
   cannot certify stationarity. A return to the initial
   zero cannot rule out a large intermediate excursion.
   The line segments in the [figure](lag_readings.png)
   connect observation indices only. Even exact checks
   do not bound motion **between** the recorded instants.
3. Look separately for approach effects, drift, horizontal
   alignment errors and changes on independent redrawing.
   Could every zero reading have the same offset from the
   independent reference? A shared additive error cancels
   in a difference of two indicated positions but can
   still move both relative to the raw endpoints. The
   independent intervals here impose no such shared
   relation.

No reading accuracy, drift rate, probability or equipment
tolerance follows. This comparison stops at independent
readings. It leaves the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops in place.

## Clean replay

Before this comparison verify 48,128 older entries
plus the 29 R374 interruption hashes. Reproduce
[R435](../r435/REPLAY.md#clean-replay) from a fresh
disk export, including the 22 phases, 52 extended
parts and 103 documented reader commands. Bind the
[plan](PLAN.md) and [inputs](inputs.sha256) before
the new calculation.

For R436 begin at the root of a fresh disk export of
this result. Use the [recorded environment](resources.txt).
The [driver](replay.sh) uses the [common setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON
as needed. Put the numerical Python first on PATH
and use the same SciPy location on PYTHONPATH. Plot
with the separate plotting Python and PYTHONPATH unset.
Keep numerical libraries at one thread. Use disk scratch
and limit address space to 1,536 MiB (`ulimit -v 1572864`
in Bash). Invoke the lines **separately in order** with
a 420 s limit per command and phase. Keep local raw logs
with UTC, elapsed clocks, peak memory and exit status.
Preserve each result before the next caller. The
[signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional.

    timeout 420 bash docs/physics-first/r436/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r436/replay.sh maps
    timeout 420 bash docs/physics-first/r436/replay.sh traces
    timeout 420 bash docs/physics-first/r436/replay.sh comparisons
    timeout 420 bash docs/physics-first/r436/replay.sh response
    timeout 420 bash docs/physics-first/r436/replay.sh rounding
    timeout 420 bash docs/physics-first/r436/replay.sh recording
    timeout 420 bash docs/physics-first/r436/replay.sh starts
    timeout 420 bash docs/physics-first/r436/replay.sh intervals
    timeout 420 bash docs/physics-first/r436/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r436/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r436/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r436/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r436/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r436/replay.sh lag_band
    timeout 420 bash docs/physics-first/r436/replay.sh lag_report
    timeout 420 bash docs/physics-first/r436/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r436/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r436/replay.sh lag_mismatch
    timeout 420 bash docs/physics-first/r436/replay.sh lag_zero
    timeout 420 bash docs/physics-first/r436/replay.sh lag_sequence
    timeout 420 bash docs/physics-first/r436/replay.sh lag_readings
    timeout 420 bash docs/physics-first/r436/replay.sh tests

The first phase runs 2,757 prerequisites. Rebuild
607 earlier products and 25 new ones. Compare every
byte. Check the seven R375 and six R376 direct tables
at `maps` and the 18,924 R405 primal and dual optima
at `response`. The last phase repeats the prerequisites
and adds 105 tests for 2,862 total. The driver checks
prior entries, interruption hashes, 1,531 inputs and 43
results at both ends of every phase. Then run the
[63 extended parts](#extended-checks) under the same
limits and compare the totals by family.

    timeout 420 python -BS -m tests.check_ring_lag_readings lattice0
    timeout 420 python -BS -m tests.check_ring_lag_readings lattice1
    timeout 420 python -BS -m tests.check_ring_lag_readings lattice2
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks0
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks1
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks2
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks3
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks4
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks5
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks6
    timeout 420 python -BS -m tests.check_ring_lag_readings ranks7
    timeout 420 python -BS -m tests.check_ring_lag_readings history0
    timeout 420 python -BS -m tests.check_ring_lag_readings history1
    timeout 420 python -BS -m tests.check_ring_lag_readings cross0
    timeout 420 python -BS -m tests.check_ring_lag_readings cross1
    timeout 420 python -BS -m tests.check_ring_lag_readings cross2
    timeout 420 python -BS -m tests.check_ring_lag_readings cross3
    timeout 420 python -BS -m tests.check_ring_lag_readings cross4
    timeout 420 python -BS -m tests.check_ring_lag_readings cross5
    timeout 420 python -BS -m tests.check_ring_lag_readings cross6
    timeout 420 python -BS -m tests.check_ring_lag_readings cross7
    timeout 420 python -BS -m tests.check_ring_lag_readings cross8
    timeout 420 python -BS -m tests.check_ring_lag_readings cross9
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings0
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings1
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings2
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings3
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings4
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings5
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings6
    timeout 420 python -BS -m tests.check_ring_lag_readings spacings7
    timeout 420 python -BS -m tests.check_ring_lag_readings marks0
    timeout 420 python -BS -m tests.check_ring_lag_readings marks1
    timeout 420 python -BS -m tests.check_ring_lag_readings marks2
    timeout 420 python -BS -m tests.check_ring_lag_readings marks3
    timeout 420 python -BS -m tests.check_ring_lag_readings marks4
    timeout 420 python -BS -m tests.check_ring_lag_readings marks5
    timeout 420 python -BS -m tests.check_ring_lag_readings marks6
    timeout 420 python -BS -m tests.check_ring_lag_readings marks7
    timeout 420 python -BS -m tests.check_ring_lag_readings marks8
    timeout 420 python -BS -m tests.check_ring_lag_readings marks9
    timeout 420 python -BS -m tests.check_ring_lag_readings marks10
    timeout 420 python -BS -m tests.check_ring_lag_readings marks11
    timeout 420 python -BS -m tests.check_ring_lag_readings marks12
    timeout 420 python -BS -m tests.check_ring_lag_readings marks13
    timeout 420 python -BS -m tests.check_ring_lag_readings marks14
    timeout 420 python -BS -m tests.check_ring_lag_readings marks15
    timeout 420 python -BS -m tests.check_ring_lag_readings marks16
    timeout 420 python -BS -m tests.check_ring_lag_readings marks17
    timeout 420 python -BS -m tests.check_ring_lag_readings marks18
    timeout 420 python -BS -m tests.check_ring_lag_readings marks19
    timeout 420 python -BS -m tests.check_ring_lag_readings marks20
    timeout 420 python -BS -m tests.check_ring_lag_readings marks21
    timeout 420 python -BS -m tests.check_ring_lag_readings marks22
    timeout 420 python -BS -m tests.check_ring_lag_readings marks23
    timeout 420 python -BS -m tests.check_ring_lag_readings reader0
    timeout 420 python -BS -m tests.check_ring_lag_readings reader1
    timeout 420 python -BS -m tests.check_ring_lag_readings reader2
    timeout 420 python -BS -m tests.check_ring_lag_readings reader3
    timeout 420 python -BS -m tests.check_ring_lag_readings reader4
    timeout 420 python -BS -m tests.check_ring_lag_readings reader5
    timeout 420 python -BS -m tests.check_ring_lag_readings reader6
    timeout 420 python -BS -m tests.check_ring_lag_readings reader7

Run the 120 [reader commands](#reader) in printed
order under the same limits. Compare the combined
standard output to the SHA-256 in the [record](resources.txt).
For the second digest precede each output with one
UTF-8 line containing a dollar sign, a space, the
unindented command exactly as printed including quotes,
and LF. Concatenate without other separators.
