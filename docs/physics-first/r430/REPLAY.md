# Checking one observed direction and reading

[Report](../RING_LAG_REPORT.md) · [Figure](lag_report.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

## Fixed comparison

Scientific R430 fixes one **observed** direction and one reading
from the same calibration. Could two explanations still leave
the same record? The [R429 guarantee](../RING_LAG_BAND.md)
quantifies over every possible report. Its failure can be traced
to a report different from the one observed.

The [input check](../../../physics_first/ring_lag_report_inputs.py)
verifies 1,316 bound files and reconstructs all 13 tables and
24,979 rows of [R429](../r429/REPLAY.md), field by field.
It keeps the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions per
outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. Keep both
[same-map problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate.

* **Pairs.** Compare 146 incompatible drawing pairs with 1,023
  accurate pairs. The two estimates from an accurate pair both
  lie within 1% of the modeled slowing of initial spreading.
  No single slowing fits both estimates from an incompatible
  pair to 1%, allowing for numerical error. Exclude 1,831 other
  pairs. The 14,925 comparisons have two relative orders apiece.
  Reverse both sides together. Exchange starts and ends, negate
  the four movements and both signed changes in circulation,
  and keep the reference counts in place.
* **Identified originals.** Keep drawing 0 first. Compare 100
  misses with 138 moved passes, giving 1,380 comparisons.
  Exclude two open readings and ten unchanged originals.

The 31,230 [orders](../r405/orders.csv) apply to positions alone.
The combined measurement also requires agreement of both signed
changes, with [one common numerical assignment per section](../r397/REPLAY.md).
The [joint products and residuals](../r398/REPLAY.md) are
unchanged. There are 377 signed links for pairs and 49 for
identified originals. A missing link is a separate outcome.

## What the record contains

Use the [R429 record](../r429/REPLAY.md#what-the-record-contains).
Lengths here are in µm. Use g = 0, one stationary grid per
explanation, the same mark every time a point is reused and
ties toward the higher index. Write u for the facing vertical
phase and v for the far vertical phase.

    δ = 0.8,     h = δ/2 = 0.4,     w = 1−δ = 0.2
    m(y,u) = floor((y−u)/δ + ½)
    wrap(x) = ((x+h) modulo δ) − h
    λ = wrap(v−u),     distance(x,y) = |wrap(x−y)|
    −h ≤ a ≤ s ≤ b ≤ h,     0 ≤ ν, τ, η ≤ h,     −h ≤ ℓ < h.

Both reference centers are at −s from their local zeros.
Each explanation chooses its own s from the same closed [a,b].
Fixed s is allowed and the shifts −h and +h stay distinct.
Both raw phase differences ±h yield λ = −h. Each explanation
shares one horizontal phase across its two sides. Known
alignment makes that phase common to both explanations.

Keep the starting height m(y,u)−m(−s,u) on the facing side and
its counterpart using v on the far side. Keep the four signed
movements, horizontal then vertical, facing first. References
at −1−s, −s and 1−s give the two gap counts on each side.

| Choice | Cost | Counts saved |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower and upper facing, then lower and upper far |

We know the direction d and the reading ℓ. Each explanation
must have a true offset λ satisfying **all three** conditions

    |λ| ≤ ν
    λ < −τ for negative,   −τ ≤ λ ≤ τ for unresolved,   λ > τ for positive
    distance(λ,ℓ) ≤ η.

The two true offsets may differ. A reading can have a different
sign from its true offset or exceed ν in magnitude. The category
places a condition on the true offset. Applying it to ℓ instead
can change the answer.

## Reader

From the repository root use the standard library
[reader](../../../physics_first/ring_lag_report_query.py).
Enter exact decimals or fractions. Attach a negative fraction
with an equals sign. Use `--exact` to set a = b. Enter −0.4
for either half step. All lengths are in µm except the averaging
width in `--map`, which is in mm.

* `--ranges` lists all three directions or just the one named.
  For each direction the intervals partition [−0.4,0.4). Two
  pieces with identical totals may have different order IDs.
  Brackets include the endpoint, parentheses exclude it, and
  braces give one point. Use `--ids` to list every surviving
  order for the saved choice.
* A single `--direction` and `--reading` also give all possible
  true offsets. A match includes one record by default. Set
  `--limit` to change how many records to show. The positions,
  shifts and errors are exact. The printed circulation changes
  are rounded for display. Use [circulation.csv](circulation.csv)
  for the exact fractions of both products.
* The defaults are `pairs`, `position`, hidden horizontal
  alignment and `two`. For a possible report with eligible orders
  each cell gives comparisons / largest number using distinct
  drawing pairs. At most one order survives per comparison.
  `least` is the first sufficient choice in the nested list.
  `fail` means that even four counts allow a match. The last
  column tests **only** what was saved. Discarded counts remain
  unavailable.
* **Impossible calibration** comes first. If the calibration
  is possible but the selected order or map has no eligible
  signed comparison, report **no signed circulation link**.
  Otherwise report **separated** or **match** for the saved
  choice. A movement exclusion on an eligible order is separation.
  An order outside the selected map or problem is an input error.

### Compare the two Narrow examples

    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius .025 --measurement combined --ranges
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --ranges --ids
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius .025 --direction unresolved --ranges --counts all
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --direction unresolved --ranges --horizontal known

### Inspect the actual saved fields

    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading .025 --counts lower --ids
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading .026 --counts lower --ids
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading 0 --counts all --limit 3
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --direction unresolved --reading=-.025 --counts all --ids --limit 0
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --direction unresolved --reading=-.025 --horizontal known --counts none
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius .025 --measurement combined --direction negative --reading=-.175 --counts lower
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius .0255 --measurement combined --direction negative --reading=-.175 --counts all
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius .025 --measurement combined --direction unresolved --reading .05 --counts none
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius .025 --measurement combined --direction positive --reading .05 --counts none

### Separate the four outcomes

    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction positive --reading .025
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading .025 --map upper .5
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading .025 --map narrow .1875 --order 16435
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading .025 --map narrow .1875 --order 16435 --counts lower
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius .025 --measurement combined --direction unresolved --reading 0 --problem original --counts none

### Check contacts, fixed shifts and the wrap

    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .0005 --radius .0005 --measurement combined --direction unresolved --reading 0 --counts all
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .05 --radius 0 --measurement combined --direction unresolved --reading=-.05
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .05 --radius 0 --measurement combined --direction positive --reading .05
    python -BS -m physics_first.ring_lag_report_query --exact .35 --bound .2 --band .1505 --radius .075 --direction unresolved --reading .075 --order 22 --counts none
    python -BS -m physics_first.ring_lag_report_query --exact .35 --bound .2 --band .1505 --radius .0755 --direction unresolved --reading .075 --order 22 --counts none
    python -BS -m physics_first.ring_lag_report_query --exact=-.35 --bound .2 --band .1505 --radius .0755 --direction unresolved --reading .075 --order 1893 --counts none
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .25 --radius .15 --direction unresolved --ranges --measurement combined --counts all
    python -BS -m physics_first.ring_lag_report_query --a=-.35 --b=-.25 --bound .25 --band .25 --radius .15 --direction unresolved --reading=-.4 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .2 --band .2 --radius .25 --direction unresolved --reading .35 --measurement combined --counts two
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .4 --band .4 --radius 0 --direction unresolved --reading=-.4 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_report_query --a=-.001 --b .001 --bound .4 --band .399 --radius 0 --direction negative --reading=-.4 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_report_query --exact=-.4 --bound .3 --band .3 --radius 0 --direction unresolved --ranges --counts none --ids
    python -BS -m physics_first.ring_lag_report_query --exact 0 --bound 0 --band 0 --radius 0 --ranges --counts none

## Exact conditions

The movements leave 66 pair orders in seven
[geometries](geometry.csv) and no identified original. Each
geometry specifies four drawing IDs. Restrict by map, problem,
measurement, alignment and any requested order before counting.

| Selection | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, hidden horizontal | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, known horizontal | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either alignment | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

### First test the calibration

Let I = [−h,h). Intersect I and [−ν,ν] with the category to get C.

    negative       [−ν,−τ) ∩ I    if τ < ν, otherwise empty
    unresolved     [−m,m] ∩ I    where m = min(ν,τ)
    positive       (τ,ν] ∩ I      if τ < ν, otherwise empty.

Use Eη(X) for all wrapped points within closed error η of
**some actual point** of X. For an interval X widen each end
outwards by η, inheriting its inclusion flag. Then intersect
each of the copies shifted by −δ, 0 and δ with I and take
their union. More distant copies miss I. If η = h, Eη(X) is
all of I for any nonempty X. The empty set stays empty.
Apply this rule separately to every component.

The reason for inheriting flags is attainment. At an open
end the limiting distance can equal η without any point
delivering that distance. When two components meet, join them
if at least one includes the contact. Two open ends leave
a hole. Keep a zero-width interval only if both ends are
included. A strip of total width δ with two open ends can
still miss one point.

The possible readings are Eη(C). For a given reading use

    T = C ∩ Eη({ℓ}).

Either test decides feasibility. T can consist of two pieces,
including a singleton at a boundary. When T is empty the report
itself contradicts the calibration and no count minimum applies.

### Join the records before projecting onto readings

The [direct method](../../../physics_first/ring_lag_report.py)
uses the [R427 joined rectangles](../r427/REPLAY.md#from-grid-marks-to-two-intervals)
before clipping. On (−h,h] the mark cells (−w,w], (−h,−w]
and (w,h] give the respective gap pairs (1,1), (1,2) and
(2,1). Adding s to each phase locates its reference cell.
Keep its translated copy and index change. Join on the four
movements, both start heights after the changes and the
chosen counts. Check horizontal alignment separately.

For one explanation let the facing and far source cells be
(i,j] and (k,l], and the lifted reference cells (u,v] and
(g,t]. These letters denote endpoints locally. For the
difference q−p of lifted phases the [elimination](../../../physics_first/ring_exact_lag_regions.py)
uses the following strict conditions.

    max(u−j, g−l) < b       min(v−i, t−k) > a
    L = max(k−j, g−v, g−j−b, k−v+a)
    U = min(l−i, t−u, l+b−u, t−a−i)
    L < q−p < U.

At fixed q−p, intersect the facing source cell with the far
source cell translated back by q−p. Repeat for the lifted
reference cells. Both intervals must have positive width
and their open difference must meet [a,b]. Expanding those
tests gives exactly the displayed inequalities, also when
a = b. Subtract one of −δ, 0, δ to express the difference
as a wrapped offset. These are the only possible wraps for
two phases in the chosen period.

For a joined assignment the two explanations have independent
shifts in [a,b]. Hence the feasible offsets fill a rectangle
X × Y, with X and Y open before clipping. For **each** such
rectangle the exact reading set is

    Eη(X ∩ C) ∩ Eη(Y ∩ C).

Equivalently, X and Y must each meet T. Necessity follows
from the two actual offsets. For sufficiency choose one
permitted offset from each side of this very rectangle,
recover the phases and shifts, then read the marks. Taking
unions on the two axes before joining them can wrongly pair
unrelated assignments. Intersecting the two true intervals
with each other would require the offsets to be identical.

Take the union of the reading sets over joined assignments
for the same geometry and saved choice. The [partition](../../../physics_first/ring_lag_report_regions.py)
sorts all their endpoints and the calibration endpoints,
including −h and h. Test each point except +h and the
interior of every gap. Membership is constant on that gap.
Keep an impossible report distinct from four empty lists.
Merge adjacent pieces exactly when **all four selected order
sets** agree, retaining endpoint flags. The first empty
selected set gives the minimum, provided there is at least
one eligible order. Otherwise record the missing link. A
match with four counts implies a match with every smaller
choice. Different choices need not use the same construction.

The witness search starts again in true-offset space. It
prefers ℓ itself when possible, then a common true offset,
then two separate offsets. Intersections retain isolated
contacts. For each selected pair the [phase construction](../../../physics_first/ring_lag_arc.py)
recovers a permitted grid and shift for each explanation.
The [table builder](../../../physics_first/ring_lag_report_check.py)
reads starts, movements and counts in both orientations.

## Worked Narrow records

For positions with both signed changes the surviving orders are
13285, 16435 and 19375, at widths 0, 0.1875 and 0.5 mm. All three
use geometry 1425, comparing incompatible drawings **15 → 23**
with accurate drawings **0 → 23**. Links 76, 76 and 69 retain both
numerical products apiece. The records below work with either
[common signed assignment](circulation.csv) at each width.
Horizontal phase zero works in both explanations. The orders
are disjoint, so either all three match or all three separate.

| Example | Shift interval [a,b] | ν |
|---|---|---:|
| A | [−0.35,−0.25] | 0.25 |
| B | [−0.001,0.001] | 0.20 |

### Short tests for the two Narrow examples

Use the actual set T of allowed true offsets. Stop on an empty T.
A letter below means **T intersects the indicated interval**.
Each conjunction may use two different offsets, even offsets in
different pieces of T. The tests give a **match** for each saved
choice. Use the first false row as the least sufficient choice.
The [short rules](../../../physics_first/ring_lag_report_regions.py)
are independent of how T was obtained.

For A use these intervals and tests.

    N = [−0.25,0)      P = (0,0.25]      Z = (−0.15,0.15)
    L = [−0.25,−0.2)   R = (0.2,0.25]    J = (−0.2,0)    K = (0.05,0.25]

    none     L or R or (N and (P or Z)) or J or K
    lower    L or R or (N and (P or Z))
    two      R or (N and (P or Z))
    all      (N and P) or (Z and (L or R))

For B use these intervals and tests.

    N = [−0.2,0)     P = (0,0.2]     Z = (−0.001,0.001)
    L = [−0.2,−0.199)    J = (−0.2,0)    K = (0,0.2)

    none     P or (Z and L)
    lower    P and (N or Z)
    two      N and K
    all      J and K

For instance, the B four-count rectangle is (0,0.2) × (−0.2,0).
With two counts the second interval can also be [−0.2,−0.199).
That adds precisely the possibility of using −0.2. With only
the lower facing count, a small offset strictly between −0.001
and +0.001 can take the place of the negative offset, and a
positive offset of +0.2 becomes possible.

One way to obtain each short test is to remove contained
rectangles and combine adjacent intervals when their union
includes the contact. For A with four counts the rectangle
(0,0.25] × [−0.25,0) gives P and N. Every other rectangle either
requires both signs or requires a point in Z together with a
point in L or R. Both of the latter combinations are present.
For two counts, R alone suffices since (0.2,0.25] lies inside
(0.05,0.25]. With one count, L alone also suffices since L
lies in N. With no counts, hitting J or K supplies a common
true offset. The point −0.2 is in neither L nor J.

For a direct check of **all** rows, insert all the interval
ends above among the absolute mark cuts. Each already occurs.
Keep the points and open cells separately. Test the formulas
on each unordered pair of cells, including repeats. On the
other side of the check join the absolute assignments in
both orders, allowing both explanations to use one cell.
Each short test is a union of terms involving at most two hits.
Every actual match also uses at most two cells. Both conditions
persist on enlarging T. Thus agreement on these one- and
two-cell tests proves agreement for every T. This includes
nonrepresentative lengths, tight contacts and split arcs.

### Why a central open interval is enough for small errors

For unresolved, suppose 0 < m ≤ 0.20 and m + η < h. A possible
reading has |ℓ| ≤ m + η and T is the ordinary intersection of
[−m,m] and [ℓ−η,ℓ+η]. In A the sets L and R are unavailable.
In B neither endpoint ±0.2 alone can supply the corresponding
strict hit. In both cases four counts match precisely if T
contains a strictly negative and a strictly positive interior
offset. That requires and suffices for

    −η < ℓ < η.

When η = 0 this set is empty. At m = 0 only the offset zero is
available and there is no match in either example even with no
counts. At m + η = h check the wrap separately. For example,
at m = η = 0.2 and ℓ = −h, T consists of the two points ±0.2.
These points give a four-count match in A. Both are excluded
by the strict four-count test in B.

At ℓ = 0 the [earlier construction](../r429/REPLAY.md#both-edges-at-once)
works for every positive τ and η. Choose 0 < ε ≤ min(τ,η,0.0005).
The two true offsets +ε and −ε give unresolved. Both records
start at (−1,0) and move (0,2,0,−2). All four counts agree,
(1,1,1,1) in A and (2,1,2,1) in B. At τ = η = ε the witnesses
use both closed band edges and both error limits. At ℓ = +ε
with the same τ and η the remaining T is [0,ε]. The negative
offset is no longer available.

### A lower facing count can be enough

For the [figure](lag_report.png) fix τ = 0.05 and η = 0.025.
The [report table](../RING_LAG_REPORT.md#how-to-use-the-reading)
gives the entire signed answer in all three categories. At an
unresolved reading of +0.025 in B, T = [0,0.05]. Here is one
[construction](witnesses.csv) with λ = +0.0005 on each side
of the comparison.

| Drawings | Facing phase | Far phase | s | Start | Movements | Lower facing |
|---|---:|---:|---:|---|---|---:|
| 15 → 23 | 319/1600 | 1599/8000 | 3/4000 | (−1,0) | (0,2,0,−1) | 2 |
| 0 → 23 | 1601/4000 | 1603/4000 | −1/2000 | (−1,0) | (0,2,0,−1) | 2 |

Both errors are 0.0245. At ℓ = +0.025, P and Z hold, N fails.
The lower count alone can match, while two counts separate.
As ℓ increases through +0.026 the bottom of T reaches +0.001,
excluded from Z. The minimum drops to one at equality.
At ℓ = −0.025, T = [−0.05,0] and neither P nor L holds. The
signed comparison separates without counts. Positions alone
with hidden horizontal alignment can still match with all
four counts through geometries 481 and 1577. Known alignment
excludes both.

In A with a negative direction and ℓ = −0.175, T = [−0.20,−0.15].
It hits J and misses L and Z. One count suffices only at that
reading. Just below it L holds and two counts are needed.
Just above it Z holds and four are needed. Widen η to 0.0255
at this same reading. The endpoints −0.2005 and −0.1495 now
give L and Z together. Even four counts can match.

At a fixed s = +0.35 for geometry 22 or −0.35 for geometry
1893, set ν = 0.20, d unresolved and ℓ = 0.075 with no counts.
The needed offsets can be −0.0005 and +0.1505. With τ = 0.1505
and η = 0.0755 the match works. Reducing either allowance to
0.15 or 0.075 respectively loses it. The first separation
of 0.15 between the open offset intervals is unattained.

### Two pieces at the wrap

* In A with τ = ν = 0.25 and η = 0.15, the four-count reading
  set for unresolved is **{−0.4} ∪ (−0.30,0.30)**. At −0.4,
  T = {−0.25,+0.25}. These offsets are 0.50 apart on the line
  and 0.30 apart around the wrap. Both are needed. On either
  side of the isolated point only one outer piece remains.
  Just below +0.4 the minimum is four. Just above −0.4 it is two.
* In B with τ = ν = 0.20, η = 0.25 and unresolved ℓ = 0.35,
  T = {−0.20} ∪ [0.10,0.20]. Two counts can match through the
  isolated negative point. Four separate because J is missed.
* Keep the shift interval of B and raise ν to h. With zero
  error and ℓ = −h, the [raw half steps](../r429/worked.csv)
  +h and −h both give λ = −h. The direction is negative for
  τ < h and unresolved at τ = h. Both can match with four
  counts. A positive report at this exact reading is impossible
  when η = 0. For τ just below h and positive error a positive
  offset just below h can reach the same reading.

## Independent proof over the continuum

The [independent calculation](../../../tests/ring_lag_report_cycles.py)
uses [absolute grid indices and directed cycles](../r426/REPLAY.md#absolute-observations-and-cycles).
It imports no production intervals, constructions or answers.
The [comparison](../../../tests/check_ring_lag_report.py) tests
the two calculations against each other. The [archive tests](../../../tests/test_ring_lag_report_archive.py)
use only the independent side.

### Preserve both assignments on the true axes

The [absolute mark calculation](../r429/REPLAY.md#absolute-assignments-and-contacts)
has 39 vertical patterns and 207 choices with horizontal cells.
Testing starts, ends and index changes leaves 208 sources.
Nine possible reference cell pairs per explanation give 16,848
joint candidates before pruning. Work in units w = 0.2 and
write A = a/w, B = b/w and X = λ/w in this proof. On each
explanation put difference constraints on 0, −s, the facing
phase and the far phase. Include the phase cells, shifted
reference cells, closed bounds on s and the phase difference
X + 4j for j in {−1,0,1}, all in these units.

A feasible system must have nonnegative sums on its twenty
directed simple cycles, positive for a cycle using any strict
edge. Conversely, tighten every strict edge by one sufficiently
small positive amount. All cycle sums stay nonnegative. Shortest
paths from an extra source give potentials obeying the tightened
conditions. Translate the first potential to zero. The closed
tests give identities and A ≤ B. The 766 remaining joint
assignments use 114 local conjunctions of 72 strict tests

    c + i A + j B + k X > 0,      ij = 0,      i,j,k ∈ {−1,0,1}.

Keep each assignment as its own bit. A bit identifies the
same pairing of sources, jumps and reference cells on both
axes. On a true-offset cell compute the bits permitted on
each axis separately. For the set of cells reached by T,
take the union on each axis, intersect the two bit sets,
then project surviving bits onto the 28 geometry and count
choices. An empty collection of reached cells means impossible
calibration. A nonempty collection with zero surviving bits
means that the movements, starts and counts separate every
eligible order.

### All center, bound and category orders

The [R427 partition](../r427/REPLAY.md#why-finitely-many-center-and-bound-reports-suffice)
keeps the 41 affine levels meeting [−2,2], including reflections,
the integer levels, zero and both half steps. Their order and
the tests independent of X change only on 32 lines in A,B.
Projecting vertical lines and intersections gives nine cuts
on A. Keep points and open gaps on A and again on B at each
A. This gives 217 representatives on −2 ≤ A ≤ B ≤ 2.
Place ν/w at each absolute level and inside each gap. This
gives the 3,221 [triples](../r427/bounds.tsv).

The unresolved cell depends on v = min(ν,τ) alone. Take the
3,221 triples with ν = τ = v. The other two categories are
empty unless τ < ν. Insert τ/w at all absolute levels, at ν/w
and in all gaps, retaining just the part below ν/w. A center
order with n positions for ν has (n²−1)/2 such cases for
each resolved direction. This includes the ordering where
ν and τ both lie in the same open strip. Thus there are
26,452 negative and 26,452 positive representatives. Together
these are **56,125 nonempty category cases**. The equality
of that total to the number of R429 quadruples is incidental.
Here the applicable direction is fixed in each case.

Cut C into single points and open cells at every applicable
level. Include the closed endpoints and remove the excluded
ones. Remove +h before classification. There are 418,280 cells
including 209,140 contacts. On each cell the strict tests
on each axis are constant. To check the direct formula, express
the bounds L and U above in w units. Every source and lifted
endpoint is an integer. Each variable candidate in L or U
is an integer plus or minus A or B. After the integer wrap,
the five constant cuts in [−2,2] and the nine possible
integer translations from −4 through 4 of each of ±A and ±B
give the 41 retained levels. Thus every relevant candidate
inside the true range occurs. The static comparisons against a and b
are integer tests, and equal candidates are covered by the
contact orders. Changes outside the true range cannot change
a clipped interval until they pass a wall. The independently
derived cells therefore also suffice for the direct calculation.

For every representative, check that the clipped direct
intervals begin and end at actual cell boundaries with the
correct inclusion flags. Represent the rectangles by a separate
bit inventory. For each ordered pair of cells compare the
projected bits against the absolute assignments, retaining the
order of the explanations. All **4,855,376 ordered pairs** agree.

### Why every reading reduces to a circular run

For fixed C, a closed reading arc selects a consecutive run
of cells in their **circular** order. If it crosses the omitted
part of the circle, it can select a suffix together with a
prefix. It can also select every cell, no cells or two pieces
of the same open cell. Each nonempty part of an open cell
has identical bits. Counting a cell once therefore suffices.
A single included point can contribute a bit on one axis
while the other axis uses an open cell.

Conversely, take any nonempty circular run. Choose the point
of its first cell or its midpoint if open. Do the same in
its last cell. For a run crossing the cut, add δ to that last
value. For a single cell use the same point twice. Take the
closed interval between the values, wrap its midpoint for ℓ
and use half its length for η. The length is less than δ
and exactly the requested cells are met. To cover every cell
use the first through the last in linear order. No particular
distance order between affine cuts is needed for this argument.

For n cells there are n(n−1)+1 distinct nonempty runs, including
the full list once. Both bit calculations agree on **4,493,221
runs**, of which 1,856,393 use both ends of the list without
taking the whole list. The cell argument and the exact
intersection formula hold between numeric representatives
even when the order of distances changes. This is why a finite
enumeration can certify the inventory over continuously varying
a, b, ν, τ, ℓ and η.

### Independent endpoints on the reading axis

As a separate check at every numeric representative, take all
true cell endpoints x. Moving reading boundaries come from
x−η and x+η modulo δ. Oppositely moving ends meet when
2η = (x−y) modulo δ. A boundary crosses the seam at
η = h−|x| when the crossing lies in [0,h]. Include 0 and h,
each contact radius and an interior radius between successive
contacts. At each radius test every reading endpoint and open
gap. Compute distances to point and open cells directly on three
lifts in doubled integer coordinates. A point admits equality.
An open cell requires strict penetration. This reference sweep
compares complete partitions, including calibration failures
and all four sets of surviving orders. It checks actual
magnitudes and endpoint handling in addition to the rank proof.
Across 1,780,281 radius settings the partitions agree on
6,072,390 pieces, including 272,736 singletons and 1,498,252
pieces with impossible calibration. These are counts across
settings, with no probability weighting.

## Controls and certificates

### The two earlier questions

**R426.** For unresolved with τ = ν = h the set C is I.
Only the error arc restricts the true offsets. The two
expanded sets from each joined assignment therefore give
the [R426 arc condition](../r426/REPLAY.md#exact-conditions),
including the seam. Check all 2,236 earlier arc rows, and
also all reading sets for every choice and geometry at
8,369 radius settings over the 217 shift representatives.
All 234,332 sets agree.

**R429.** At fixed a, b, ν, τ, η take the union of order
IDs over all possible directions and readings, separately
for each saved choice. There is some common reading exactly
when two permitted offsets in one category are at circular
distance at most 2η. One implication uses the triangle
inequality. For the other, take the midpoint on a shorter
path. Actual offsets are required, so equality at an
unattained limit never enters the union. This proves the
[R429 comparison](../r429/REPLAY.md#exact-conditions) throughout
the domain. All orders in one geometry share the same
positional test. Expanding their IDs before or after the
union gives the same set for a fixed selection.

Check every archived R429 band row. Independently recover
the order sets at all 173,847 earlier settings, including all
contacts and gaps of the earlier radius comparison. The
4,867,716 geometry decisions agree. The [controls](controls.csv)
give the source table and one-based data row for each archived
comparison. The [groups](groups.csv) for the recovered sets
reproduce the earlier totals, disjoint maxima, matchings and
covers. Equality at all four choices also recovers the minima.

One report has 99 distinct possible vectors of four geometry
sets over the full domain. The unrestricted R426 arc gives
95 of them. The R429 advance union gives 24 distinct vectors,
**two of which cannot occur for any single report**. Different
orders in the union may require different observed answers.
Count order IDs and compute the disjoint maximum and least
sufficient choice only after taking the required union.

### Why the order IDs matter

Set s = −0.4, ν = τ = 0.3 and η = 0. Keep positions alone
with hidden horizontal alignment and no counts. Every possible
direction is unresolved. The [seventh scan](ranges.csv) gives
the following results across the ten maps.

| Exact reading | Surviving geometries | Comparisons | Maximum disjoint |
|---|---|---:|---:|
| [−0.3,−0.2) | 22 1893 2205 | 30 | 10 |
| {−0.2} | 2205 | 10 | 10 |
| (−0.2,0) | 177 481 1425 1577 2205 | 46 | 30 |
| [0,0.2] | None | 0 | 0 |
| (0.2,0.3] | 177 481 1425 1577 | 36 | 30 |
| Union over readings | All seven | 66 | 30 |

The first and third rows share the ten orders of geometry
2205. Adding the counts would repeat them. Taking the largest
single total would miss 20 orders in the union. At an exact
reading of zero the observed comparison is already separated
without counts. For the advance guarantee four are needed.

### Can one report retain a maximum disjoint family?

**Yes, for each saved choice on these ten maps.** In the
example above, the advance maximum of 30 is reached for any
reading strictly between −0.2 and zero. The equality of these
maxima holds throughout the domain even though the comparison
totals can differ. Fix [a,b], ν, τ and η and one choice of
counts. Some *single direction and reading* retains a maximum
disjoint family on each map and overall, for both measurements
and both horizontal cases. The report may depend on the count
choice. The individual comparisons still use their own mark
constructions. The statement does not require an arbitrary
report in hand to achieve a maximum.

To see this, let V(M) list the accurate endpoints touched by
an order set M. Tag each endpoint by problem, map, measurement
and alignment. Within a scope every surviving incompatible
endpoint is distinct, so every distinct accurate endpoint
can be used once, simultaneously. Keeping V preserves all
the disjoint maxima. The tag for a combined measurement
requires the signed link, and the tag for known alignment
requires the common horizontal phase. Missing links stay
missing. No identified original survives the movements.

The [independent vertex checks](../../../tests/test_ring_lag_report_archive.py)
use the 3,221 triples and four choices, or 12,884 cases.
Write E for the union allowing an exact common true offset,
S for the union requiring a common exact sign and H for the
union imposing just the true bound. These are prior order
sets before the current observed report.

1. **Zero error.** In all 12,884 cases some single true
   cell retains V(E). Use any point in that cell for the
   reading and classify that point by the actual τ. This
   also retains those vertices at larger error.
2. **Positive error and positive band.** The advance union
   is contained in H. In 11,382 cases a single true cell
   already retains V(H). In the remaining 1,502, using zero
   and its two adjacent open cells retains V(H). Here ν is
   positive. Choose unresolved with ℓ = 0. The permitted
   T includes zero and a nonempty part of each adjacent
   open cell however small the positive τ and η. Thus one
   report retains all the required vertices. This argument
   does not require an order for every edge of H.
3. **Positive error and zero band.** The advance set lies
   between E and S. In 12,824 cases V(E) = V(S), so step 1
   suffices. In each remaining case exactly one geometry
   supplies every additional vertex. It is 1425 in 30 cases
   and 177 in 30, always with all four counts. If that geometry
   is still absent use step 1. Otherwise some [minimal gap
   for a common sign](../r428/REPLAY.md#why-the-gap-list-suffices-between-representatives)
   has length strictly below 2η. For every one of the 120
   positive gaps and 32 contacts, the cells from the open
   cell just before the gap to the open cell just after it,
   inclusive, retain V(S) together. They all have the same
   sign. Choose points just inside those two outer cells,
   less than 2η apart. Their midpoint is a reading reaching
   both points and all intervening cells. Report their sign.
   This attains all the vertices.

The proof uses only cell membership and inclusion of gaps.
No comparison of lengths at one representative is used to
assume a fixed distance order elsewhere. It applies to the
stated scopes. Selecting an arbitrary subset of edges could
invalidate the vertex argument.

As an additional check, compare the full reading partitions
directly at every triple. Use all earlier critical and
intervening error radii for τ = 0 and τ = ν, and try
τ = η = 10⁻¹⁸. In 22,504 settings the unions agree for
all 90,016 count choices. Each time, a single observed report
retains every tagged accurate vertex. In 740 of those
choice comparisons no single report retains every order ID.
In 1,312 settings no one report gives the four complete
advance lists simultaneously.

For any selection with eligible orders, the advance minimum
also equals the largest single-report minimum, counting
failure as worse than four. This follows just from nesting.
If the first sufficient choice costs more than zero, there
is a possible report defeating the preceding choice. Every
report is separated at the sufficient choice. If the advance
test fails there is a report defeating all four counts. The
zero-cost case already separates every possible report.
This argument does not turn any one given report into the
worst case.

### Reading the tables

There are 12 tables with 27,128 data rows. The [verification
record](resources.txt) includes per-table sizes and exact
digests. The tables use reduced fractions in µm for new lengths.

* [cases.tsv](cases.tsv) supplies only lengths and directions
  for the first representative of each direction and complete
  vector. The independent enumeration reproduces the file
  exactly. There are 99 unresolved, 68 negative and 19 positive
  representatives. [profiles.csv](profiles.csv) gives their
  four geometry sets and whether the same complete vector
  occurs for an unrestricted arc or an advance union. The 186
  entries are coverage cases. Their frequencies have no
  probability interpretation.
* [results.csv](results.csv) and [examples.csv](examples.csv)
  record the decisions and witness IDs in matching geometry
  order. A profile number on an example identifies an equivalent
  vector with that direction. Use the actual example lengths
  for its construction. [minimum.csv](minimum.csv) gives each
  actual report and the minima for hidden and known horizontal
  alignment on positions alone and for the signed measurement
  with either alignment. The advance columns quantify over all
  reports at the given settings. When feasible is zero the
  conditional costs are blank. Among the 105 worked examples
  89 are feasible and 16 fail calibration.
* [offsets.csv](offsets.csv) gives every piece of T, keyed by
  report and profile. [ranges.csv](ranges.csv) gives the
  complete partition for each distinct scan in the minimum
  table. A scan fixes a, b, ν, τ, d and η, leaving ℓ free.
  Across 235 scans the 1,512 pieces include 277 singletons.
  Left and right are inclusion flags, 1 for included. An
  impossible interval has feasible 0. On a possible interval
  an empty geometry field means separation for that choice.
* [witnesses.csv](witnesses.csv) gives the actual shifts,
  phases, offsets, errors, starts, movements, reference cells,
  jumps, gaps and ends. The lag column holds ν. The two lag
  columns with suffixes give the true offsets. One record may
  support several choices or reports. Each use is checked
  against the actual direction, reading and bounds. There are
  1,279 constructions with 2,425 uses in the main results and
  822 uses in the examples. The
  independent check rounds the absolute positions and reference
  marks in both orientations. [geometry.csv](geometry.csv)
  links every surviving geometry to its drawing and order IDs
  and the [signed products](circulation.csv).
* [by_map.csv](by_map.csv) has 16,368 rows, one per profile
  for each of 88 scopes. Each scope chooses one of two problems,
  one map or all ten, a measurement and an alignment. Each
  choice gives comparisons / maximum disjoint. `no link`
  leaves the count fields blank. For any one geometry set and
  scope use [groups.csv](groups.csv). The 38 distinct sets
  require 3,344 matching and cover checks, with 909 matches,
  2,131 separations and 304 groups without links. The selected order
  IDs must belong to the scope and match the saved geometry
  list. A matching uses each alert and accurate vertex at most
  once. The two cover lists together meet every edge and have
  the same size as the matching. This certifies optimality.
  In the reader we can also count distinct accurate vertices
  because every surviving alert vertex is distinct. Vertices
  on different maps stay distinct. The archive verifies that
  shortcut against the certificates.

The [extended checks](../../../tests/check_ring_lag_report.py)
test the reader on every profile, scope and saved choice. They
also parse the interval endpoints and matching IDs from the
range tables. This gives 65,472 single queries and 3,760
tables with 20,668 printed pieces. For mark reconstruction at every nonempty
category representative, test each geometry and count choice.
Prefer a circular run requiring both pieces, then a run with
no common true offset, then any attainable run. If no run
works, test exclusion with the full error radius. Check every
constructed record from absolute marks in both orientations.
The 1,571,500 cases give 819,988 constructions and 751,512
full-radius exclusions. Among those constructions, 32,621
selected runs force distinct offsets and 23,917 force use
of both pieces across the wrap.

## Clean replay

Before new science verify the 39,518 earlier entries and 29
separate R374 interruption hashes. Reproduce [R429](../r429/REPLAY.md#clean-replay)
from a fresh disk export including all six extended checks
and 24 documented commands. For R430 use a new export containing
the archived results. Work from its repository root. Run each
phase in a separate sequential caller. The [driver](replay.sh)
uses the [shared setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON as needed. Use disk
scratch, one numerical thread, 1,536 MiB address space and
420 s per command and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r430/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r430/replay.sh maps
    timeout 420 bash docs/physics-first/r430/replay.sh traces
    timeout 420 bash docs/physics-first/r430/replay.sh comparisons
    timeout 420 bash docs/physics-first/r430/replay.sh response
    timeout 420 bash docs/physics-first/r430/replay.sh rounding
    timeout 420 bash docs/physics-first/r430/replay.sh recording
    timeout 420 bash docs/physics-first/r430/replay.sh starts
    timeout 420 bash docs/physics-first/r430/replay.sh intervals
    timeout 420 bash docs/physics-first/r430/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r430/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r430/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r430/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r430/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r430/replay.sh lag_band
    timeout 420 bash docs/physics-first/r430/replay.sh lag_report
    timeout 420 bash docs/physics-first/r430/replay.sh tests

Require 39,518 earlier entries, 29 interruption hashes, 1,316
inputs and 29 result hashes before and after every phase.
Require all 2,323 prerequisites, 504 earlier products, the
13 direct R375 and R376 tables and the R405 audit. The 12 new
tables and the [figure](lag_report.png) bring the total to
517 products. Repeat the prerequisites and add 64 tests for
2,387 targeted tests. The groups of 2,056, 46, 54, 55, 52, 60
and 64 use separate processes to release caches.

Run all 20 extended checks separately under the same limits
with the numerical Python interpreter and standard library.
The numbered parts split the full representative enumeration
by its zero-based index modulo the number of parts. Repeat
all 31 [reader commands](#reader).

    timeout 420 python -BS -m tests.check_ring_lag_report ranks
    timeout 420 python -BS -m tests.check_ring_lag_report arcs
    timeout 420 python -BS -m tests.check_ring_lag_report unions0
    timeout 420 python -BS -m tests.check_ring_lag_report unions1
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps0
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps1
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps2
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps3
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps4
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps5
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps6
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps7
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps8
    timeout 420 python -BS -m tests.check_ring_lag_report sweeps9
    timeout 420 python -BS -m tests.check_ring_lag_report marks0
    timeout 420 python -BS -m tests.check_ring_lag_report marks1
    timeout 420 python -BS -m tests.check_ring_lag_report marks2
    timeout 420 python -BS -m tests.check_ring_lag_report marks3
    timeout 420 python -BS -m tests.check_ring_lag_report maxima
    timeout 420 python -BS -m tests.check_ring_lag_report reader

Stop at this observed-report comparison. No new sample,
release, design, placement search, retuning, added velocity
error, noise simulation, outline fit, evolution, 3D, pressure
replay, solver change or qualification, hardware, FEM or
historical allocation enters this study.

[Water interpretation](../RING_LAG_REPORT.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
