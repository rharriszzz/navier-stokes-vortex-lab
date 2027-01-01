# One shared correction for the zero readings

[Report](../RING_LAG_BIAS.md) · [Figure](lag_bias.png) · [Fixed plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification](resources.txt)

**Scientific R437 · Request R452.** Suppose the scale used to
read a zero can be displaced by one unknown amount throughout
a calibration. How much information would we lose if we allowed
a new displacement at each check?

In [Narrow B](#two-narrow-records), one count suffices with
one common correction. Separate corrections can raise the
requirement to four. In [a second B example](#the-same-absolute-changes),
even the complete set of possible *absolute* changes is identical
in the two calculations. The difference is whether the zero
can move upwards. In [another record](#sixteen-twenty-or-twenty-six)
the two calculations agree on every individual match but
disagree on how many can occur together.

* [Record and references](#what-the-record-contains) and
  [the two models](#one-correction-or-several) specify what
  is held fixed.
* [Band and correction](#keeping-a-band-and-a-correction-together),
  [sharp motion](#how-far-could-the-zero-have-moved) and
  [target decisions](#first-history-target-and-match) give
  the exact calculations.
* [Worked examples](#two-narrow-records) and
  [totals](#what-changed-across-the-examples) show where
  relaxing the correction changes the answer.
* [Reader](#reader) and [table guide](#reading-the-tables)
  give the commands and the keys to the individual certificates.
* [Independent checks](#independent-checks), [clean replay](#clean-replay)
  and [limits in water](#what-is-hardest-to-do-in-water)
  describe the evidence and its scope.

## What the record contains

Start from [R436](../r436/REPLAY.md#what-the-record-contains).
The [reconstruction](../../../physics_first/ring_lag_bias_inputs.py)
recovers its 24 tables with 159,799 data rows, comparing every
field. Preserve the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths and point repeats, five positions
per outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. No new sample is taken.

### What must be told apart on a single map?

In [the pair problem](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
an accurate pair of tracings gives two estimates of the
initial slowing of spreading within 1% of its modeled value.
An incompatible pair has no one value fitting both estimates
to that accuracy, even allowing for the numerical uncertainty.
Could the pair of each kind leave the same saved information?
Also test whether a miss and a moved pass can look alike with
the original identified.

| Problem | Classes compared | Exclusions | Orders before positions | With both signed changes |
|---|---|---|---:|---:|
| Pairs | 146 incompatible and 1,023 accurate | 1,831 other pairs | 14,925 × 2 | 377 |
| Known original | 100 misses and 138 moved passes | 2 open readings and 10 unchanged originals | 1,380 | 49 |

For pairs use both relative orders. Reversal exchanges the
ends on both sides together. It negates all four movements
and both signed changes in circulation, exchanges start and
end marks and leaves counts unchanged. For the second
problem keep drawing 0 first.

Keep [31,230 order identities](../r405/orders.csv),
[common numerical assignments](../r397/REPLAY.md),
[joint products, residuals and exclusions](../r398/REPLAY.md)
and the [R405 audit](../RING_FRONTIER.md). Starting heights
and movements leave 66 candidate orders for pairs, in
[seven geometries](../r432/geometry.csv), and none for
identified originals. After both signed circulation tests
the only positional geometry left is 1425. These are its
three disjoint orders. They respond alike to every band
under either horizontal assumption.

| Narrow width (mm) | Order ID | [Signed link](../r432/circulation.csv) | Joint products |
|---:|---:|---:|---|
| 0 | 13285 | 76 | 1/1 and 1/2 |
| 0.1875 | 16435 | 76 | 1/1 and 1/2 |
| 0.5 | 19375 | 69 | 1/1 and 1/2 |

### Phases and saved counts

All lengths in this comparison are in µm unless another
unit is indicated. Write f and v for the facing and far
vertical phases. Reserve u for the correction of a linear
zero reading.

    δ = 0.8               h = δ/2 = 0.4             g = 0
    mark(y,f) = floor((y−f)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−f)         distance(t,r) = |wrap(t−r)|

Maintain ties up and reuse. Each explanation has its own
stationary grid, with one horizontal phase on both sides.
Known horizontal alignment also shares that phase between
explanations. Hidden alignment lets them differ. Each
explanation has its own shift s in the same closed [a,b]
within [−h,h]. The two endpoint shifts −h and h are distinct.
Both centers are at −s.

Keep both starting heights and the horizontal and vertical
movements on each side, facing first. Three reference heights
on each side are −1−s, −s and 1−s. Differences of successive
grid indices give the lower and upper counts on that side.

| Column | Extra reference counts saved | Cost |
|---|---|---:|
| `none` | None | 0 |
| `lower` | Lower facing | 1 |
| `two` | Lower facing and upper far | 2 |
| `all` | Lower and upper on both sides | 4 |

Use positions alone or also require both signed changes
in circulation. For an existing record use only its saved
column. The other choices answer conditional questions.

Each explanation must have a **single** true offset λ
satisfying the target's bound ν, direction and circular
reading ℓ with closed error η. Here ν,η lie in [0,h]
and ℓ in [−h,h). The two λ values need not agree.

    |λ| ≤ ν               distance(λ,ℓ) ≤ η
    N   negative          λ < −m
    U   unresolved        −m ≤ λ ≤ p
    P   positive          p < λ

One unresolved band [−m,p], including both ends, with
m,p in [0,h], applies to all the observations and target
explanations. If supplied, exact values of m,p are further
conditions. A simultaneous test across maps also has to
use one band.

### Raw positions at each check

At check i measure two steps on opposite sides of one
physical zero zᵢ. Keep the two closed raw endpoint intervals,
common step bracket, two directions, two circular readings
and errors. Within a check suppress i and write

    A ≤ r₊ ≤ B             C ≤ r₋ ≤ E
    x = r₊ − z             y = z − r₋
    0 ≤ l ≤ x,y ≤ k ≤ h    |x−y| ≤ κ
    distance(+x,ℓ₊) ≤ η₊   distance(−y,ℓ₋) ≤ η₋.

Test the directions at wrap(+x) and wrap(−y). **Both
half steps give −h**. The forward half step therefore
tests the negative edge. The raw positions and z use
ordinary linear distances. The two steps have one z even
when neither raw endpoint is exact.

Fix ρ,κ in [0,h]. Require −ρ ≤ zᵢ ≤ ρ at every check.
Keep the observations in acquisition order, including
repeats with separately chosen endpoints and positions.
There is no external restriction on changes between the
zeros beyond the radius. Preserve the direction and phase
references separately from the linear position scale.

## One correction or several

At a fixed subset of occurrences, cᵢ in [−ρ,ρ] is the
indicated position of that same physical zero. A missing
reading adds no condition. In particular a missing reading
and a reading of 0 have different meanings.

Fix the individual absolute allowance ε₀ in [0,2ρ] **before**
each comparison. Only β varies, from 0 through 2ρ, including
both ends. Compare these two models at every β.

    shared       |u| ≤ β           |zᵢ − cᵢ − u|  ≤ ε₀
    separate     |uᵢ| ≤ β          |zᵢ − cᵢ − uᵢ| ≤ ε₀

All the first rows share the very same u. The second
calculation can use one uᵢ per measured occurrence. The
residual errors can vary independently within their bounds,
subject to every other observation. This is a description
of allowed values. No distribution is assumed.

The corrections affect **only** the cᵢ. Raw endpoint
intervals, brackets, direction references, circular readings,
target shifts and grid marks stay fixed. The calculation
asks about all admissible assignments. An example assignment
is never an estimate of the correction or of a physical path.

### A direct test on any proposed sequence

Put aᵢ = zᵢ − cᵢ at measured indices only. Each requires
u in the closed interval [aᵢ−ε₀,aᵢ+ε₀]. Their intersection
with [−β,β] is

    [max(−β, max aᵢ − ε₀), min(β, min aᵢ + ε₀)].

It is nonempty exactly when both tests below pass.

    max |aᵢ| ≤ ε₀ + β               magnitude
    max aᵢ − min aᵢ ≤ 2ε₀           spread

Indeed each lower end must be at most every upper end.
Comparisons with ±β give the first test. Comparing the
reading intervals with one another gives the second.
The spread uses **all** measured pairs, including readings
separated by unmeasured checks. When there are no readings
take both statistics as zero and allow every u in [−β,β].

The separate calculation needs just the magnitude test.
For example choose each uᵢ by clipping aᵢ to [−β,β].
For a fixed path that meets all the step conditions the
least separate bound is

    β* = max(0, max |aᵢ| − ε₀).

For a common correction the answer is the same β* if
the spread test passes and **never** otherwise. A path
can be lost outright. Merely increasing the common bound
cannot restore it. The [path costs](pieces.csv) and the
reader apply this test even to examples from the separate
calculation.

### Consequences and controls

* At β = 0 both models give [R436](../RING_LAG_READINGS.md)
  at ε = ε₀. The separate model is exactly R436 at
  ε = min(2ρ, ε₀+β) for all β. A previous strict entry at
  ε₀ becomes β > 0. An inclusive entry there becomes β ≥ 0.
* Since |aᵢ| ≤ 2ρ, the magnitude test becomes redundant
  by β = 2ρ−ε₀. Both **path sets** then stay fixed.
  Possible u values for the same path can still expand.
  The spread condition can exclude a common explanation
  all the way through β = 2ρ.
* With no more than one reading the spread test is automatic.
  The models also agree at ρ = 0 or ε₀ = 2ρ. With no readings
  recover the radius-only problem. Empty and single-check
  histories have no transition. They have largest change 0
  whenever feasible.
* When all checks have cᵢ = 0 and ε₀ = 0, the common model
  requires one physical position zᵢ = u at radius min(β,ρ),
  recovering [R434](../RING_LAG_ZERO.md). Different exact
  readings can force different positions even with one
  correction.
* A common correction cancels from a difference of readings.
  At any two measured checks the signed motion must satisfy
  |(zⱼ−zᵢ) − (cⱼ−cᵢ)| ≤ 2ε₀. A large β permits a collective
  displacement. It cannot enlarge this particular interval.

### Fixed examples

The [plan](PLAN.md) and [1,575 inputs](inputs.sha256) were
bound before the comparison. The [generator](../../../physics_first/ring_lag_bias_cases.py)
uses all 98 R436 records at ε₀ = 0, all 97 with positive
ρ at ε₀ = 0.010, and six more fixed allowances at each of
12 named records. That gives 267 comparisons. The name
before `@` identifies the [original](../r436/cases.csv).
An optional suffix gives ε₀ as an exact fraction. The base
name in the tables uses ε₀ = 0.

Each comparison retains the same checks, readings, ρ, κ
and target throughout. The [cases](cases.csv) and
[steps](steps.csv) are sufficient to recreate the inputs.
Separate controls include other missing-reading subsets,
arbitrarily small strict tests and histories with known
edge distances. They do not enter the 267-case totals.

## Keeping a band and a correction together

The [calculation](../../../physics_first/ring_lag_bias.py)
uses rational endpoints, with separate flags for equality.
It carries u explicitly. The [independent check](#independent-checks)
eliminates u first and works from the raw observations by
shortest paths.

### One occurrence

Split each wrapped reading at the circular cut, at zero
and at the forward half step as needed. Intersect with
the bracket. For each allowed combination of components
retain the inequalities in m,p,z,x,y. For example an
ordinary positive step x requires p < x. If unresolved,
x ≤ p. At x = h the corresponding tests use m and the
negative direction, since wrap(h) = −h. The backward
magnitude y uses m. Exact zero can only be unresolved.
Keep open ends, closed ends and isolated points separately.

The [R434 pair calculation](../../../physics_first/ring_lag_zero.py)
writes each bound as a sum of at most two signed variables
against a constant. This includes both raw positions x+z
and z−y, and both inequalities for |x−y| ≤ κ. To remove a
variable compare **every** lower bound with **every** upper
bound, making the result strict if either source is strict.
Cancel opposite terms. Divide a doubled term and its bound
by two. A false constant rejects the component. Keep the
tighter of two bounds in the same direction, preferring a
strict bound at a tie.

This [elimination](../../../physics_first/ring_lag_zero_constraints.py)
is exact over the reals. The lower and upper comparisons
say precisely when there is a common allowed value, even
if only one point could work. Each comparison retains
at most two signed terms. Removing x,y gives a union of
components in m,p,z.

Restore the radius at each occurrence. For a reading c
add the following two rows to each component.

| Model | First row | Second row |
|---|---|---|
| Shared | z−u ≤ c+ε₀ | −z+u ≤ ε₀−c |
| Separate | z−β ≤ c+ε₀ | −z−β ≤ ε₀−c |

If the reading is absent omit both rows. A repeated
observation uses its own local z and its own c if present.

### Intersect before removing the shared variable

Begin with the band rectangle, 0 ≤ β ≤ 2ρ and, for the
common model, u−β ≤ 0 and −u−β ≤ 0. For each occurrence

1. Remove the local z from each alternative while keeping
   m,p,u,β together. The separate version has no u.
2. Intersect every surviving component of the prefix with
   every new alternative. Reject empty intersections, exact
   duplicates and components contained by literal inclusion
   of inequalities. Keep every other possibility.
3. Save the local alternatives with their z for later use.

Inductively the union describes exactly the prefixes having
a common assignment to the retained coordinates. Overlap
between components is allowed. In particular a component
is never counted as a new tracing order.

The [joint table](joint.csv) gives the whole shared set
in m,p,u at β = 2ρ. For **any** β simply intersect that
table with −β ≤ u ≤ β. This works because every other
shared row is independent of β. For decisions over β,
instead remove u from the whole history, obtaining the
two [unions in m,p,β](constraints.csv). Eliminating u
before intersecting the checks would implement the
separate model.

At fixed β the reachable corrections are a union of exact
intervals obtained by eliminating m,p. A specified rectangle
in m,p can first be imposed to condition on a target tile.
For the possible positions at one occurrence, restore its
local alternatives **inside the whole joint set**, then
project onto z. This is exact since a restored local
choice can replace its earlier witness at fixed shared
coordinates. Different positions in the resulting marginal
sets need not go together.

## How far could the zero have moved?

Consider only the history, with any known edge distances
still imposed. Do this **before** intersecting with a
target. For n checks put

    D = maxᵢ |zᵢ₊₁ − zᵢ|            if n ≥ 2
    D = 0                            otherwise.

The upper limit is the supremum of D over all fitting
sequences, corrections, steps and bands. A second flag
tells whether some fit attains it. There is no upper
answer for an impossible history. A small value witnessed
by one fit gives no upper guarantee on other fits.

### Exact signed changes

Restore the local alternatives for adjacent positions z,w
in the same whole-history component, with distinct position
coordinates and the **same** u. Remove m,p,u. The result is
a union in z,w,β. Isolating just these two checks at the
start would lose restrictions from the rest of the history.

At fixed β in one nonempty component, let a = inf z,
b = sup w, each with its contact flag after eliminating
the other coordinate. Let d be the tightest explicit
upper bound on w−z, omitted when absent. Then

    sup(w−z) = min(b−a, d).

To see this, consider the corner (a,b). Set aside the
cap on w−z. For an upper bound on z+w, approach w = b
in the component, then decrease z to a. For a lower
bound, approach z = a and increase w to b. The corner
therefore satisfies the closed versions of both bounds.
A bound on z−w can only improve at that corner. If both
individual endpoints are attained, the same argument
with actual points preserves strict inequalities.

When b−a ≤ d the corner is in the closure. Attaining
b−a requires both endpoints. At a tie d must include
equality too. If d < b−a, take the segment from any
actual point toward the corner. Until it meets w−z = d
every other required strict row remains strict. Thus an
included d can be reached and an excluded d approached.
The segment argument also handles any unattained corner.

Exchange z,w for the other sign. In one convex component
the two limits and their flags give the entire signed
interval. Merge intervals across components, preserving
gaps and singletons. The [changes](changes.csv) are
marginals for individual transitions. Their extremes need
not be simultaneous. For the maximum D one winning
transition suffices, since the set of transitions and
signs is finite.

### An exact profile for the full range of β

A row mixing β with another variable can only contain
−β. Any combination of two such terms leaving no other
variable just constrains β. Consequently an individual
upper bound on a signed position is constant or has slope
one. Explicit difference caps are constant. For one
orientation of a transition within a component the upper
answer thus has the form

    minⱼ (aⱼ + bⱼ β)                bⱼ ∈ {0,1,2}.

The component becomes available at a first β, possibly
excluded, and stays available through 2ρ. At the minimum
**every** tied constraint has to include equality. Take
the maximum of these limits across active components,
orientations and transitions. At the maximum **one**
tied winner admitting equality suffices.

The [profile routine](../../../physics_first/ring_lag_readings_bounds.py)
splits at domain ends, component entries and every
intersection of lines of different slopes within the
domain. On an intervening open interval the active
components, line order and persistent ties are fixed.
Test the points separately, including 0 and 2ρ. Join
adjacent parts only if their reported formula, transition,
sign and contact agree. This explains why the
[profiles](profiles.csv) sometimes have two rows with
the same numerical formula. Neither a β grid nor interpolation
between samples is used for the proof.

### Actual examples and small changes

For an included upper limit require the winning signed
change to be at least that value. For an excluded one
require it to exceed the limit minus any positive rational
τ. Restore the two positions in the joint region, impose
this extra inequality and pick m, then p, then u where
applicable, then z and w, each from its **conditional**
projection. At the same band and correction fill in the
other positions. In the separate calculation choose the
individual uᵢ consistent with those positions.

For each pair intersect the original step windows with
the translated endpoint intervals. Choose x consistent
with some y satisfying the mismatch cap, then y in its
section at x. Recover r₊ = z+x and r₋ = z−y. Check the
bracket, both raw intervals, wrapped directions, phase
errors, mismatch and zero readings directly. A supplied
whole path must pass both the reading test and every
physical check. A position from one fit and a correction
from another may fail.

For a proposed change cap Δ the **existence** question
uses a different construction at fixed β. At fixed m,p,u,
start with the allowed zero intervals at the first check.
Widen the reachable intervals by Δ at both ends, preserving
contact, then intersect with the next allowed intervals.
Repeat and trace back. This keeps one intermediate z for
both of its neighbors. In the separate version fix just
m,p before doing this.

For unknown band and correction, carry them as coordinates
through the [R435 recurrence](../r435/REPLAY.md#unknown-edges-and-all-changes-at-once).
In each component require the preceding zero interval to
exist before widening its rows. Each row has a constant
plus a nonnegative multiple of Δ on the right. Elimination
adds the coefficients and divides by two for doubled terms.
Comparisons leaving no position variable can still require
a strictly positive Δ. Remove the final position, u and
the edges. The strongest lower threshold gives the
infimum in that component. The earliest of the surviving
components gives the first possible cap and its contact.
For an actual fit choose a band and u from the feasible
set at **that cap** before tracing back.

[Motion](motion.csv) records both answers at each probe.
[Small and large fits](fits.csv) and their [raw assignments](extremes.csv)
attain included limits or come strictly within 10⁻⁶ µm
of excluded ones. This tolerance is only for examples.
No inequality is loosened in the comparison. The reader
can evaluate either end at any supplied rational β.

## First history, target and match

The [audit](../../../physics_first/ring_lag_bias_audit.py)
partitions the band square into [target tiles](tiles.csv)
with constant offset feasibility and match lists. A
tile can describe an impossible target. Its bands can
still support calibration histories.

For each tile intersect the exact m,p,β components with
its rectangle, including all open and closed edges.
Eliminate m,p. For each nonempty result the allowed β
values form an upper interval in [0,2ρ]. Increasing β
always preserves an actual assignment. The earliest
left end is the entry. If several components tie, any
one admitting that end gives contact. No component means
`never`. Order inclusive entries before strict entries at
the same value. This handles a singleton at 0 or 2ρ too.

| Event | Take the earliest entry over these tiles |
|---|---|
| History possible | All tiles |
| Target possible | Tiles with feasible offsets |
| Match for one eligible order | Feasible tiles containing its geometry in the saved column |
| A specified collection together | Feasible tiles containing every required geometry in its requested column |

At each event compute the union over the tiles reached.
An impossible history, impossible target and missing
signed circulation link are distinct outcomes. Once
those tests pass, the saved choice separates if its
eligible order list is empty. Otherwise there is a match,
at some or all feasible settings. The least sufficient
choice is the first empty column in the nested order.
If no column is empty even four counts can match.
The [ranges](ranges.csv) cover the continuum. The
[thresholds](onsets.csv) distinguish included and
strict entries and the absence of any entry.

A relaxation can only add tiles. For a particular
eligible order the separate threshold cannot be later
than the common one. When both targets are feasible
and there is a link, the least sufficient choice can
only stay the same or get more demanding.

### How many orders can occur together?

Use the [matching and cover certificates](../r432/groups.csv)
for **each** geometry list, in every selection of problem,
map, horizontal alignment and measurement. A matching
exhibits disjoint orders and a vertex cover of the same
size proves maximality. Do this once for the union, then
separately for each reachable tile supporting a target.

* The union lists every order that can occur somewhere.
  Its matching size is an upper bound on any one setting.
* For a given column the largest **local** matching is
  the attainable disjoint maximum. A tile can witness a
  full list or a maximum without doing both.
* Separately ask whether one tile has all four full lists,
  and whether one tile attains all four local maxima.
  The [selections table](by_map.csv) records both tests
  and an attaining tile for each positive claim.

Any actual setting belongs to a tile. Conversely, take
one m,p in a reachable tile together with one feasible
correction, zero sequence, steps and endpoints. In the
separate model keep the **same vector** of corrections.
Use that setting across all maps. Within the tile the
matched geometries are constant. Realize each order
with its own two explanations respecting the saved
marks, horizontal rule and signed products. The
calibration need never change. This proves the tests
in both directions.

Since the choices are nested, the largest local cost
equals the robust cost. One setting already witnesses
the longest initial segment of nonempty columns.
This does not imply joint attainment of the union lists.
With both signed changes there is only geometry 1425.
A tile for its most demanding matching choice realizes
all its lists simultaneously.

## Two Narrow records

Use [the same two reports](../r435/REPLAY.md#both-original-records)
throughout this example. All lengths in the examples are
in µm. Use both signed circulation changes unless stated.
Both horizontal choices give the same signed decisions.

| Record | Shift s | Bound ν | Direction | Reading ℓ | Error η |
|---|---|---:|---|---:|---:|
| A | [−0.35,−0.25] | 0.25 | N | −0.175 | 0.0255 |
| B | [−0.001,0.001] | 0.20 | U | +0.35 | 0.25 |

In `A-middle` and `B-middle`, ρ = 0.030 and κ = 0.060.
Both [histories](steps.csv) contain five checks. At
check 3 use these exact raw endpoints.

| Record | r₊, r₋ | Bracket | Forward | Backward |
|---|---|---|---|---|
| A | +0.17, −0.17 | [0.10,0.20] | U +0.175 ± 0.025 | U −0.15 ± 0.05 |
| B | +0.18, −0.18 | [0.15,0.25] | P +0.175 ± 0.025 | N −0.20 ± 0.05 |

At the remaining checks require one exact magnitude on
both sides, with exact signed circular readings. In A
use 0.20 and P,N. In B use 0.10 and U,U. Exact raw
endpoints at the corresponding positive and negative
positions fix z₁ = z₅ = 0. The raw endpoints at checks
2 and 4 allow any z in the radius. Start with cᵢ = 0
at all five checks.

### Which end of the interval matters?

In A the two steps at check 3 give the conditions

    0.17−z₃ ≤ p < 0.20         0.17+z₃ ≤ m < 0.20.

The raw and circular restrictions together with these
inequalities allow −0.030 < z₃ ≤ 0.020. A four-count
match for [the negative target](../r431/REPLAY.md#the-negative-edge-in-example-a)
requires m < 0.15. This is possible exactly when
**z₃ < −0.020** is possible. At the boundary m ≥ 0.15
and two counts still suffice.

In B the inequalities are

    0.10 ≤ p < 0.18−z₃         0.10 ≤ m < 0.18+z₃.

Here −0.020 ≤ z₃ ≤ 0.030. A match with the lower
facing count already saved requires m ≥ 0.20. Thus it
is necessary and sufficient that **z₃ > +0.020** be
possible. Exactly +0.020 would require both m < 0.20 and
m ≥ 0.20. See [the four B tiles](#the-strict-corner).

Each fixed end with a reading requires |u| ≤ ε₀. The
loose checks cannot reduce the resulting limit on z₃
since their zeros can also stay at 0. For both records
the test for losing the cheaper choice is therefore

    shared       ε₀ + min(β,ε₀) > 0.020
    separate     ε₀ + β         > 0.020.

Necessity follows by the triangle inequality. For
sufficiency choose z₃ just beyond the indicated end of
the safe interval and use the correction of the same
sign as z₃, up to the permitted magnitude. This works
also at ε₀ = 0 in the separate calculation.

| Record | Position, horizontal hidden | Position, horizontal known | With signed changes |
|---|---|---|---|
| A before loss | 4 | 4 | 2 |
| A after loss | Even 4 can match | Even 4 can match | Even 4 can match |
| B before loss | 2 | 1 | 1 |
| B after loss | Even 4 can match | 4 | 4 |

The histories and targets are feasible throughout this
test. The table gives the least sufficient choice within
the four nested choices, including the option to save no
extra count. Follow a decision in [comparison.csv](comparison.csv)
and its matching geometries in [summary.csv](summary.csv).

    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --epsilon .01 --beta .01 --measurement combined --counts two --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --epsilon .01 --beta .010000000000000001 --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .01 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .010000000000000001 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle@1/100 --beta .015 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle@1/100 --beta .015 --counts all --horizontal known
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle@1/100 --beta .015 --counts two
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle@1/100 --beta .015 --counts two --horizontal known

### Follow the extra match

Set ε₀ = 0.010, β = 0.015. In B one correction permits
only tile 2. Separate corrections add tile 4, where
geometry 1425 can match with the lower count or with
both selected counts. The [figure](lag_bias.png) shows
one actual setting.

    m = 0.2025    p = 0.12875
    z = (0,0,0.02375,0,0)         uᵢ = (0,0,0.015,0,0)
    x₃ = 0.15625                  y₃ = 0.20375
    r₊₃ = 0.18                    r₋₃ = −0.18

The middle residual is +0.00875. All other residuals
are 0. The four remaining steps on each side have
magnitude 0.10 with raw endpoints ±0.10. Check 3
needs a correction in [0.01375,0.015]. Each other
check permits [−0.010,0.010]. The gap is 0.00375.
Even increasing β to 0.060 cannot make these five
positions compatible with a common correction.

The smallest separate β for **this sequence** is 0.01375.
For **some** sequence admitting the extra match, the
infimum is 0.010, excluded. Confusing an example with
an extremum would give a different threshold.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts lower --ids --limit 0
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .015 --edges .2025 .12875 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts two --order 13285
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts all --order 13285
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --epsilon .01 --beta .015 --measurement combined --counts all --ids

### What about a quiet fit?

With all five indications 0, a constant zero works at
every β. The sharp upper ends of D in these records are

    shared       2 min(ε₀,0.030)
    separate     2 min(ε₀+β,0.030).

The first bound follows by subtraction, the second
by the bounds around 0. Both also use the physical
radius. For the common correction choose u = 0.
In either model use opposite extremes at check 3 and
a loose neighbor, with the negative sign at check 3
in A and the positive sign in B. Equality holds except
at a limit of 0.060 in A. There z₃ cannot be −0.030
or +0.030. Both interior transitions touch check 3,
and each outer transition starts or ends at 0.

At ε₀ = 0.010 and β = 0.015 the two sharp limits are
0.020 and 0.050. Keeping just the common model's 0.020
as an external cap would already admit the extra match
in [the sequence calculation](../r436/REPLAY.md#the-informative-check).
Two steps of 0.015 from 0 reach 0.030 in B and two
return steps reach 0. The readings rule that out with
a shared correction.

    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --epsilon .03 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .03 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --epsilon .005 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .015 --beta .005 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .015 --beta .005000000000000001 --measurement combined

### Which readings to keep

Keep ε₀ = 0.010 and the same raw endpoints, including
the fixed zeros at 1 and 5. Removing a reading leaves
its raw endpoints and step observations in force.

| Readings retained | Subsets | Shared, β ≤ 0.010 | Shared, β > 0.010 | Separate, β > 0.010 |
|---|---:|---|---|---|
| No reading at 3 | 16 | Lose | Lose | Lose |
| 3 but neither 1 nor 5 | 4 | Keep | Lose | Lose |
| 3 and at least one of 1 or 5 | 12 | Keep | Keep | Lose |

Here **keep** means retain the cheaper choice in the
preceding table. Through β = 0.010 both models agree.
Check 3 needs a reading because no other reading limits
its position directly. If check 3 is the only one read,
the two models agree at every β. Adding readings only at
2 and 4 still lets z₂ and z₄ follow a common correction
slightly larger than 0.010 in magnitude, enough to lose
the guarantee. A reading at either fixed end rules out
every such correction. The [focused checks](../../../tests/test_ring_lag_bias.py)
include all 32 subsets for both records.

    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle-only --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle-only --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle-missing --epsilon 0 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle-missing --epsilon 0 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --zeros "0 ? 0 ? ?" --epsilon .01 --beta .06 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --zeros "? ? 0 ? 0" --epsilon .01 --beta .06 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle --zeros "? 0 0 0 ?" --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --zeros "? 0 0 0 ?" --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --unread --beta 0 --measurement combined --support

### If both end checks have some play

In `A-interval-ends` and `B-interval-ends` the raw
endpoints at checks 1 and 5 each have a half-width of
0.010. Both end zeros can now lie anywhere in
[−0.010,0.010]. All five indications still read 0
with ε₀ = 0.010. A common correction can now reach
±min(0.020,β). As soon as β exceeds 0.010, use

    d = min(0.005, β−0.010)
    u = 0.010+d      z₁ = z₅ = d
    z₂ = z₄ = u      z₃ = 0.020+d

in B. Reverse all these signs in A. All five residuals
have magnitude at most 0.010. The cost goes up although
the common model still has the **same** sharp motion
limit, 0.020 inclusive. The earlier extremizers with
u = 0 still work and subtraction still bounds D.
For any positive half-width at both ends one can also
take the minimum with that width in d. A test uses
10⁻¹⁸ at the exact contact and just above it.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-interval-ends --epsilon .01 --beta .015 --measurement combined --counts lower --ids --limit 0
    python -BS -m physics_first.ring_lag_bias_query --scenario A-interval-ends --epsilon .01 --beta .015 --measurement combined --counts all --ids --limit 0
    python -BS -m physics_first.ring_lag_bias_query --scenario B-interval-ends --epsilon .01 --beta .01 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-interval-ends --epsilon .01 --beta .010000000000000001 --measurement combined --support

### If the middle indication is displaced

Restore exact end checks. Take ε₀ = 0.010 and move
just c₃ by 0.010 towards the unfavorable side, negative
in A and positive in B. At β = 0 the extreme position
only touches the threshold. Every positive β loses
the cheaper choice in both models. Displace c₃ the
other way and the common model retains the cheaper
choice for every β. Separate corrections then lose it
only for β > 0.020. These changes follow by shifting
the interval for z₃ while leaving the interval for u
imposed by the fixed ends unchanged.

    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle-minus --epsilon .01 --beta .000000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle-plus --epsilon .01 --beta .000000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario A-middle-plus --epsilon .01 --beta .02 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle-minus --epsilon .01 --beta .020000000000000001 --measurement combined

### The strict corner

For the B target the true offset bound and circular
reading first leave {−0.20} ∪ [0.10,0.20]. The
negative point comes from 0.35 + 0.25 − 0.80. The
unresolved direction gives [four tiles](tiles.csv).

| Tile | m | p | Allowed offsets | Signed decision |
|---:|---|---|---|---|
| 1 | < 0.20 | < 0.10 | None | Impossible target |
| 2 | < 0.20 | ≥ 0.10 | Positive only | 1 |
| 3 | ≥ 0.20 | < 0.10 | Negative point only | 0 |
| 4 | ≥ 0.20 | ≥ 0.10 | Both signs | 4 |

Now use just the [two checks](../r436/REPLAY.md#the-narrow-b-corner)
of `B-shared` with ρ = 0.020 and κ = 0. Their brackets
and circular readings allow every magnitude in [0,h]
before applying the other conditions.

| Check | Directions | r₊ | r₋ | Equal magnitudes |
|---:|---|---|---|---|
| 1 | P,U | 0.11 | [−0.15,−0.07] | 0.11−z₁ |
| 2 | P,N | [0.15,0.23] | −0.19 | 0.19+z₂ |

We require p < 0.11−z₁ ≤ m < 0.19+z₂. Tile 4 thus
requires **z₁ < 0.010 < z₂**. Conversely any such
crossing within the radius works with m = 0.20,
p = 0.10. The boundary itself admits neither side
of this strict crossing.

Start with c = (0,0). Tile 2 works even at β = 0.
If ε₀ = 0 the two zeros are identical in the common
model, so one count always suffices. Separate
corrections permit four to be needed as soon as
β > 0.010. At β = 0.015 each z individually ranges over
[−0.015,0.015] under both rules. The common model
still cannot cross the corner.

For any ε₀ > 0 both models admit tile 4 precisely when
β+ε₀ > 0.010. In the common case u must lie in

    [−β,β] ∩ (0.010−ε₀, 0.010+ε₀).

If it does, choose the two zeros a sufficiently small
positive distance either side of 0.010. Even an
arbitrarily small positive allowance changes the
answer at β = 0.010. At ε₀ = 0.005 and β = 0.010
the allowed corrections for tile 4 are (0.005,0.010].
At β = 0.040 they are (0.005,0.015).

    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --beta .01 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --beta .015 --support --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --epsilon .005 --beta .005 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --epsilon .005 --beta .01 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --epsilon .005 --beta .04 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --epsilon .000000000000000001 --beta .01 --measurement combined --counts two

Move both indications to 0.010 in `B-shared-line`.
At ε₀ = β = 0 only tile 1 can occur. The history
works but the target does not. With ε₀ = 0 and β > 0,
a negative common correction admits tile 2 and a
positive one admits tile 3. The robust minimum is 1.
Separate corrections admit tile 4 and require 4.
At every positive ε₀ both models already require 4 at
β = 0. With both indications at 0.020, ε₀ = 0
and β = 0.010 only tile 3 works for the target and
even zero counts suffice. Keep these cases distinct.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-line --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-line --beta .000000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-line --epsilon .000000000000000001 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-high --beta .01 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-high --beta .010000000000000001 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-low --beta .04 --measurement combined --counts none

## The same absolute changes

Keep the two checks of [the strict corner](#the-strict-corner).
Set c = (0.020,0), ε₀ = 0.010. This is
`B-shared-down@1/100`. Here is the complete calculation
for all β in [0,0.040]. Define

    l = max(−0.020, 0.010−β)
    t = min(+0.020, 0.010+β).

| Quantity | Shared | Separate |
|---|---|---|
| z₁ by itself | [l,0.020] | [l,0.020] |
| z₂ by itself | [−t,t] | [−t,t] |
| z₂−z₁ | [−0.020−t,0] | [−0.020−t,t−l] |
| D = absolute change | [0,0.020+t] | [0,0.020+t] |
| Target at β = 0 | Impossible | Impossible |
| Signed minimum for β > 0 | 1 | 4 |

The calibration band imposes no further restriction
on these two positions before asking about the target.
For example m = 0.14, p = 0 fits every pair in the
radius. Thus the separate calculation permits the
full rectangle of the two individual ranges.

For one common u we need

    0.010+u ≤ z₁ ≤ 0.030+u
   −0.010+u ≤ z₂ ≤ 0.010+u

as well as the radius. Hence z₂ ≤ z₁. Equality is
possible at z₁ = z₂ = 0.010, u = 0. Choose
u = −min(β,0.010) to achieve z₁ = 0.020 and z₂ = −t.
Choose u = min(β,0.010) to reach z₂ = t with
z₁ = 0.020. Finally u = −min(β,0.030) allows
z₁ = z₂ = l. These endpoints prove the asserted
ranges since the feasible set in z₁,z₂,u is convex.
For separate corrections t−l is at most 0.020+t.
Taking the absolute value therefore gives **exactly
the same set of magnitudes** in both calculations.

Both histories work at β = 0, but neither can reach
a target tile. For β > 0 write d = min(0.010,β).
One common u = −d can lower both zeros to 0.010−d,
giving tile 2 for suitable edges. A common u = d
can raise them both to 0.010+d, giving tile 3.
A common correction cannot give tile 4. Separate
corrections −d and d allow z₁ = 0.010−d and
z₂ = 0.010+d, the required upward crossing. The
spread of zᵢ−cᵢ is then 0.020+2d, above 2ε₀.

At β = 0.005 every absolute change from 0 to 0.035
is possible. Separate corrections permit a rise of
0.010. For the shared model the possible u inside
tile 2 form [−0.005,0). Inside tile 3 they form
(0,0.005]. Neither permits the sign of u that the
other needs. A list of the two marginal position
intervals, even supplemented with the entire set of
absolute changes, would miss the distinction.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down@1/100 --beta 0 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down@1/100 --beta .000000000000000001 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down@1/100 --beta .005 --measurement combined --counts lower --ids --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down@1/100 --beta .005 --edges .2 .1 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down@1/100 --beta .04 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down --beta .01 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-down --beta .010000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-up --beta 0 --measurement combined

## Sixteen, twenty or twenty-six

Use `four-counts`, positions alone, horizontal alignment
hidden, all four counts. Set s in [0.05,0.225],
ν = 0.20, direction U, ℓ = −0.3125 and η = 0.2875.
Use ρ = 0.020, κ = 0. The brackets and circular
readings allow all magnitudes in [0,h].

| Check | Directions | r₊ | r₋ | Equal magnitudes |
|---:|---|---|---|---|
| 1 | U,N | [0,0.08] | −0.04 | 0.04+z₁ |
| 2 | P,N | 0.21 | [−0.25,−0.17] | 0.21−z₂ |

The calibration gives m < 0.04+z₁ ≤ p < 0.21−z₂.
In the [six target tiles](tiles.csv) the last column
can use these geometries. The [order lists](orders.csv)
and [matching certificates](by_map.csv) keep the map
and graph identities.

| Geometry | Edge conditions within this calibration | Disjoint matches |
|---|---|---:|
| 177 | m ≥ 0.025 and p ≥ 0.20 | 6 |
| 481 | m ≥ 0.025 | 10 |
| 1577 | m > 0.05 | 10 |

Geometry 1577 requires z₁ > 0.010. Geometry 177
requires z₂ < 0.010. With c = (0,0), ε₀ = 0 and
β ≤ 0.010, the first two rows work together with
both zeros at 0, m = 0.0325, p = 0.205. The third
cannot occur. At any greater β both interpretations
admit each row somewhere. One common correction now
requires both zeros to coincide. They can be on
either side of 0.010, but cannot be on opposite
sides. A common position above 0.010 allows the
last two rows together, giving 20 in tile 5.

| Individual allowance | Bound | Correction | Union, disjoint | Most together |
|---|---|---|---:|---:|
| 0 | β ≤ 0.010 | Either | 16 | 16 |
| 0 | β > 0.010 | Shared | 26 | 20 |
| 0 | β > 0.010 | Separate | 26 | 26 |
| Positive | β+ε₀ ≤ 0.010 | Either | 16 | 16 |
| Positive | β+ε₀ > 0.010 | Either | 26 | 26 |

For the last line set u = min(β,0.010) and
d = min(0.010, ε₀−|0.010−u|). Then d > 0.
Tile 6 works with

    z₁ = 0.010+d     z₂ = 0.010−d
    m = 0.05+d/2     p = 0.20.

For ε₀ = 0 and separate corrections use the same
construction with d = min(0.010,β−0.010) when
β > 0.010. These are actual simultaneous settings
for the three rows. The underlying comparisons may
have different shifts and true offsets. They use
one band and one calibration across the maps.

At β = 0.010 any positive ε₀ suffices for all 26.
For example take ε₀ = 10⁻¹⁸. A total change of just
2 × 10⁻¹⁸ can be enough. The union can conceal a
change of six in the attainable maximum even when
the two calculations give identical individual IDs.

    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --beta .01 --counts all --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --beta .010000000000000001 --counts all --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --beta .02 --counts all --ids --support
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --epsilon .000000000000000001 --beta .01 --counts all --ids --edges .0500000000000000005 .20
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --epsilon .005 --beta .005 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --epsilon .005 --beta .005000000000000001 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --epsilon .01 --beta 0 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --epsilon .01 --beta .02 --counts all --horizontal known
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --beta .02 --counts all --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts-line --beta .01 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts-down --beta 0 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts-up --beta 0 --counts all
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts-unread --beta 0 --counts all

## An excluded motion limit

Take `B-open-limit`. Use ρ = κ = 0.040. The
[first check](../r436/REPLAY.md#why-contact-matters)
fixes z₁ = 0 with both magnitudes 0.14 and both
directions U, requiring m,p ≥ 0.14. At the next
check the raw intervals, bracket and P reading
require x = 0.18 and y = 0.18+z₂. The N reading
of +0.20 ± 0.38 after wrapping permits y ≤ 0.18
or y ≥ 0.22. But y > m ≥ 0.14. Thus before using
the readings of the zero we have precisely

    z₂ in (−0.040,0] ∪ {+0.040}.

Every such z₂ works with m = p = 0.14. Only +0.040
can give m ≥ 0.20 and then m = 0.21, p = 0.16 works.
Use c = (0,−0.020). The negative side can approach
−0.040 at an effective allowance of 0.020, but cannot
reach it. The isolated positive point needs 0.060.

For the common correction, the zero fixed at 0
leaves an effective allowance of ε₀+min(ε₀,β) at
check 2. Separate corrections give ε₀+β, clipped
at 2ρ if necessary. The resulting sharp bounds at
ε₀ = 0.010 follow below.

| β | Shared | Separate | Signed minimum, shared | Signed minimum, separate |
|---|---|---|---:|---:|
| [0,0.010) | D ≤ 0.030+β | D ≤ 0.030+β | 1 | 1 |
| [0.010,0.050) | D < 0.040 | D < 0.040 | 1 | 1 |
| [0.050,0.080] | D < 0.040 | D ≤ 0.040 | 1 | 4 |

The same number, with different inclusion, records
the appearance of a new point on the *other side*.
The positive point never enters under a common
correction with this ε₀. At β = 0.050 and separate
corrections it uses u₂ = +0.050 and a residual
+0.010. Reversing the checks and readings reverses
the signed changes. D and the decisions stay fixed.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-open-limit --epsilon .01 --beta .009 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-open-limit --epsilon .01 --beta .01 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-open-limit --epsilon .01 --beta .049999999999999999 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-open-limit --epsilon .01 --beta .05 --measurement combined --support --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-open-reverse --epsilon .01 --beta .05 --measurement combined --support --counts lower --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-open-limit --epsilon .03 --beta .03 --measurement combined --support

### Isolated points and impossible histories

* In `A-isolated` and `B-isolated` one raw reference
  forces zero. The [other position](../r435/REPLAY.md#when-equality-decides)
  ranges in {−0.040} ∪ [0,0.030) in A and
  [−0.030,0] ∪ {0.040} in B. The indications are 0.
  Only the isolated position gives the extra match.
  Hence in the common case both ε₀ ≥ 0.020 and
  β+ε₀ ≥ 0.040 are necessary and sufficient. In the
  separate case just the second condition suffices.
  These are closed thresholds.
* In `B-singleton` the three zeros are 0.020, 0
  and the informative B position with indications 0.
  At ε₀ = 0.010 both models require β ≥ 0.010 to
  admit a history. The first two checks then force a
  common u = 0.010. The third cannot exceed 0.020
  and one count suffices throughout. With separate
  corrections that guarantee holds only at β = 0.010.
  With ε₀ = 0 the common history is impossible for
  every β.
* In `displaced-band` the [two pairs](../r436/REPLAY.md#one-band-for-both-checks)
  require |z₂−z₁| < 0.010. In detail the first
  requires p < 0.16−z₁ and m < 0.16+z₁ while the
  second requires p ≥ 0.15−z₂ and m ≥ 0.15+z₂.
  Their indications are −0.020 and +0.020. With a
  common correction z₂−z₁ ≥ 0.040−2ε₀. Thus the
  history needs ε₀ > 0.015 regardless of β. This
  suffices already at u = 0 by moving the two zeros
  equally towards one another. Separate corrections
  require just β+ε₀ > 0.015. All feasible versions
  retain the same one-count signed choice.
* In `full-change-swap` endpoints force z₁ = −h,
  z₂ = +h, c = (+h,−h). The residuals before correction
  are −2h and +2h. The common model needs ε₀ = 2h.
  The other needs β+ε₀ ≥ 2h. Where possible D = 0.8.
  There is no wrap on this linear scale.
* In `A-stages-from-zero` at ε₀ = 0.010 the history
  works at β = 0. The target requires the informative
  position below −0.0295 because y = 0.23+z, m ≥ y
  and m < 0.2005. A fixed end prevents a large enough
  common correction at every β. Separate corrections
  admit the target for β > 0.0195. Report an impossible
  target separately from a separated pair.

    python -BS -m physics_first.ring_lag_bias_query --scenario A-isolated --epsilon .02 --beta .019999999999999999 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_bias_query --scenario A-isolated --epsilon .02 --beta .02 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-isolated --epsilon .02 --beta .02 --measurement combined --counts lower --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-isolated --epsilon .019999999999999999 --beta .08 --measurement combined --counts lower --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-singleton --beta .02 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario B-singleton --epsilon .01 --beta .01 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-singleton --epsilon .01 --beta .010000000000000001 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario displaced-band --epsilon .015 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_bias_query --scenario displaced-band --epsilon .015 --beta .000000000000000001 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario displaced-band --epsilon .015000000000000001 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario full-change-swap --beta .8 --calibration
    python -BS -m physics_first.ring_lag_bias_query --scenario full-change-swap --epsilon .8 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_bias_query --scenario A-stages-from-zero --epsilon .01 --beta .0195 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario A-stages-from-zero --epsilon .01 --beta .019500000000000001 --measurement combined

## What changed across the examples

[comparison.csv](comparison.csv) overlays the two decision
partitions and the two motion profiles. Split at all
contacts and intervening crossings. Its 1,873 rows
cover every β in each of the 267 fixed comparisons.
They include single points. There is no weighting by
length, frequency, resolution or number of rows.

The following counts give a comparison one vote if the
specified change happens **anywhere** in its β domain
when moving from a shared to separate corrections. Several
changes can occur in the same comparison.

| Change | Comparisons |
|---|---:|
| A history becomes possible | 31 |
| A target becomes possible | 32 |
| Some extra tile becomes reachable, even if the target fails there | 103 |
| A larger sharp upper end where both histories work | 132 |
| Same upper number but equality becomes possible | 6 |
| An extra match where both targets work | 64 |
| More disjoint matches can occur together for some selection | 71 |
| More can occur together despite identical union lists | 7 |
| A change of least choice, positions alone, horizontal hidden | 54 |
| A change of least choice, positions alone, horizontal known | 63 |
| A change of least choice, positions and both signed changes | 63 |

In 223 comparisons both targets work somewhere.
Count the changes to the least choice only at settings
of β where both work. For the combined record, 45
changes take one count to four and 18 take two to a
match even with four. For positions with hidden alignment
36 take two to a match even with four and 18 take four
to such a match. With alignment known the corresponding
changes are 45 from one to four and 18 from four to a
match even with four. The 88 selections together find
the same 63 cases with some changed minimum.

Of the 32 new targets, 31 appear with a newly admitted
history. The remaining case is `A-stages-from-zero@1/100`.
In 164 comparisons the tiles agree throughout. In 96
there is neither a change to the tiles nor to the
upper end and its contact. This need not identify the
same set of fitted trajectories.

The 132 larger upper ends and the six gains of equality
occur in disjoint sets of comparisons. The latter are
`B-open-limit` and `B-open-reverse` at three individual
allowances, 0.010, 0.015 and 0.020. Only
[the downward record](#the-same-absolute-changes)
has a different signed minimum at a β with the same
sharp upper end and inclusion. The seven cases with
more simultaneous matches despite identical unions are
`four-counts`, `four-counts-high`, `four-counts-line`,
`four-counts-low`, `four-counts-up@1/100`, `four-margin`
and `four-repeated`.

The examples were chosen to include difficult contacts
and reversals. These counts describe the [fixed set](PLAN.md).
They do not estimate frequencies in a tank or in a
population of measurements.

## Reader

Run the [reader](../../../physics_first/ring_lag_bias_query.py)
from the repository root. It uses the standard library
and the saved order and mark information. See
[clean replay](#clean-replay) for the environment.
All distances in the commands are in µm except for
map averaging widths in mm. Use exact integers,
decimals or fractions. For very small inputs use an
explicit decimal or fraction. The reader prints
fractions where a short decimal would change the value.

### Start with a named record

Use `--list` for all 267 names and `--help` for the
options. A base name uses ε₀ = 0 unless `--epsilon`
is supplied. An `@` suffix fixes the individual
allowance to the named value. Use the base name to
make a different choice. Omitting `--beta` prints
the full sweep. Supplying it adds actual settings
at one β without changing the sweep. The two blocks,
**One common correction u** and **Separate corrections
at measured checks**, always appear together.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --measurement combined --counts lower
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle@1/100 --measurement combined --counts lower --beta 3/200 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --measurement combined --counts lower --beta .015 --support --ids --limit 3
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --calibration
    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --calibration --beta .015 --edges .2 .1 --support

1. Read the echoed inputs first. Check κ, ρ, ε₀ and
   each reading, including question marks. In a target
   calculation check the map, order selection and
   saved counts.
2. The first table in each block gives the sharp upper
   end for D over every fit before the target. A row
   headed by a singleton applies only at that point.
   `<` excludes the limit. A named transition is one
   way to reach or approach it.
3. At a specified β inspect the allowed common correction
   or the equivalent separate allowance. The smallest
   feasible change cap and the upper bound on every fit
   answer different questions. The small and large
   examples include all actual readings and corrections.
   A least β printed for a path keeps that path fixed.
   `never` means no common correction can fit those
   positions at the specified ε₀.
4. Read the history and target onsets before the first
   matches. A strict onset excludes contact. The decision
   table uses the order `none lower two all`. Each triple
   gives matching orders, disjoint matches in the union
   and the largest number of disjoint matches at one
   setting. The least choice is robust over all target
   settings at that β. Local costs show what could
   suffice at one setting. `fail` means a four-count
   match is still possible.
5. The saved-column verdict distinguishes matching at
   some settings from matching throughout, and both
   from separation. A missing signed link is separate
   from a feasible, nonempty comparison with no match.
   The four full-list and maximum tile numbers appear
   in count order. A dash means no such tile. The
   two additional joint tile numbers test all four
   columns together.
6. At a specified β inspect every physical tile, including
   those with no target. The full calibration region can
   contain several pieces. The printed examples give
   one feasible band, sequence and correction assignment
   per tile. **Possible u in this tile** allows the band
   to range throughout that tile. It need not be the
   interval at the particular example band.
7. With `--support` the reader also gives the individual
   position ranges. In a target query it conditions them
   on each eligible geometry matching the saved choice.
   In a calibration query they use just the history.
   Never combine independently chosen members of the
   ranges without a joint feasibility test.

### Which saved record?

Default options select pairs, positions alone,
horizontal alignment hidden, all maps, two counts
and up to one matching example per tile. Use
`--measurement combined` for **both** signed changes.
Use `--problem original` for an identified original,
`--horizontal known` for fixed horizontal alignment,
`--map` with its width or `--order` for a restricted
selection. `--ids` lists all matching IDs in the
saved choice. `--limit 0` suppresses the detailed
matching examples. Neither option changes the search.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --measurement combined --map narrow 0 --counts none --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario A-pin --measurement combined --map narrow .5 --order 19375 --counts lower --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --measurement combined --order 13285 --counts none --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --measurement combined --order 16435 --counts none --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --measurement combined --order 22 --beta 0
    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --measurement combined --map upper 0 --beta 0
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared-line --measurement combined --map upper 0 --beta .01
    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --measurement combined --problem original --horizontal known --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario B-pin --problem original --beta 0
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts --problem original --counts all --beta .02 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario fixed-22 --order 22 --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario fixed-1893 --order 1893 --beta 0 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario different-maxima --counts all --beta .4 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario different-lists --counts all --beta .4 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario same-maxima --counts lower --beta .4 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario four-margin --counts all --beta .02 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario four-repeated --counts all --beta .02 --ids
    python -BS -m physics_first.ring_lag_bias_query --scenario four-counts-up@1/100 --counts all --beta .02 --ids

### Supply the observations directly

For a named record replace all indications with
`--zeros` and a quoted sequence matching the check
order. Use `?` for a missing reading. `--unread`
removes every indication. A new `--rho` or `--mismatch`
overrides the named value. These create a new fixed
example, as does fixing m,p with `--edges`. Use
`--calibration` without target or selection options
for a history alone.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --zeros "0 ?" --beta .02 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --unread --beta .02 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-shared --rho .03 --mismatch .025 --epsilon .01 --beta .02 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-relaxed --beta .04 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-repeat --epsilon .01 --beta .01 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-reversed --epsilon .01 --beta .01 --measurement combined --support

For a new record supply `--mismatch` and `--rho`.
Give one quoted `--pair` per occurrence in acquisition
order with these fields.

    l k forward ℓ₊ η₊ backward ℓ₋ η₋ A B C E

Here A,B are the lower and upper r₊ positions, C,E
the corresponding r₋ positions. Omitting the last
four numbers leaves both positions unrestricted
within their physical limits. Step directions may
use P, N and U. Supply `--zeros` where available.
For a target also supply `--a` and `--b` (or
`--exact` for a single s), `--bound` for ν,
`--direction` using `positive`, `negative` or
`unresolved`, `--reading` for ℓ and `--radius` for η.
The last radius concerns the circular target reading.
It is separate from the linear zero radius ρ.

The following examples reproduce the strict corner,
the downward record, an exact shift, the two opposing
endpoints and a check with unrestricted raw positions.

    python -BS -m physics_first.ring_lag_bias_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --zeros "0 0" --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --beta .015 --support
    python -BS -m physics_first.ring_lag_bias_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --zeros ".02 0" --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --epsilon .01 --beta .005 --support --ids --limit 0
    python -BS -m physics_first.ring_lag_bias_query --mismatch 0 --rho 0 --exact .35 --bound .2 --direction unresolved --reading .075 --radius .0755 --beta 0 --counts none
    python -BS -m physics_first.ring_lag_bias_query --pair "0 0 U 0 0 U 0 0 -.4 -.4 -.4 -.4" --pair "0 0 U 0 0 U 0 0 .4 .4 .4 .4" --zeros ".4 -.4" --mismatch .4 --rho .4 --calibration --epsilon .8 --beta 0 --support
    python -BS -m physics_first.ring_lag_bias_query --pair ".15 .25 P .175 .025 N -.2 .05" --mismatch 0 --rho .02 --epsilon 0 --calibration --beta .04 --support

### Controls and boundaries

Check the empty history, a single check, repeated
occurrences and opposing readings. Inspect the split
middle before treating neighboring transitions as
independent. At ε₀ = 0.15 and β = 0 its middle
position ranges over [−0.10,−0.05] ∪ [0.05,0.10].
One position has to work for both neighbors.

    python -BS -m physics_first.ring_lag_bias_query --scenario empty --beta 0 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario empty --beta .8 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario pinned-zero --beta 0 --measurement combined --support
    python -BS -m physics_first.ring_lag_bias_query --scenario A-stages --beta .08 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-once --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario B-twice --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario conflict --beta .04 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario conflict-equal --beta .04 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario wrong-reading --beta .8 --measurement combined
    python -BS -m physics_first.ring_lag_bias_query --scenario common-band --epsilon .005 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario partial-band --beta 0 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario split-middle --epsilon .15 --beta 0 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario split-repeat --epsilon .15 --beta .05 --calibration --support
    python -BS -m physics_first.ring_lag_bias_query --scenario missing-edge --beta 0 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario unrestricted --beta .8 --calibration --support

At the half step check the direction on the wrapped
value. Compare exact contact with a strict entry. In
the last two commands the fixed band is part of the
observation.

    python -BS -m physics_first.ring_lag_bias_query --scenario zero --beta 0 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario near-zero --beta .01 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario zero-resolved --beta 0 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario at-radius-limit --beta .4 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario outside-limit --beta .8 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario forward-half --beta .4 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario backward-half --beta .4 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario half-unresolved --beta .4 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario half-impossible --beta .4 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario half-or-ordinary --beta .4 --support
    python -BS -m physics_first.ring_lag_bias_query --scenario half-open --edges 0 0 --beta 0
    python -BS -m physics_first.ring_lag_bias_query --scenario half-open --edges 0 0 --beta .000000000000000001

## Independent checks

The [independent calculation](../../../tests/ring_lag_bias_oracle.py)
starts with the raw endpoint bounds, steps, directions and
circular windows. It never takes projected position windows
from the production calculation. It tests the common
correction in two different ways. For bands, decisions
and signed changes it eliminates the correction **before**
the calibration calculation using the spread test. To
check which corrections work together with the bands,
it keeps a free parameter and uses the original graph
without the spread arcs.

### Raw observations as signed paths

For each combination of circular components build the
[R434 graph](../../../tests/ring_lag_zero_oracle.py).
For a coordinate introduce vertices i and −i representing
vᵢ and v₋ᵢ = −vᵢ. Use v₀ = 0. Express vⱼ−vᵢ ≤ a by
arcs i → j and −j → −i of length a. Mark both arcs if
equality is excluded. This represents a sum such as x+z
as the difference of x and −z. Use both raw intervals,
brackets, mismatch, directions, circular components,
edge restrictions and the initial bound |z| ≤ h.
Every occurrence has its own position vertices. A
harmless extra coordinate handles an empty history.

A path bounds the difference of its last and first
values. Add lengths. A path is strict if any arc is
strict. At equal length retain strictness. A negative
cycle or a strict zero cycle precludes a solution.
Conversely, in the absence of either, shorten all
strict arcs by a sufficiently small positive number.
There are finitely many simple cycles. Every one that
uses a strict arc has positive slack. Distances from
a fresh source with zero arcs to all vertices are
feasible potentials f. Reflection gives another
solution −f(−i). Their average supplies opposite values
on opposite vertices and zero at vertex 0. This proves
sufficiency over the reals including strict contacts.

In the common model insert the constant arcs

    zⱼ−zᵢ ≤ cⱼ−cᵢ+2ε₀

for **all ordered pairs** of measured occurrences,
including nonadjacent ones. Also insert the reflected
arcs. These are precisely the spread condition. In the
separate calculation insert none. Unmeasured occurrences
still enter the raw graph. Retain the signed vertices
for m,p,z₁,…,zₙ and vertex 0 after closing the raw
graph under shortest paths.

The implementation uses exact integer distances on
a common denominator. Twice the scaled length minus
one for strictness sorts the two possible flags in
the right order. When adding two encoded lengths add
one back if both were strict. Earlier paths are
already closed, so a new shortest path can be split
into earlier paths and inserted arcs. Only endpoints
of inserted arcs need serve as new intermediate
vertices. Reject a forbidden diagonal after closure.

### Radius, magnitude and band

Write L(i,j) for a shortest path length and
N(i,j) = −L(i,−j). A path from i to −j requires

    vᵢ + vⱼ ≥ N(i,j).

Reflection makes N symmetric. A marked path makes
the bound strict. For lower bounds a larger value
is stronger, with strictness stronger at a tie.

Now insert external upper bounds of the form

    vᵢ ≤ aᵢ + bᵢ β.

Use a separate entry for every bound, even at the
same vertex. Include both signs of each radius constraint
with a = ρ and b = 0. For each measured occurrence
include both signs with a = ±c+ε₀ and b = 1. The
latter are exactly the magnitude condition after
eliminating u or the individual corrections. Include
the dummy v₀ ≤ 0. Each new entry adds 0 → i and
−i → 0. For every pair, including a repeated entry,
require

    N(i,j) ≤ aᵢ + aⱼ + (bᵢ+bⱼ) β.

Use strict inequality if any contributing bound or
path is strict. Every new simple cycle must go through
0, hence uses at most one new arc on each side.
The dummy covers either missing arc. Each failed
test is a forbidden closed walk, which contains a
forbidden simple cycle. These inequalities therefore
suffice as well. Together with [0,2ρ] they give the
branch's first β and its inclusion.

At such a β put

    V(i) = maxₖ (N(i,k)−aₖ−bₖ β)
    N′(i,j) = max(N(i,j), V(i)+V(j)).

V(i) negates the shortest length from i to 0, with
a possible new final arc. A shortest path can either
avoid all new arcs or split at 0. Reflection gives
the other half of the second expression. A repeated
vertex in a concatenation cannot improve a shortest
path in a feasible graph.

For a rectangle in m,p insert its signed upper sides
vᵢ ≤ yᵢ into the same pair tests. Require
V(i) ≤ yᵢ and N(i,j) ≤ yᵢ+yⱼ for all sides and
pairs of sides. Keep the strict flags. Pin both
edge coordinates by inserting bounds of both signs.
Their possible values satisfy

    vᵢ ≥ V(i)                vᵢ+vⱼ ≥ N(i,j)

together with branch feasibility. Expand the maximum
in V into separate inequalities. This gives the
entire set of m,p,β. For a feasible β and rectangle,
test one further signed position against itself
and all earlier entries to get its lower limit

    max(N(i,i)/2, V(i), maxⱼ (N(i,j)−yⱼ)),

with j running over the rectangle sides. Negate the
other signed limit to obtain its upper end. Merge
over branches while preserving gaps and isolated
points.

### A second test keeping u

Return to the raw graph **without** the spread arcs.
For each measured reading use the two bounds

    +zᵢ ≤ +cᵢ+ε₀+u          −zᵢ ≤ −cᵢ+ε₀−u.

Include the radius rows and dummy as before. With
m,p pinned, the pair tests now describe the entire
region in m,p,u with |u| ≤ 2ρ. If the edges instead
range over a rectangle and β is specified, intersect
the pair tests with −β ≤ u ≤ β to obtain an interval
per branch. Coefficients +2 and −2 divide the bound
by two. Opposite coefficients give a test independent
of u. This recovers the possible corrections before
the target and in each tile.

The [archive tests](../../../tests/test_ring_lag_bias_archive.py)
check the two projections against [constraints.csv](constraints.csv)
and [joint.csv](joint.csv) in both directions. To look
for a point in a component outside a whole union, take
each alternative in turn. Branch on its first failed
row, retaining previous rows and negating that row,
including reversing its contact. Test the resulting
intersections by signed paths. This comparison can
detect a missing point even where all interiors agree.
At fixed edges also use the direct intersection of
position intervals at all saved tile examples and at
the nine points of {0,h/2,h}² in each comparison.

### A signed change and its contact

In the first calculation, with u eliminated, ask
whether vⱼ−vᵢ ≥ q for adjacent positions. Insert
arcs j → i and −i → −j with length −q. A simple
cycle using just one returns by an earlier path.
A cycle using both has return paths i → −i and
−j → j. This gives exactly

    q  ≤ −N′(i,−j)
    2q ≤ −N′(i,i) − N′(−j,−j).

A strict return path makes its test strict. Apply the
same calculation in the opposite orientation. Each
component is convex, giving the entire signed range
from these two ends. With fewer than two checks the
bound for every feasible branch is 0.

The right sides expand into finite lists of affine
upper bounds. To test a proposed line on one full
[profile interval](profiles.csv), intersect that
interval with each branch domain and the inequalities
allowing a signed change **above** the proposed
line. Every such set must be empty. For an excluded
upper end also rule out equality on every branch and
orientation. Conversely, the named transition and
sign must supply the full interval, possibly using
different branches. For an excluded end close only
the final change inequalities in this last test.
Keep all branch entry conditions. The supremum is
approachable inside a nonempty feasible branch.
Check the full domain, joins and ownership of each
endpoint. This verification has no need to find the
intersections used in producing the profile.

At a specified β independently compute the least
feasible change cap by [counting transition arcs in
walks](../r435/REPLAY.md#paths-with-a-known-number-of-transitions).
Start with the graph including the readings and
radius. A simple cycle has at most 2n transition
arcs for n checks. Minimize the first possible cap
across the branches with its contact flag. Read
both actual paths, recompute every signed change
and require the named transition in the large example
to attain or approach the claimed limit in the
specified direction.

### Check the complete saved answers

Use [absolute marks](../../../tests/ring_lag_mismatch_oracle.py)
for both explanations. Split m,p at all relevant
changes to the mark possibilities and the production
tiles. Retain the exact contacts and the intervening
open intervals. Each tile must have the same target
feasibility and all four match lists everywhere in
this refinement. Intersect each absolute answer with
the raw graph to obtain the earliest β for it.
Check every entry, boundary and intervening interval
against the production lists and the local settings.
Recover the previous answers at β = 0 and the
separate model over its entire translated domain.

Check the 31,230 order identities, same-map exclusions,
reversals, signed links and joint products and all
references to the underlying numerical comparisons.
Recompute the absolute starting marks, four signed
movements and the saved counts. Test the true offsets
against the target and the same band, and the
horizontal relation for the selected column. Read
back the original residuals and assignments.

Use the [matching and cover tests](../r435/REPLAY.md#absolute-marks-and-disjoint-comparisons)
for the 3,344 certificates covering 38 groups in
88 selections and the earlier 8,976 minima. Verify
eligible lists at the union and each local tile,
then check each matching for distinct vertices
including map identity and its equal-size cover
against every edge. For every feasible-target
interval and selection test all four disjoint sizes,
all extrema over whole tiles, the reported attaining
tiles and the least choice. Keep one tile across
maps for every simultaneous claim.

### Extended checks

The [extended program](../../../tests/check_ring_lag_bias.py)
runs in 111 separate parts. It does not add any of
these probes to the 267 fixed comparisons.
[Verification](resources.txt) records separate
counts for each family. A count of paths, tile
settings or probes may include repeats.

* **Ordered triples.** For each of nine fixed bands
  and three mismatch caps, take all ordered triples
  from twelve raw checks, with repetition. This gives
  46,656 histories and 793,152 probes at 17 bounds.
  Enumerate raw positions directly and, at each common
  correction, intersect the individual allowed positions
  with their reading intervals where measured. Take
  the largest adjacent difference using opposite
  extremes at that same correction. Accumulate over
  correction magnitudes to test every specified bound.
  The first possible β is strict in 916 histories.
  Of 279,183 feasible probes, 35,512 have an excluded
  upper end. Reversal preserves all answers. Swapping
  the last two observations with their readings preserves
  feasibility, but changes at least one upper answer
  in 5,898 triples.
* **Ranked contacts.** Test 10,804 weak orders of
  bracket and reading contacts with all nine direction
  pairs and three mismatch caps. In each history one
  raw check pins its zero to 0. Project the other
  independently with the R434 graph. If both readings
  exist, intersect that projection with the spread
  interval centered at their indicated difference.
  The remaining magnitude test is a distance to that
  set with the fixed allowance removed, also checking
  the pin. Test 291,708 histories, including 55,005
  feasible ones, 1,984 with disconnected projection.
  Check 110,010 motion limits and an actual extreme
  in each feasible history.
* **Two checks.** Pair 72 raw observations in every
  unordered way with repetition and use three mismatch
  caps, giving 7,884 histories including 216 repeats.
  Test the two continuum projections onto m,p,β and
  every upper formula. Check position and signed
  change sets, reachable corrections, lower limits,
  actual extreme fits and reversal. The separate
  model at 2ρ must recover the unrestricted bands.
* **Target combinations.** Cross all 267 histories
  including their specified allowances with the 231
  [earlier targets](../r431/minimum.csv). For 61,677
  combinations check entries from the absolute marks
  against 326,808 tile tests. Check all 151,217
  decision intervals at contacts and between, using
  416,278 probes and 519,704 actual assignments. At
  272 of the 258,647 feasible-target probes no one
  tile attains the whole unfiltered union.
* **Varied histories.** The 4,096 histories contain
  12,946 ordered observations with 1,852 readings
  omitted. Include both cap extremes, repeats,
  displaced endpoints and known bands. Verify all
  8,192 projections onto m,p,β and 10,156 upper
  formulas, 41,960 band probes, signed changes and
  possible corrections. Check 6,458 given paths and
  988 rejections of a proposed path with incompatible
  spread. Reverse the records with their indications.
  Also exchange checks 2 and 3, **with** their
  indications, in 1,771 eligible histories. Every
  decision interval stays the same. At the chosen β
  the upper limit or its inclusion changes 932 times
  in the shared calculation and 952 in the separate
  one. Order matters for motion even when all the
  direct calibration tests can be intersected in any
  order.
* **Absolute marks.** At 106,025 settings test both
  correction rules, seven geometries and four saved
  choices, for 5,937,400 decisions. Use observations
  of a known raw path, including omissions, with
  specified corrections and residuals. Validate that
  path first. Check the answers at its actual band
  and at every reachable tile, then the whole union.
  Reconstruct each possible match at a band attaining
  it. Re-read absolute marks, starts, movements,
  counts, directions and circular errors there. Include
  opposite signs and the wrap. Reconstructed 3,132,379
  matches, including 16,665 across the wrap, and
  verified 2,805,021 exclusions. The separate
  calculation retained every match of the shared
  calculation and changed the union of possible
  matches in 16 of the 106,025 settings.
* **Printed answers.** The [reader checks](../../../tests/ring_lag_bias_reader.py)
  cover both correction rules, all 88 selections and
  all four saved columns. Parse 2,176 calibration
  reports and 155,072 target queries. Read every
  sweep. Use every saved β in overall selections and
  cycle through the saved bounds in map selections.
  Check the individual ranges, actual corrections,
  endpoints, residuals, motion, union orders, local
  and simultaneous maxima, joint tiles and minima.
  For overall pair selections read back all matching
  examples and signed products. This covers 3,004,998
  calibration step pairs, 1,328,026 examples of matches
  and 181,164 printed products, counting repeats.
  A [separate checker](../../../tests/check_ring_lag_bias_examples.py)
  reads the outputs of the documented commands from
  their literal arguments, including changed inputs,
  known edges, individual order IDs and custom pairs.

### Why the triple enumeration is exact

One coarse tick is 1/160 µm. In this test both raw
positions are fixed and step directions use fixed
edges. All candidate z intervals have ends at integral
ticks. Even the mismatch bound divides evenly, since
the raw ticks and caps used are even. Reading centers,
allowances, radius and the 17 specified β values
also have integral tick values.

For one interval per observation, the remaining
constraints are differences between five vertices
0,u,z₁,z₂,z₃. Every simple cycle has at most five
arcs. A feasible cycle with a strict arc has at least
one tick of slack. Reducing every strict length by
one sixth of a tick therefore preserves feasibility.
The tightened system has a solution on the sixth-tick
lattice by shortest paths. The same argument works
after imposing a closed integral limit on any one
difference.

Before tightening, sharp difference bounds are integer
ticks by the shortest path test. An included extremum
can be imposed with a closed integral row, so it
survives tightening at the exact value. For an
excluded extremum a shortest simple path has at most
four arcs and loses less than one tick. Every longer
simple path that mattered after tightening also loses
less than a tick. Thus an open upper end is the next
integer above the enumerated maximum and an open lower
end is the preceding integer below the enumerated
minimum. Apply this to signed adjacent differences and
to the closest feasible u to zero, taking both signs
and all interval combinations. This proves the
fine enumeration for this particular test. The full
calculation has no lattice restriction.

## Reading the tables

The 26 CSV files contain **284,273 data rows**.
All distances in the target and calibration use exact
fractions of a µm. `left` and `right` equal to 1 include
the corresponding endpoints. For a first possible
bound `>=` includes the entry and `>` excludes it.
`never` means no entry in the domain. `no link` is
reserved for a signed selection without an eligible
comparison. A blank numeric field never implies 0.

| Starting point | Rows | What to read |
|---|---:|---|
| [cases](cases.csv) | 267 | Scenario, number of checks, target fields, κ, ρ, R436 source and fixed ε₀ |
| [steps](steps.csv) | 646 | Ordered occurrences with bracket, directions and circular fields, both raw intervals and the indication c if present |
| [windows](windows.csv) | 1,978 | Bracket and circular components before raw positions and directions. `common` records the overlap in magnitude. |
| [scopes](scopes.csv) | 88 | Two problems, ten maps plus overall, two measurements and two horizontal rules. Eligibility precedes the position tests. |

Use `scenario` and `mode` to distinguish a comparison
and the two calculations, `shared` and `separate`.
A `pair` here is a calibration occurrence. It is
different from a pair of tracings in the order lists.

| Throughout the β domain | Rows | What to read |
|---|---:|---|
| [constraints](constraints.csv) | 6,253 | Coefficients of m,p,β. Require their sum of products ≤ `bound`, strictly < if `strict` = 1. Intersect rows within each component and take the union over components. |
| [joint](joint.csv) | 3,467 | Coefficients of m,p,u for the shared calculation at β = 2ρ. Use the same row convention. Intersect with −β ≤ u ≤ β for a specified bound. |
| [profiles](profiles.csv) | 850 | Sharp upper end of D as `base` + `rate` × β. `attained` refers to the motion limit, independently of endpoint inclusion in β. |
| [tiles](tiles.csv) | 1,088 | Band rectangles, first β for each model, first R436 error, target feasibility, four geometry lists and costs |
| [orders](orders.csv) | 3,738 | First matches for each geometry. Filter IDs by scope. Signed IDs and links correspond in order. |
| [onsets](onsets.csv) | 46,992 | First history, target and match in each of four columns by scenario, mode and scope |
| [ranges](ranges.csv) | 861 | β intervals with unchanged reachable tiles, state, union lists and costs. `joint` is a tile attaining the unfiltered union. |
| [by_map](by_map.csv) | 63,008 | All 716 possible-target intervals in each of 88 selections |
| [comparison](comparison.csv) | 1,873 | Common subdivision of both sweeps and profiles, including contacts, additional tiles, comparison of motion and changes of cost |

For `comparison`, `neither` and `only separate`
refer to history feasibility. `same` means equal
sharp upper end and inclusion. `larger` means a
strictly higher number under separate corrections and
`contact` means equality becomes possible at the same
number. `same_union` refers to the complete sets of
matching geometries, including whether a target exists.
The `hidden` and `known` columns use positions alone,
`signed` uses both circulation changes with the
positions. Follow the interval and profile references
within each mode. The overlay also splits at 2ρ−ε₀.

Join `by_map` by scenario, mode, interval and scope.
Read its four-element lists in order 0,1,2,4.
`groups` identifies [R432 certificates](../r432/groups.csv)
for the union lists. `orders` and `disjoint` count
orders and disjoint matches in those unions.
`attainable` gives the largest number of disjoint
matches at one setting in each column. `full_tiles`
gives a tile realizing the whole list or 0 if none.
`best_tiles` gives a tile attaining each local maximum.
For an eligible row, blank `joint_lists` or
`joint_maxima` means no tile supplies all four
corresponding results together. Use the tile's
geometry lists and the same scope for the local
certificates. Compare `least` over all possibilities
with `local_costs` for the individual tiles.

| Motion before the target | Rows | What to read |
|---|---:|---|
| [motion](motion.csv) | 4,352 | β, first possible change cap, sharp upper end with inclusion and the limiting transition with direction |
| [fits](fits.csv) | 7,836 | Two examples at each of 3,918 feasible probes, including band, common correction where applicable and the reading test for each path |
| [extremes](extremes.csv) | 20,962 | Actual zeros, magnitudes, raw endpoints, signed changes, corrections and residuals for those examples |
| [changes](changes.csv) | 6,853 | Every connected part of the range of the signed change zᵢ₊₁−zᵢ for each transition i |

Join by scenario, sample and mode, adding `end`
for the two examples. In `profiles` and `motion`,
transition i with sign +1 indicates zᵢ₊₁−zᵢ and
−1 the reverse. Both 0 mean no transition. An
impossible history has no upper answer. In `fits`
and `pieces` the `largest` column gives D for the
actual example, including when the limit is open.
`spread` uses only observed discrepancies and
`need_separate` and `need_shared` give the least
β on the reading test for that path. An empty
`need_shared` means the spread is too large at
every β.

| At specified β | Rows | What to read |
|---|---:|---|
| [summary](summary.csv) | 4,352 | Both modes at 2,176 sample bounds, including every overlay endpoint and every intervening midpoint |
| [bands](bands.csv) | 4,290 | Band regions. Each populated field is an upper bound on the expression named in the heading. |
| [corrections](corrections.csv) | 6,361 | Possible u for the history alone (tile 0), and in each reachable tile before fixing its example band |
| [pieces](pieces.csv) | 9,498 | One setting per reachable tile including m,p, u where applicable, D, reading test and target feasibility |
| [assignments](assignments.csv) | 22,705 | Steps, endpoints, mismatch, wrapped offsets and circular errors, signed change, actual correction and linear residual |
| [positions](positions.csv) | 23,057 | Every connected part of each zero's individual projection over its tile |
| [offsets](offsets.csv) | 10,019 | Possible true offset intervals for the target at the example band |
| [results](results.csv) | 32,108 | Four columns at each feasible-target setting. Geometry and witness IDs correspond in order. |
| [witnesses](witnesses.csv) | 771 | Distinct two-explanation records with phases, shifts, true offsets, absolute marks, starts, movements and counts. `delta` is the 0.8 µm grid pitch. |

Join by scenario, sample, mode and tile where applicable.
Use `pair` within a path and `part` for components of
a projection. The first change is blank. At an unread
occurrence both correction and residual are blank.
A blank geometry list in `results` means the target
can occur but no geometry matches that choice.

For [the figure](lag_bias.png) use `B-middle@1/100`,
sample 4, β = 3/200. Look up `shared` interval 1 and
`separate` interval 2 in scope 43 for both signed
changes with hidden horizontal alignment. The
attainable counts are 3,0,0,0 and 3,3,3,0.
Only the latter admits tile 4. In that tile look at
pair 3 and the `lower` result for geometry 1425.
Witness 52 gives the matching marks. The `two`
result points to witness 56. At `all` that geometry
has disappeared.

## What is hardest to do in water?

**Producing the flow.** Can launches repeat the gap,
tilt, circulation and core profiles together at a
common age? In the [9 mm model](../OVERVIEW.md#how-far-are-we-from-doing-this-in-water)
the partner reduces spreading by about 8.28 mm²/s
while enclosed area still grows by about 0.50 mm²/s.
An argument about interpreting saved calibration
records adds no launch, evolution or reproducibility
evidence.

**Measuring it.** Can an observation through the
filled tank locate the same physical zero independently
of the scale used to read it? In Narrow B the raw
endpoints at check 3 constrain the sum x+y to 0.36 µm.
They do not by themselves locate the zero within
that step pair. An independent end check with a
simultaneous reading can constrain a common correction.
A reading taken at the informative instant can then
keep the split between x and y on the safe side of
the strict boundary.

1. Preserve both raw endpoint positions and intervals,
   each step bracket, directions, circular readings
   and uncertainties. Keep indications of the zero,
   times, order, missing readings, repeats and the
   identity of the references. Distinguish a shared
   scale displacement from uncertainty at an individual
   check. Never infer that all indications have the
   same error because one common correction fits.
2. Retain the sign and order of the observations.
   A quiet fit cannot certify stability. Even the full
   range of absolute changes can conceal an allowed
   crossing. Nothing here bounds motion between
   recorded instants.
3. Check approach, drift, horizontal alignment and
   independent redrawing separately. Keep phase and
   direction references fixed. If the raw positions
   were read on the very scale that supplies c, would
   the same correction move those positions as well?
   The current result assumes they stay fixed.

This comparison ends at a common correction to the
linear zero indications. It supplies no measured
accuracy, drift rate, probability or equipment tolerance.
Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops. See the
[next task](../../../SESSION_HANDOFF.md#next-task).

## Clean replay

Before starting this comparison verify 49,702 earlier
entries plus the 29 R374 interruption hashes. Reproduce
[R436](../r436/REPLAY.md#clean-replay) in a fresh disk
export, including 23 phases, 63 extended parts and 120
reader commands. Bind the [plan](PLAN.md) and [input
list](inputs.sha256) before the new calculation. The
[verification record](resources.txt) distinguishes an
interrupted R436 caller from the complete repeat.

For R437 start at the repository root of a fresh disk
export of the result. Use the environment in the
[record](resources.txt). The [driver](replay.sh) uses
the [common setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON to the indicated
installations or their equivalents. Put the numerical
Python first on PATH and use the same SciPy location
on PYTHONPATH. Plot with the separate plotting Python
with PYTHONPATH unset. Keep the numerical libraries at
one thread. For example, in Bash with TMPDIR set to
a private disk directory and the three locations set,
use the following environment.

    export PATH="${WATER_PYTHON%/*}:$PATH"
    export PYTHONPATH="$WATER_SCIPY_PATH" LC_ALL=C PYTHONDONTWRITEBYTECODE=1
    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
    export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
    export MPLBACKEND=Agg MPLCONFIGDIR="$TMPDIR/mpl"
    ulimit -v 1572864

Run the lines below **separately and in order**.
Apply the 1,536 MiB address-space limit and 420 s
timeout to each command and phase. Record local raw
output, UTC times, elapsed time, peak memory and
exit status. Preserve and check each result before
starting the next caller. Keep raw logs outside Git.
The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional.

    timeout 420 bash docs/physics-first/r437/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r437/replay.sh maps
    timeout 420 bash docs/physics-first/r437/replay.sh traces
    timeout 420 bash docs/physics-first/r437/replay.sh comparisons
    timeout 420 bash docs/physics-first/r437/replay.sh response
    timeout 420 bash docs/physics-first/r437/replay.sh rounding
    timeout 420 bash docs/physics-first/r437/replay.sh recording
    timeout 420 bash docs/physics-first/r437/replay.sh starts
    timeout 420 bash docs/physics-first/r437/replay.sh intervals
    timeout 420 bash docs/physics-first/r437/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r437/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r437/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r437/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r437/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r437/replay.sh lag_band
    timeout 420 bash docs/physics-first/r437/replay.sh lag_report
    timeout 420 bash docs/physics-first/r437/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r437/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r437/replay.sh lag_mismatch
    timeout 420 bash docs/physics-first/r437/replay.sh lag_zero
    timeout 420 bash docs/physics-first/r437/replay.sh lag_sequence
    timeout 420 bash docs/physics-first/r437/replay.sh lag_readings
    timeout 420 bash docs/physics-first/r437/replay.sh lag_bias
    timeout 420 bash docs/physics-first/r437/replay.sh tests
    timeout 420 bash docs/physics-first/r437/replay.sh bias_tests

The first phase runs 2,862 prerequisites. Rebuild
the 632 previous products and 27 new ones, comparing
every byte. Include the seven R375 and six R376 direct
tables in `maps` and the 18,924 R405 primal and dual
optimum checks in `response`. `tests` repeats the
2,862 prerequisites. `bias_tests` runs 131 new tests
for a total of 2,993 targeted tests. These are separate
phases to retain the original resource limits. The
driver checks 49,702 prior entries, 29 interruption
hashes, 1,575 inputs and 45 results at both ends of
each phase.

Then run all 111 [extended parts](#extended-checks)
under the same limits. Check each output and compare
totals by family with the [record](resources.txt).

    timeout 420 python -BS -m tests.check_ring_lag_bias lattice0
    timeout 420 python -BS -m tests.check_ring_lag_bias lattice1
    timeout 420 python -BS -m tests.check_ring_lag_bias lattice2
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks0
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks1
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks2
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks3
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks4
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks5
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks6
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks7
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks8
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks9
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks10
    timeout 420 python -BS -m tests.check_ring_lag_bias ranks11
    timeout 420 python -BS -m tests.check_ring_lag_bias history0
    timeout 420 python -BS -m tests.check_ring_lag_bias history1
    timeout 420 python -BS -m tests.check_ring_lag_bias history2
    timeout 420 python -BS -m tests.check_ring_lag_bias history3
    timeout 420 python -BS -m tests.check_ring_lag_bias cross0
    timeout 420 python -BS -m tests.check_ring_lag_bias cross1
    timeout 420 python -BS -m tests.check_ring_lag_bias cross2
    timeout 420 python -BS -m tests.check_ring_lag_bias cross3
    timeout 420 python -BS -m tests.check_ring_lag_bias cross4
    timeout 420 python -BS -m tests.check_ring_lag_bias cross5
    timeout 420 python -BS -m tests.check_ring_lag_bias cross6
    timeout 420 python -BS -m tests.check_ring_lag_bias cross7
    timeout 420 python -BS -m tests.check_ring_lag_bias cross8
    timeout 420 python -BS -m tests.check_ring_lag_bias cross9
    timeout 420 python -BS -m tests.check_ring_lag_bias cross10
    timeout 420 python -BS -m tests.check_ring_lag_bias cross11
    timeout 420 python -BS -m tests.check_ring_lag_bias cross12
    timeout 420 python -BS -m tests.check_ring_lag_bias cross13
    timeout 420 python -BS -m tests.check_ring_lag_bias cross14
    timeout 420 python -BS -m tests.check_ring_lag_bias cross15
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings0
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings1
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings2
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings3
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings4
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings5
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings6
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings7
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings8
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings9
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings10
    timeout 420 python -BS -m tests.check_ring_lag_bias spacings11
    timeout 420 python -BS -m tests.check_ring_lag_bias marks0
    timeout 420 python -BS -m tests.check_ring_lag_bias marks1
    timeout 420 python -BS -m tests.check_ring_lag_bias marks2
    timeout 420 python -BS -m tests.check_ring_lag_bias marks3
    timeout 420 python -BS -m tests.check_ring_lag_bias marks4
    timeout 420 python -BS -m tests.check_ring_lag_bias marks5
    timeout 420 python -BS -m tests.check_ring_lag_bias marks6
    timeout 420 python -BS -m tests.check_ring_lag_bias marks7
    timeout 420 python -BS -m tests.check_ring_lag_bias marks8
    timeout 420 python -BS -m tests.check_ring_lag_bias marks9
    timeout 420 python -BS -m tests.check_ring_lag_bias marks10
    timeout 420 python -BS -m tests.check_ring_lag_bias marks11
    timeout 420 python -BS -m tests.check_ring_lag_bias marks12
    timeout 420 python -BS -m tests.check_ring_lag_bias marks13
    timeout 420 python -BS -m tests.check_ring_lag_bias marks14
    timeout 420 python -BS -m tests.check_ring_lag_bias marks15
    timeout 420 python -BS -m tests.check_ring_lag_bias marks16
    timeout 420 python -BS -m tests.check_ring_lag_bias marks17
    timeout 420 python -BS -m tests.check_ring_lag_bias marks18
    timeout 420 python -BS -m tests.check_ring_lag_bias marks19
    timeout 420 python -BS -m tests.check_ring_lag_bias marks20
    timeout 420 python -BS -m tests.check_ring_lag_bias marks21
    timeout 420 python -BS -m tests.check_ring_lag_bias marks22
    timeout 420 python -BS -m tests.check_ring_lag_bias marks23
    timeout 420 python -BS -m tests.check_ring_lag_bias marks24
    timeout 420 python -BS -m tests.check_ring_lag_bias marks25
    timeout 420 python -BS -m tests.check_ring_lag_bias marks26
    timeout 420 python -BS -m tests.check_ring_lag_bias marks27
    timeout 420 python -BS -m tests.check_ring_lag_bias marks28
    timeout 420 python -BS -m tests.check_ring_lag_bias marks29
    timeout 420 python -BS -m tests.check_ring_lag_bias marks30
    timeout 420 python -BS -m tests.check_ring_lag_bias marks31
    timeout 420 python -BS -m tests.check_ring_lag_bias marks32
    timeout 420 python -BS -m tests.check_ring_lag_bias marks33
    timeout 420 python -BS -m tests.check_ring_lag_bias marks34
    timeout 420 python -BS -m tests.check_ring_lag_bias marks35
    timeout 420 python -BS -m tests.check_ring_lag_bias marks36
    timeout 420 python -BS -m tests.check_ring_lag_bias marks37
    timeout 420 python -BS -m tests.check_ring_lag_bias marks38
    timeout 420 python -BS -m tests.check_ring_lag_bias marks39
    timeout 420 python -BS -m tests.check_ring_lag_bias reader0
    timeout 420 python -BS -m tests.check_ring_lag_bias reader1
    timeout 420 python -BS -m tests.check_ring_lag_bias reader2
    timeout 420 python -BS -m tests.check_ring_lag_bias reader3
    timeout 420 python -BS -m tests.check_ring_lag_bias reader4
    timeout 420 python -BS -m tests.check_ring_lag_bias reader5
    timeout 420 python -BS -m tests.check_ring_lag_bias reader6
    timeout 420 python -BS -m tests.check_ring_lag_bias reader7
    timeout 420 python -BS -m tests.check_ring_lag_bias reader8
    timeout 420 python -BS -m tests.check_ring_lag_bias reader9
    timeout 420 python -BS -m tests.check_ring_lag_bias reader10
    timeout 420 python -BS -m tests.check_ring_lag_bias reader11
    timeout 420 python -BS -m tests.check_ring_lag_bias reader12
    timeout 420 python -BS -m tests.check_ring_lag_bias reader13
    timeout 420 python -BS -m tests.check_ring_lag_bias reader14
    timeout 420 python -BS -m tests.check_ring_lag_bias reader15
    timeout 420 python -BS -m tests.check_ring_lag_bias reader16
    timeout 420 python -BS -m tests.check_ring_lag_bias reader17
    timeout 420 python -BS -m tests.check_ring_lag_bias reader18
    timeout 420 python -BS -m tests.check_ring_lag_bias reader19
    timeout 420 python -BS -m tests.check_ring_lag_bias reader20
    timeout 420 python -BS -m tests.check_ring_lag_bias reader21
    timeout 420 python -BS -m tests.check_ring_lag_bias reader22
    timeout 420 python -BS -m tests.check_ring_lag_bias reader23

Finally run the 151 [reader commands](#reader)
**in their order throughout this guide**, beginning
with [the Narrow examples](#which-end-of-the-interval-matters).
For Linux the following command runs them sequentially
and verifies all the answers. Use a new folder on
disk. Keep the outer command under the same limits.

    timeout 420 python -BS -m tests.check_ring_lag_bias_examples --capture "$TMPDIR/reader437"

The [checker](../../../tests/check_ring_lag_bias_examples.py)
records output, standard error, start and end metadata
and a timer for each command. Omit `--capture` to
verify existing outputs `001` through `151` in the
named folder. The checks require assertions enabled.
Compare both SHA-256 values with [resources.txt](resources.txt).
For the first digest concatenate the raw standard
outputs without separators. For the second, prepend to
each output a dollar sign, a single space, the command
exactly as printed without indentation, and LF, in
UTF-8. Include each command once, even if the
[report](../RING_LAG_BIAS.md) also shows it.
