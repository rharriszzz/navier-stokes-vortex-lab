# Which scale supplies the endpoints?

[Short report](../RING_LAG_REFERENCE.md) · [Figure](lag_reference.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification](resources.txt)

**Scientific R438 · Request R454 · 1 January 2027 UTC**

Two zero readings can share an unknown displacement u. In
[R437](../RING_LAG_BIAS.md) the raw endpoints of the steps
were located independently. What if the **same** displacement
applies to all of those positions too?

The answer has two parts. The correction cancels from step
differences on one scale. It still decides how the whole set
of positions fits in an independently located physical interval.
And even for identical sets of physical paths, the positions
that enter the test against a target can differ.

* [One count or four](#the-strict-corner) gives two examples
  with opposite results. See the [figure](lag_reference.png).
* [Which readings matter?](#two-narrow-records) revisits both
  five-check records, including a missing reading at check 3.
* [Direction](#the-same-absolute-changes), [simultaneous matches](#sixteen-twenty-or-twenty-six)
  and [excluded limits](#an-excluded-motion-limit) show why one
  motion bound cannot replace the observations.
* For a saved record use the [reader](#reader) or [tables](#reading-the-tables).
  The [independent checks](#independent-checks) and [replay](#clean-replay)
  cover both references.

## What the record contains

Before this comparison, reproduce [R437](../r437/REPLAY.md#clean-replay).
The [reconstruction](../../../physics_first/ring_lag_reference_inputs.py)
builds all 26 R437 tables from the earlier chain and checks
every field of 284,273 data rows. It then checks that reloading
the order, geometry and certificate inputs gives the same
information. The new comparison reopens those verified files
in a separate process. This keeps the two calculations within
the same per-phase limits.

Use the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths and point repeats. Preserve five
positions per outline, both origins, the 0.500 mm pitch and
correction, traversals, support, decisions and numerical
allowances. The counts below concern those maps only.

### What must be told apart on a single map?

An accurate pair of tracings gives two estimates within 1%
of the modeled slowing of initial spreading. For an incompatible
pair no single value fits both estimates to that accuracy,
even allowing for numerical uncertainty. Could an accurate
pair and an incompatible pair leave the same saved record?
Also compare a miss and a moved pass when the original is known.

| Same-map test | Classes | Excluded | Orders before positions | Also eligible with both signed changes |
|---|---|---|---:|---:|
| Pairs | 146 incompatible and 1,023 accurate | 1,831 other pairs | 14,925 × 2 | 377 |
| Identified original | 100 misses and 138 moved passes | 2 open readings and 10 unchanged originals | 1,380 | 49 |

For pairs keep both relative orders. On reversal interchange
the start and end on **both** sides, negate the four movements
and both signed changes in circulation, and preserve reference
counts. With an identified original always put drawing 0 first.
Preserve [all 31,230 IDs](../r405/orders.csv), [one numerical
assignment](../r397/REPLAY.md) for each comparison, [joint
products, residuals and exclusions](../r398/REPLAY.md) and
the [R405 audit](../RING_FRONTIER.md).

Starting heights and movements permit 66 candidate pair orders
in [seven geometries](../r432/geometry.csv) and no order with
a known original. Adding both signed changes in circulation
leaves only geometry 1425. Here are its three disjoint Narrow
orders, with the same response to every band under both
horizontal assumptions.

| Width in mm | Order ID | [Signed link](../r432/circulation.csv) | Joint products |
|---:|---:|---:|---|
| 0 | 13285 | 76 | 1/1 and 1/2 |
| 0.1875 | 16435 | 76 | 1/1 and 1/2 |
| 0.5 | 19375 | 69 | 1/1 and 1/2 |

### Phases and saved counts

Use µm unless indicated otherwise. Write f,v for facing and
far vertical phases. Use the same grid, ties up and reuse.

    δ = 0.8                 h = δ/2 = 0.4             g = 0
    mark(y,f) = floor((y−f)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−f)           distance(t,r) = |wrap(t−r)|

Each explanation uses one stationary grid. Its two sides
share a horizontal phase. Known alignment also fixes it
across explanations. Hidden alignment allows a different
horizontal phase in each. Each explanation has its own s
in the same closed [a,b] within [−h,h]. The two extremes
−h and h are distinct shifts. Both centers are at −s.

Keep both starting heights and the horizontal and vertical
movements on each side, facing first. Three reference marks
per side have heights −1−s, −s and 1−s. The differences of
successive grid indices give the two counts on that side.

| Saved column | Extra reference counts kept | Cost |
|---|---|---:|
| `none` | None | 0 |
| `lower` | Lower facing | 1 |
| `two` | Lower facing and upper far | 2 |
| `all` | Lower and upper on both sides | 4 |

Use positions alone or also require both signed changes in
circulation. Only the actual saved column can distinguish
an existing record. The other columns answer what would
happen if those counts were available.

Each explanation requires a **single** true offset λ satisfying
all the target conditions. They need not have the same λ.
Use ν,η in [0,h] and ℓ in [−h,h). The resolved directions
exclude contact with the band.

    |λ| ≤ ν                 distance(λ,ℓ) ≤ η
    N   negative            λ < −m
    U   unresolved          −m ≤ λ ≤ p
    P   positive            p < λ

One closed band [−m,p], with m,p in [0,h], applies to every
calibration check and both target explanations. Enforce any
supplied exact edges. Keep the phase and direction references
fixed when changing the linear reference for positions.

### Raw positions at each check

Check i records closed intervals [A,B] and [C,E] for the
**indicated** endpoints a₊,a₋. It also gives one bracket
for both step magnitudes, two directions, two circular
readings and their errors. Suppressing i, require

    A ≤ a₊ ≤ B              C ≤ a₋ ≤ E
    x = r₊ − z              y = z − r₋
    0 ≤ l ≤ x,y ≤ k ≤ h     |x−y| ≤ κ
    distance(x,ℓ₊) ≤ η₊     distance(−y,ℓ₋) ≤ η₋.

The physical endpoints r₊,r₋ depend on the reference below.
Use one physical zero z for both steps. Test the directions
at wrap(x) and wrap(−y). Both half steps give **−h**, so a
forward half step tests the negative edge too. Exactly zero
can only be unresolved. All positions are linear.

Keep every occurrence in order. Even a repeated pair of
observations has its own endpoints and zero. Fix ρ and κ
in [0,h], and ε₀ in [0,2ρ]. Allow a single signed correction
u for the entire history. Vary only its bound β from 0 to
2ρ. At every occurrence require

    −ρ ≤ zᵢ ≤ ρ                         |u| ≤ β
    cᵢ in [−ρ,ρ] if measured            |zᵢ−cᵢ−u| ≤ ε₀ if measured.

A missing cᵢ imposes no reading inequality. It leaves the
physical radius and both endpoint intervals in force. There
is no further external change cap. No position, error,
approach effect or drift is estimated from the target.

## Where the correction cancels

Take wᵢ to be the zero in the coordinates of the indicated
endpoints. The change of variables is exact in both directions.

| Reference | Physical endpoints | Indicated zero w | Physical zero z | Reading residual |
|---|---|---|---|---|
| `fixed`, R437 shared | r₊ = a₊ and r₋ = a₋ | z | w | w−c−u |
| `scale`, same scale | r₊ = a₊+u and r₋ = a₋+u | z−u | w+u | w−c |

At **every** check, including an unread one,

    xᵢ = a₊ᵢ − wᵢ              yᵢ = wᵢ − a₋ᵢ
    xᵢ + yᵢ = a₊ᵢ − a₋ᵢ       zᵢ₊₁ − zᵢ = wᵢ₊₁ − wᵢ.

The last identity holds because the translation is constant
in time. In the second model a zero reading limits w directly.
The radius limits **w+u**. Even if every step, direction and
reading fits, all w must translate into the same physical
interval at once. Clipping w to [−ρ,ρ] would silently impose
another restriction. It may range as far as ±3ρ.

### A correction window for any proposed sequence

First check a proposed sequence w against all the step data
at one m,p. Then take these intersections. An empty group
of intervals imposes no condition.

| Reference | Check first | Permitted corrections u |
|---|---|---|
| Fixed | Every wᵢ in [−ρ,ρ] | [−β,β] ∩ ⋂ measured [wᵢ−cᵢ−ε₀, wᵢ−cᵢ+ε₀] |
| Same scale | Every measured wᵢ in [cᵢ−ε₀,cᵢ+ε₀] | [−β,β] ∩ ⋂ all [−ρ−wᵢ, ρ−wᵢ] |

For fixed endpoints put dᵢ = wᵢ−cᵢ at the measured checks.
There must be room for the spread of d and for the distance
from zero. For the same scale apply those two tests to **all**
w instead. These conditions are necessary and sufficient by
comparing the largest lower end with the smallest upper end.

    fixed        max d − min d ≤ 2ε₀       max |d| ≤ ε₀+β
    same scale   max w − min w ≤ 2ρ        max |w| ≤ ρ+β

Use zero for both left sides of an empty test. For the
same scale even β = 2ρ cannot repair an excessive diameter.
The smallest bound for a given w equals the distance of
the full correction window from zero, provided it exists.
The first bound for **some** compatible path may be smaller
and can exclude its endpoint.

### Controls and implications

* At β = 0 both references give u = 0, w = z. Every
  assignment agrees. At ρ = 0 also ε₀ = 0. With no checks
  all corrections and all allowed bands work. One check
  can constrain either, while neither case has any transition.
* For the same scale and ε₀ = 0 each measured w equals c.
  More generally, if every check is measured and
  |cᵢ|+ε₀ ≤ ρ for each one, **all** otherwise acceptable w
  already fit with u = 0. Increasing β then changes no
  reachable band, signed difference, match or minimum.
  Absolute physical positions may still change.
* With no zero readings, fixed endpoints make u irrelevant.
  On one scale every raw step still uses the common u. For
  either reference, setting ε₀ to 2ρ need not release every
  u for every physical path. A reading tests z−c−u.
* Change the coordinate origin by t. Add t to both indicated
  endpoints and their intervals, every supplied c and the
  center of the allowed physical interval. Add t also to
  z,w and both physical endpoints of a witness. Keep u,
  the bracket, phase and direction data unchanged. Every
  residual, step, difference and decision is invariant.
  Subtracting t proves the converse. Moving only the
  endpoints would describe a different experiment.
* For ρ = h = 0.4 take x = y = 0, a₊ = a₋ = 1.2, c = 0.4,
  ε₀ = β = 0.8. On one scale u = −0.8 is forced, w = 1.2,
  z = 0.4, r₊ = r₋ = 0.4. The fixed history is impossible.
  Wrapping the positions would erase the distinction.

    python -BS -m physics_first.ring_lag_reference_query --pair "0 0 U 0 0 U 0 0 1.2 1.2 1.2 1.2" --mismatch 0 --rho .4 --zeros .4 --epsilon .8 --beta .8 --calibration --support --paths

## Keeping a band and a correction together

The [calculation](../../../physics_first/ring_lag_reference.py)
uses exact rational arithmetic to describe sets over the reals.
It reuses the common-correction branch of [R437](../../../physics_first/ring_lag_bias.py).
In those routines Z now denotes w, W the next w, U the
common correction and R the bound β. The interpretation of
the local rows and the reconstruction of physical positions
are crucial.

### One occurrence

Split each circular test at the wrap, zero and the forward
half step as needed. Intersect with the step bracket. In each
combination keep strict, weak and singleton ends. For x below
h a positive report needs p < x. An unresolved one needs
x ≤ p. At h use the negative edge m. The backward step uses m
throughout. Reject impossible directions.

Use [the raw pair calculation](../../../physics_first/ring_lag_zero.py)
on m,p,w,x,y. The two indicated endpoint intervals bound
x+w and w−y. The mismatch gives bounds on x−y and y−x.
Every inequality contains at most two signed variables.
[Eliminate](../../../physics_first/ring_lag_zero_constraints.py)
x and y one at a time. Keep rows missing the eliminated variable
and compare each lower bound with every upper bound. Make a
comparison strict if either contributing end is strict. Cancel
opposites, halve a doubled term and its bound, reject false
constants and keep the tighter bound on each expression,
preferring strictness at a tie.

This preserves exactly the projection. At each step the
comparisons hold precisely when a common value can be chosen,
including when only a singleton remains. The new rows still
contain at most two terms. Each surviving alternative gives
a component in m,p,w. For each sign σ = ±1 add these rows.

| Reference | Physical interval | Reading if present |
|---|---|---|
| Fixed | σw ≤ ρ | σw − σu ≤ ε₀ + σc |
| Same scale | σw + σu ≤ ρ | σw ≤ ε₀ + σc |

A translated physical center t adds σt to the radius bound.
Directions and phase data are unchanged.

### Intersect before removing the shared variable

Start with the band rectangle, 0 ≤ β ≤ 2ρ and ±u ≤ β.
For each occurrence project out its w in each alternative.
Intersect the union with the prefix while retaining **m,p,u,β**.
Discard empty components, exact duplicates and those contained
by literal row inclusion. Save the unprojected local alternatives.

By induction a surviving setting has an assignment for the
entire prefix. The only quantities shared with a new check are
the retained ones. Conversely a full assignment projects onto
such a setting at each step. Removing u separately at each
check would allow a different translation at each occurrence.
Overlapping components describe possible settings and never
multiply the count of tracing orders.

* [Joint](joint.csv) gives the full m,p,u union at β = 2ρ.
  At any smaller bound intersect it with [−β,β] in u.
  This is exact because β occurs only in the budget.
* Remove u from the full joint system with variable β to get
  [constraints](constraints.csv) on m,p,β. These give the
  bands for every bound, including strict edges.
* At fixed β, optionally restrict the band to a target tile.
  Remove m,p to obtain the [possible corrections](corrections.csv).
  To project one w, restore all its local alternatives inside
  the whole joint set first. A witness for that occurrence
  can replace the previous one with no other changes at fixed
  shared coordinates. This gives [positions](positions.csv)
  for both coordinate systems. Positions from different
  marginals need not occur together.

### How to project an absolute position

On one scale the physical position is w+u. After eliminating
m,p and fixing β, consider one feasible component on w,u.
Let H and K be their tight individual upper limits and S
the tightest explicit cap on w+u, infinite if absent. Then

    sup(w+u) = min(H+K, S).

Set aside the sum cap. Take the coordinatewise maximum of
two feasible points, one approaching H and the other K.
It satisfies every remaining row. A difference upper bound,
for instance, holds by using the point with the larger
positive term and increasing the subtracted term. A lower
bound on the sum only improves. Consequently the corner
(H,K) satisfies these rows in the closure. If both individual
endpoints are attained, it satisfies them including all
strictness.

When H+K ≤ S, attaining the limit requires both individual
ends and an included S in case of a tie. When S < H+K,
move from any feasible point towards the corner. The segment
encounters S before the corner, preserving every other strict
row. This proves both the value and its inclusion flag.
Negate both coordinates for the lower bound. Each component
is convex, so its image is an interval. Merge these intervals
across components without filling holes.

## Do the same physical histories fit?

Asking for equality of the marginal positions or even of all
the signed transition intervals is weaker. Compare the full
sets of tuples

    (u,z₁,…,zₙ)

**before the target**, with the same supplied restrictions
on m,p. Each reference can choose its own feasible band,
endpoints and steps. In particular the two bands need not
agree. This test detects whether the same physical path at
the same correction can be explained at all under each rule.
It says nothing about which target tiles each one can reach.

The [path comparison](../../../physics_first/ring_lag_reference_paths.py)
retains every w with its own index. Use the raw constraints
without the readings or radius. Project out the common band
**after** intersecting all checks. For each component substitute
w = z or w = z−u. The new left side contains at most two signed
positions. The right side has form a+bu. A difference stays
fixed. A sum can acquire a term of ±2u. Keep the sign and
magnitude of that coefficient. Add the common physical radius,
readings and |u| ≤ 2ρ.

For a component of one model subtract the union of all
components of the other.

1. Discard an empty piece. Skip an opposing component
   disjoint from the piece.
2. To exclude one intersecting component, split by its
   **first failed inequality**. Keep all earlier rows and
   impose the complement of that row. Negate both sides
   and toggle strictness. Recurse on the other components.
3. After all subtractions project each remainder onto u.
   Pair lower and upper bounds as before, adding affine
   coefficients and retaining both signs. The final rows
   are 0 ≤ a+bu or 0 < a+bu. Intersect them and merge the
   resulting intervals.

This finite partition gives exactly the signed u for which
**some** tuple belongs only to the chosen side. Projecting
onto u before the subtraction would instead compare only
sets of available corrections. In [exclusive.csv](exclusive.csv)
the union on a side can be empty. At a particular β intersect
with [−β,β] first. An empty intersection on both sides
means equality, including when neither history is possible.
The nearest distance to 0, tracking contact, gives the first
β with a difference. A difference at u = 0 is impossible.
The reader offers this calculation for short histories via
`--paths`. Enumerating complements can grow rapidly with
the number of branches.

## How far could the zero have moved?

Use the history alone, imposing any known edges. Set

    D = maxᵢ |zᵢ₊₁−zᵢ| = maxᵢ |wᵢ₊₁−wᵢ|

for at least two occurrences. Use zero for a feasible empty
or single history. An impossible history gives no limit.
There are two distinct questions. How small can D be for
one fit? How large can it be over **all** fits?

### Exact signed changes and upper limits

Restore two consecutive w variables in the same whole-history
component. Keep them distinct and keep the same u. Remove
m,p,u together after both local alternatives are present.
At fixed β this gives a union of components for these two
variables. Apply [the sum argument](#how-to-project-an-absolute-position)
to wᵢ₊₁ and −wᵢ, then to their negatives. It gives the exact
signed difference interval with flags. Merge across components.
The [signed ranges](changes.csv) need not have simultaneous
extrema. One winning sign of one transition suffices to find
the supremum of D.

In a row mixing β with another variable the only possible
budget term is −β. Two copies of −β in one comparison leave
no other variable. Thus each signed marginal cap is constant
or has slope 1, and explicit difference caps are constant.
A signed limit on a component therefore has the form

    minⱼ (aⱼ + bⱼ β)               bⱼ in {0,1,2}.

A feasible component stays available as β increases. At the
minimum **all** tied caps must allow equality. Maximize over
the available components, signs and transitions. There
**one** tied winner attaining the limit is enough.

The [profile calculation](../../../physics_first/ring_lag_readings_bounds.py)
cuts at component entries, domain ends and line crossings.
Active components, ties and ordering stay fixed inside each
open interval. Test the cut points separately. Merge adjoining
parts only when formula, winning transition, sign and contact
agree. The [upper profiles](profiles.csv) cover every real
β admitting a history.

### Small fits and actual assignments

To require D ≤ Δ at a given β, propagate reachable position
intervals in order. At fixed m,p,u widen the preceding
intervals by Δ in both directions, preserving contact, then
intersect with the next observation. Retain the same middle
position at both adjacent transitions. Trace back one value
at a time at the end.

For unknown m,p,u retain them in the [R435 recurrence](../r435/REPLAY.md#unknown-edges-and-all-changes-at-once).
First require the preceding interval to exist before widening
it. Keep the right sides affine in Δ. Coefficients add in
a comparison and are halved along with a doubled term. They
stay nonnegative. Eliminate the last position, correction
and edges. The strongest lower threshold in each component,
then the earliest across components, gives the first change
cap and its inclusion. Choose an actual band and correction
at the cap used for a fit before tracing back.

For an upper witness demand the winning signed change at
least equal to an included limit, or strictly above an
excluded limit minus any positive rational tolerance. Retain
both local positions, choose m,p,u in order by conditional
projection, then both positions. All other occurrences can
be filled independently at that setting. For a supplied
physical path and band, impose w = z or w+u = z **at each
occurrence**, including unread ones. Intersect its permitted
u intervals across the path before selecting u.

Finally choose x consistent with a possible y in the original
step windows at w, then y in its section at x. Recover
a₊ = w+x, a₋ = w−y, r₊ = z+x and r₋ = z−y. Check the
original endpoints, steps, directions, circular errors,
mismatch, correction and residuals. [Motion](motion.csv)
records both bounds at each probe. The [fits](fits.csv)
and [assignments at the extremes](extremes.csv) attain
included limits or come strictly within 10⁻⁶ µm of excluded
ones. The example tolerance changes no decision or limit.

## First history, target and match

Use the [target audit](../../../physics_first/ring_lag_bias_audit.py)
to partition the band square into rectangles with constant
offset feasibility and matching geometry lists. These
[tiles](tiles.csv) include rectangles where the target is
impossible even though the calibration can fit.

Intersect every whole-history component on m,p,β with
each tile, respecting all open ends. Remove m,p. The union
of feasible β is an upper interval, since increasing β
preserves a witness. Its first contact is included if any
tied component includes it. Missing entries are `never`.
Order an included threshold before an excluded one at the
same value. Preserve singleton points at 0 and 2ρ.

| Event | Earliest entry across which tiles? |
|---|---|
| History | Any tile |
| Target | Any tile with a feasible offset |
| Match for one eligible order | A feasible tile containing its geometry in the saved column |
| Specified orders together | A feasible tile containing each geometry in its requested column |

Form the union of lists at each entry. Distinguish impossible
history, impossible target and missing signed link before
testing separation or match. With an eligible comparison,
a column separates if the union for it is empty. Otherwise
some setting admits a match. The least sufficient choice
is the first empty column in the nested sequence 0,1,2,4.
`fail` means even four counts can match. Increasing β can
only add settings **within one interpretation**. The two
interpretations need not be ordered.

[Ranges](ranges.csv) and [onsets](onsets.csv) describe
the full sweep. [Comparison](comparison.csv) overlays the
two decision schedules, both motion profiles, the first
entry of each physical path difference and every crossing
of active profiles. Store each cut point and each open
interval separately. Every comparison flag is constant
on the corresponding cell. Probes add examples and checks
without deciding the continuum by interpolation.

### How many orders can occur together?

A [matching](../r432/groups.csv) exhibits disjoint orders.
A vertex cover of the same size proves no larger matching
exists. Apply the matching and cover certificates to the
union and to each reachable tile, for each saved column,
problem, map selection, measurement and horizontal rule.

1. The union lists every order that can occur **somewhere**.
   Its disjoint size is an upper bound.
2. The largest disjoint size over single tiles gives the
   **attainable maximum**. Also test whether a tile supports
   the entire union list.
3. For each [selection](by_map.csv) test whether one tile
   gives all four lists, and separately whether one tile
   gives all four attainable maxima.

Any actual setting belongs to one tile. Conversely choose
one reachable m,p in a tile, one u, one zero path and one
assignment of all steps and endpoints. Keep that calibration
across **all** maps. Each order in the tile has its own
explanations respecting the marks, alignment and signed
products. Within a tile the geometry lists are constant,
so these explanations require no change to the calibration.
This proves the simultaneous tests in both directions.

Nesting implies the worst local minimum equals the robust
minimum. A tile matching the longest initial string of
columns already witnesses it. That need not yield every
union list. With both signed changes only geometry 1425
survives the position test. A tile for its most demanding
matching column can attain its full lists together.

## The strict corner

Use the Narrow B target throughout this example. Take
s in [−0.001,0.001], ν = 0.20, direction U, ℓ = +0.35 and
η = 0.25. The circular reading and bound together give
{−0.20} ∪ [0.10,0.20]. The negative point comes from
0.35+0.25−0.80. Intersect with [−m,p]. Both horizontal
assumptions give these results with both signed changes
in circulation.

| Tile | m | p | Available offsets | Least extra counts |
|---:|---|---|---|---|
| 1 | < 0.20 | < 0.10 | None | Impossible target |
| 2 | < 0.20 | ≥ 0.10 | Positive only | 1 |
| 3 | ≥ 0.20 | < 0.10 | Negative point only | 0 |
| 4 | ≥ 0.20 | ≥ 0.10 | Both signs | 4 |

Use the following [raw observations](steps.csv) for
`B-shared`. Take κ = 0. The brackets and circular tests
allow all magnitudes in [0,h] before the other conditions.

| Check | Directions | a₊ | a₋ | x = y |
|---:|---|---|---|---|
| 1 | P,U | 0.11 | [−0.15,−0.07] | 0.11−w₁ |
| 2 | P,N | [0.15,0.23] | −0.19 | 0.19+w₂ |

Equal magnitudes put w at the midpoint of the two endpoints.
Each indicated zero can range over [−0.020,0.020] before
the physical and reading tests. The directions require

    p < 0.11−w₁ ≤ m < 0.19+w₂.

These impose no further restriction on the two w before
applying the target. The same m = 0.14, p = 0 works for
the whole square. Tile 4 needs **w₁ < 0.010 < w₂**.
Every such crossing works at m = 0.20, p = 0.10. Equality
at either check precludes this tile. In it, orders 13285,
16435 and 19375 can match even with two counts. Saving
all four separates them.

### When can the two positions cross?

Use c = (0,0). Both references admit tile 2 at u = w₁ = w₂ = 0.
Let t = 0.010. At given u each w can be chosen independently
in the intersection on its row, including the indicated
limit ±0.020. A crossing needs t in the **interior**.

| Reference | Also intersect each w with | Some u gives tile 4 exactly when |
|---|---|---|
| Fixed | [−ρ,ρ] ∩ [u−ε₀,u+ε₀] | ρ > t, ε₀ > 0 and ε₀+β > t |
| Same scale | [−ε₀,ε₀] ∩ [−ρ−u,ρ−u] | ε₀ > t and ρ+β > t |

For fixed endpoints the required correction is in
(t−ε₀,t+ε₀). For one scale it is in (−ρ−t,ρ−t).
Intersect with the closed budget. In the latter case
ε₀ > t already implies ρ > 0. For sufficiency choose
positions a sufficiently small positive distance on
either side of t. At ε₀ = 0 the fixed zeros coincide
and the same-scale w both vanish, so neither can cross.

### Identical physical paths and opposite decisions

For the two [plotted cases](lag_reference.png) both ρ and
ε₀ are at most 0.020. Thus any tuple satisfying

    |u| ≤ β           |zᵢ| ≤ ρ            |zᵢ−u| ≤ ε₀

already satisfies the raw bounds |wᵢ| ≤ 0.020 under **both**
references. The band above works in each case. Conversely
all three constraints are necessary. This proves equality
of the complete pre-target tuple sets for **every** β, also
checked by [set subtraction](#do-the-same-physical-histories-fit).
It does not require the same band after selecting a target.

All changes from −2 min(ρ,ε₀) to +2 min(ρ,ε₀) occur at u = 0.
There can be no larger change by subtraction and the radius.
In particular a constant zero works. In the figure take a
vertical slice at one common u. The physical threshold for
the fixed interpretation is t. On one scale it is t+u.

| Case | ρ | ε₀ | Bound shown | Fixed, least | Same scale, least | Sharp D, attained |
|---|---:|---:|---:|---:|---:|---:|
| `B-shared@1/200` | 0.020 | 0.005 | 0.010 | 4 | 1 | 0.010 |
| `B-radius` | 0.010 | 0.015 | 0.005 | 1 | 4 | 0.020 |

In the first case fixed endpoints need four counts for
β > 0.005. At the plotted bound tile 4 requires u in
(0.005,0.010]. Choose u = +0.010 and z = (0.005,0.015).
Fixed endpoints give w = z. One scale gives w = (−0.005,0.005)
and no allowed choice there can exceed 0.005.

In the second case fixed endpoints keep the one-count
guarantee for every β. One scale needs four counts for
**every positive β**. At β = 0.005 the tile 4 corrections
are [−0.005,0). Choose u = −0.005 and z = (0,0.010).
Then w = (0.005,0.015) on that scale. With those w held
fixed the full u interval before imposing the plotted
budget is [−0.015,−0.005]. Only −0.005 remains at this
budget, even though other w can realize other corrections.

Both crossing examples use m = 0.20, p = 0.10 and these
**same indicated endpoints and steps**. The two right
columns give the physical endpoints in the examples.

| Check | w | a₊, a₋ | x = y | First case, fixed r₊, r₋ | Second case, same scale r₊, r₋ |
|---:|---:|---|---:|---|---|
| 1 | 0.005 | 0.110, −0.100 | 0.105 | 0.110, −0.100 | 0.105, −0.105 |
| 2 | 0.015 | 0.220, −0.190 | 0.205 | 0.220, −0.190 | 0.215, −0.195 |

The reading residuals in order are (−0.005,+0.005) and
(+0.005,+0.015). The noncrossing interpretation of each
tuple fits with m = 0.15, p = 0.10. With positions alone
and known horizontal alignment the least choices are the
same as in the figure. With hidden alignment, two counts
suffice on the easier side and even four can match on
the harder side.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared@1/200 --beta .01 --measurement combined --counts lower --paths --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .005 --measurement combined --counts lower --paths --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared@1/200 --beta .005 --measurement combined --counts lower --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared@1/200 --beta .005000000000000001 --measurement combined --counts lower --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta 0 --measurement combined --counts lower --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .000000000000000001 --measurement combined --counts lower --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .005 --horizontal known --counts two --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .005 --counts all --support --ids --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .005 --edges .20 .10 --measurement combined --counts two --ids --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .005 --calibration --support --paths

### An exact reading on the boundary

Restore ρ = 0.020. In `B-shared-line` both c equal 0.010.
At ε₀ = β = 0 only tile 1 is reachable. The history works
and the target is impossible. At ε₀ = 0 and any positive
β the fixed interpretation can lower both zeros with a
negative u or raise both with a positive u. Tiles 2 and
3 become available. One count suffices. On one scale
w stays at 0.010 at both checks so the target remains
impossible. At any positive ε₀ both interpretations allow
a crossing already at u = 0.

With both c at 0.020 and ε₀ = 0 only tile 3 works for the
target through β = 0.010. Zero extra counts suffice. A
larger bound also opens tile 2 under the fixed interpretation.
On one scale both w remain at 0.020. Use the commands
below to check these contacts and the lower endpoint.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --beta .01 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --beta .015 --support --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --epsilon .005 --beta .005 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --epsilon .005 --beta .01 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --epsilon .005 --beta .04 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --epsilon .000000000000000001 --beta .01 --measurement combined --counts two
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-line --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-line --beta .000000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-line --epsilon .000000000000000001 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-high --beta .01 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-high --beta .010000000000000001 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-low --beta .04 --measurement combined --counts none

## Two Narrow records

Use the same [five-check histories](../r437/REPLAY.md#two-narrow-records).
Both targets and the history are feasible throughout the
basic example. Keep both signed circulation changes unless
stated otherwise. Both horizontal choices agree for those
records.

| Record | Shift s | Bound ν | Direction | Reading ℓ | Error η |
|---|---|---|---|---|---|
| A | [−0.35,−0.25] | 0.25 | N | −0.175 | 0.0255 |
| B | [−0.001,0.001] | 0.20 | U | +0.35 | 0.25 |

Take ρ = 0.030, κ = 0.060 and all cᵢ = 0. At check 3 the
indicated endpoints are exact.

| Record | a₊, a₋ | Bracket | Forward | Backward |
|---|---|---|---|---|
| A | +0.17, −0.17 | [0.10,0.20] | U +0.175 ± 0.025 | U −0.15 ± 0.05 |
| B | +0.18, −0.18 | [0.15,0.25] | P +0.175 ± 0.025 | N −0.20 ± 0.05 |

Use exact signed circular readings at the other four checks.
Both magnitudes equal 0.20 in A with directions P,N, or
0.10 in B with U,U. Exact indicated endpoints at the
corresponding positive and negative positions fix w₁ = w₅ = 0.
At checks 2 and 4 the intervals allow all positions used below.

### Which end of the interval matters?

The steps at check 3 and the other four directions imply

    A    0.17−w₃ ≤ p < 0.20          0.17+w₃ ≤ m < 0.20
    B    0.10 ≤ p < 0.18−w₃          0.10 ≤ m < 0.18+w₃.

The raw and circular tests with these edges allow
−0.030 < w₃ ≤ 0.020 in A and −0.020 ≤ w₃ ≤ 0.030 in B.
The [negative target in A](../r431/REPLAY.md#the-negative-edge-in-example-a)
can match even with four counts precisely if m < 0.15 is
possible. This requires **w₃ < −0.020**. In B a match with
the lower facing count already saved requires m ≥ 0.20.
This requires **w₃ > +0.020**. In both examples the strict
inequality also suffices by choosing edges in the indicated
intervals. Exact contact leaves the cheaper choice intact.

| Record | Position, hidden alignment | Position, known alignment | With both signed changes |
|---|---|---|---|
| A before loss | 4 | 4 | 2 |
| A after loss | Even 4 can match | Even 4 can match | Even 4 can match |
| B before loss | 2 | 1 | 1 |
| B after loss | Even 4 can match | 4 | 4 |

For fixed endpoints either exact end with a reading forces
|u| ≤ ε₀. Thus |w₃| ≤ ε₀+min(β,ε₀). A correction of the
appropriate sign can realize any position just beyond the
threshold when that bound permits it, keeping the other
four positions at 0. On one scale the end readings constrain
w₁ and w₅ directly. At the middle |w₃| ≤ ε₀, and u = 0
already realizes a crossing if the reading allows one.
The exact conditions for losing the cheaper choices are

    fixed        ε₀ + min(β,ε₀) > 0.020
    same scale   ε₀             > 0.020.

    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --epsilon .01 --beta .01 --measurement combined --counts two --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --epsilon .01 --beta .010000000000000001 --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .01 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .010000000000000001 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle@1/100 --beta .015 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle@1/100 --beta .015 --counts all --horizontal known
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle@1/100 --beta .015 --counts two
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle@1/100 --beta .015 --counts two --horizontal known

### Check an attempted extra match

Take ε₀ = 0.010 and β = 0.015. The [earlier B witness](../r437/REPLAY.md#follow-the-extra-match)
used m = 0.2025, p = 0.12875, middle position 0.02375 and
four zeros. Fixed endpoints would require u ≥ 0.01375
at the middle and |u| ≤ 0.010 at either end. On one scale
the proposed w₃ = 0.02375 already violates its own reading.
Even if one asks for **some other** assignment, m = 0.2025
requires w₃ > 0.0225. Neither reference admits that band
with all five readings. The unrestricted histories still
admit the B target and one count suffices.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts lower --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .015 --edges .2025 .12875 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts two --order 13285
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts all --order 13285
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --epsilon .01 --beta .015 --measurement combined --counts all --ids

### What about a quiet fit?

With all cᵢ = 0 a stationary zero works. In the basic records
the sharp upper value is the same for both references,

    sup D = 2 min(ε₀,0.030).

Subtract the two reading residuals and also use the physical
radius. At u = 0 take opposite extremes at check 3 and a loose
neighbor. Choose the negative sign at check 3 in A and the
positive sign in B. This attains the bound below 0.060 and
approaches or attains it at 0.060. Contact at 0.060 in A
requires extra care.

* With fixed endpoints, the middle can reach neither extreme
  ±0.030. Both inner transitions involve it and both outer
  transitions touch zero. The limit is excluded.
* On the same scale at ε₀ = 0.030 or β = 0 the same obstruction
  holds whenever the value is 0.060. But for ε₀ > 0.030
  and β > 0 choose 0 < d ≤ min(0.010, β, ε₀−0.030).
  Use u = −d, w₂ = 0.030+d, w₃ = −0.030+d and the other
  w equal to zero. Then z₂ = 0.030 and z₃ = −0.030.
  The limit is **attained**. In B it is already attained
  at u = 0 whenever ε₀ ≥ 0.030.

At ε₀ = 0.010 and β = 0.015 the sharp value is 0.020,
attained under both rules. With fixed endpoints all four
signed transition intervals are [−0.020,0.020]. On one scale
the first and last shrink to [−0.010,0.010] while the two
inner ones stay the same. In B the indicated position at
check 3 on that scale ranges over [−0.010,0.010] but its
physical position ranges over [−0.025,0.025]. The exact
end positions pin w there and let z move with u.

    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --epsilon .03 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .03 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --epsilon .005 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .015 --beta .005 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .015 --beta .005000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle@3/50 --beta .000000000000000001 --calibration --support --paths

### Which readings to keep

Keep ε₀ = 0.010 and the exact indicated endpoints at checks
1 and 5. Removing a zero reading preserves both step readings
and both raw endpoint intervals. Here **keep** means retain
the cheaper choice in the table above.

| Zero readings retained | Subsets | Fixed, β ≤ 0.010 | Fixed, β > 0.010 | Same scale, all β |
|---|---:|---|---|---|
| Missing check 3 | 16 | Lose | Lose | Lose |
| 3 but neither 1 nor 5 | 4 | Keep | Lose | Keep |
| 3 and either or both of 1,5 | 12 | Keep | Keep | Keep |

Without c₃ take u = 0, w₃ just past the unfavorable threshold
and all other w equal to 0. With c₃ and one scale, |w₃| ≤ 0.010
suffices. With fixed endpoints, absence of both end readings
lets the correction exceed 0.010 in magnitude when β does.
Checks 2 and 4 can follow that correction even when measured.
Either end reading prevents it. The [focused tests](../../../tests/test_ring_lag_reference.py)
include every subset for each record.

    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle-only --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle-only --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle-missing --epsilon 0 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle-missing --epsilon 0 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --zeros "0 ? 0 ? ?" --epsilon .01 --beta .06 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --zeros "? ? 0 ? 0" --epsilon .01 --beta .06 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle --zeros "? 0 0 0 ?" --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --zeros "? 0 0 0 ?" --epsilon .01 --beta .015 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --unread --beta 0 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle-only@1/100 --beta .015 --measurement combined --counts lower --paths --support

### If both end checks have some play

Use `A-interval-ends` and `B-interval-ends`. Both indicated
end positions can vary by ±0.010. Keep all five readings
of zero with ε₀ = 0.010. The same scale still keeps the
cheaper choice. Fixed endpoints lose it for β > 0.010.
For B choose

    d = min(0.005, β−0.010)
    u = 0.010+d         w₁ = w₅ = d
    w₂ = w₄ = u         w₃ = 0.020+d.

Reverse all these signs in A. Every residual has magnitude
at most 0.010. For smaller positive half-widths at both ends
include them in the minimum for d. Even a width of 10⁻¹⁸
works in the strict test. Both sharp motion limits stay
0.020 inclusive, by subtraction and the same u = 0 examples.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-interval-ends --epsilon .01 --beta .015 --measurement combined --counts lower --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --scenario A-interval-ends --epsilon .01 --beta .015 --measurement combined --counts all --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-interval-ends --epsilon .01 --beta .01 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-interval-ends --epsilon .01 --beta .010000000000000001 --measurement combined --support

### If the middle indication is displaced

Restore exact end checks and keep ε₀ = 0.010. Move just c₃
by 0.010 towards the unfavorable side, negative in A and
positive in B. At β = 0 the reading interval just touches
the threshold. Every positive β then loses the cheaper choice
with fixed endpoints. With the same scale |w₃−c₃| ≤ 0.010
continues to exclude a strict crossing. Moving c₃ the other
way preserves the cheaper choice under both rules.

    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle-minus --epsilon .01 --beta .000000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle-plus --epsilon .01 --beta .000000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario A-middle-plus --epsilon .01 --beta .02 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle-minus --epsilon .01 --beta .020000000000000001 --measurement combined

### An unread middle

Use the two additional controls `A-radius-missing` and
`B-radius-missing`. Take **ρ = 0.020**, exact readings of 0
at checks 1,2,4,5 and no indication at 3. The observations at
3 still refer to the same raw intervals as before.

With fixed endpoints |w₃| ≤ 0.020. Exact end readings force
u = 0 and all other positions vanish. The cheaper choice
survives for every β. The sharp upper limit is D ≤ 0.020.

On one scale all measured w vanish. Their physical zeros
all equal u. The unread w₃ can be as far as 0.020+β from
zero until its step constraints intervene. At any positive
β choose 0 < d < min(0.010,β). In A take u = +d and
z₃ = −0.020, giving w₃ = −0.020−d. In B take u = −d and
z₃ = +0.020. This loses the cheaper choice in both records.
The bound on the largest change is sharp throughout,

    sup D = min(0.020+β, 0.030).

At the plateau A excludes equality because w₃ > −0.030
and w₃ ≤ 0.020. B reaches +0.030 at u = −0.010. Both
changes are measured relative to neighbors whose indicated
position is zero. A constant path remains possible.

    python -BS -m physics_first.ring_lag_reference_query --scenario A-radius-missing --beta .005 --measurement combined --counts all --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius-missing --beta .005 --measurement combined --counts lower --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario A-radius-missing --beta .01 --calibration --support --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius-missing --beta .01 --calibration --support --paths

## The same absolute changes

Return to [the two B checks](#the-strict-corner) with
ρ = 0.020, ε₀ = 0.010. In `B-shared-down@1/100` set
c = (0.020,0). In `B-shared-up@1/100` set c = (0,0.020).
Keep the order of the step observations in both examples.
Let L = min(0.030+β,0.040).

| Indications | Fixed, z₂−z₁ | Same scale, z₂−z₁ | Fixed target and least | Same scale target and least |
|---|---|---|---|---|
| Down | [−L,0] | [−0.030,0] | Impossible at 0, then 1 | Impossible throughout |
| Up | [0,L] | [0,0.030] | 4 throughout | 4 throughout |

For the downward case with fixed endpoints we require

    0.010+u ≤ z₁ ≤ 0.030+u
   −0.010+u ≤ z₂ ≤ 0.010+u

and the physical radius. Thus z₂ ≤ z₁. Equality works
at z₁ = z₂ = 0.010 with u = 0. The largest fall follows
from z₁ ≤ 0.020 and z₂ ≥ max(−0.020,−0.010−β).
Choose u = −min(0.010,β) and both indicated extremes
consistent with those bounds. For the same scale
w₁ in [0.010,0.020] and w₂ in [−0.010,0.010] already
fit at u = 0. Swapping the indications reverses the
interval of changes since the raw square is symmetric
before the target. Convexity of the linear constraints
on that square fills each interval.

Thus **within each reference** the two examples have
identical sets of absolute changes. For the downward case
at positive β a negative u can lower both fixed zeros
below 0.010, giving tile 2. A positive u can raise both
above it, giving tile 3. At β = 0.005 the corresponding
correction intervals are [−0.005,0) and (0,0.005].
No crossing is possible. On one scale w₁ ≥ 0.010 ≥ w₂
precludes every target tile except the infeasible tile 1.
The upward example permits tile 4 already at u = 0.

Reversing the **whole history** including the readings
has a different meaning. It preserves band feasibility
and all decisions. It reverses the order of the transitions
and negates their signs. Hence D is unchanged.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down@1/100 --beta .005 --paths --support --measurement combined --counts lower
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-up@1/100 --beta .005 --paths --support --measurement combined --counts lower
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down@1/100 --beta 0 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down@1/100 --beta .000000000000000001 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down@1/100 --beta .005 --measurement combined --counts lower --ids --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down@1/100 --beta .005 --edges .2 .1 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down@1/100 --beta .04 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down --beta .01 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-down --beta .010000000000000001 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-up --beta 0 --measurement combined

## Sixteen, twenty or twenty-six

Use positions alone, hidden horizontal alignment and all
four counts. For `four-counts` take s in [0.05,0.225],
ν = 0.20, direction U, ℓ = −0.3125, η = 0.2875.
Take κ = 0. The brackets and circular tests initially
allow every magnitude in [0,h].

| Check | Directions | a₊ | a₋ | x = y |
|---:|---|---|---|---|
| 1 | U,N | [0,0.08] | −0.04 | 0.04+w₁ |
| 2 | P,N | 0.21 | [−0.25,−0.17] | 0.21−w₂ |

Again the raw w form the square [−0.020,0.020]² before
radius and readings. This time the directions give

    m < 0.04+w₁ ≤ p < 0.21−w₂.

For instance m = 0, p = 0.10 works on that entire square.
Within this calibration the [six tiles](tiles.csv) give
the following [geometry lists](orders.csv) and [disjoint
sizes](by_map.csv) in the last column.

| Geometry | Edge conditions | Disjoint matches |
|---|---|---:|
| 177 | m ≥ 0.025 and p ≥ 0.20 | 6 |
| 481 | m ≥ 0.025 | 10 |
| 1577 | m > 0.05 | 10 |

Geometry 1577 needs w₁ > 0.010. Geometry 177 needs
w₂ < 0.010. Thus all 26 together need the **opposite
crossing** to B, w₁ > 0.010 > w₂. This also suffices.
Take p = 0.20 and m strictly between 0.05 and 0.04+w₁.

Use c = (0,0). Report each result as the disjoint size
of the union / most disjoint orders at one setting.

| ρ | ε₀ | β | Fixed | Same scale |
|---:|---:|---|---:|---:|
| 0.020 | 0 | [0,0.010] | 16 / 16 | 16 / 16 |
| 0.020 | 0 | (0.010,0.040] | 26 / 20 | 16 / 16 |
| 0.020 | 0.005 | [0,0.005] | 16 / 16 | 16 / 16 |
| 0.020 | 0.005 | (0.005,0.040] | 26 / 26 | 16 / 16 |
| 0.010 | 0.015 | 0 | 16 / 16 | 16 / 16 |
| 0.010 | 0.015 | (0,0.020] | 16 / 16 | 26 / 26 |

At w₁ = w₂ = 0, m = 0.0325 and p = 0.205 the first two
geometries work together. With exact readings and fixed
endpoints w₁ = w₂ = u. For β > 0.010 the last two can work
together above the threshold, but all three cannot. Tile 5
attains the maxima for every column at once while missing
part of the union. With the same scale w₁ = w₂ = 0 throughout.

With positive individual allowance the [strict crossing
test](#when-can-the-two-positions-cross) applies with the
checks exchanged. At ρ = 0.020, ε₀ = 0.005 and β = 0.010
use u = 0.010 and z = (0.015,0.005) with fixed endpoints.
For the control `four-radius`, at β = 0.005 use u = −0.005
and z = (0.010,0) on one scale. Both give w = (0.015,0.005).
All 26 now fit in tile 6 with m = 0.0525, p = 0.20, **one**
sequence and **one** correction across maps. Within each
row of the table the physical tuple sets before the target
agree between references, by the same raw-square argument
as in [the figure](#identical-physical-paths-and-opposite-decisions).

    python -BS -m physics_first.ring_lag_reference_query --scenario four-radius --beta 0 --counts all --ids --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario four-radius --beta .005 --counts all --ids --paths --support
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts@1/200 --beta .01 --counts all --ids --paths --support
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --beta .01 --counts all --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --beta .010000000000000001 --counts all --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --beta .02 --counts all --ids --support
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --epsilon .000000000000000001 --beta .01 --counts all --ids --edges .0500000000000000005 .20
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --epsilon .005 --beta .005 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --epsilon .005 --beta .005000000000000001 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --epsilon .01 --beta 0 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --epsilon .01 --beta .02 --counts all --horizontal known
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --beta .02 --counts all --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts-line --beta .01 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts-down --beta 0 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts-up --beta 0 --counts all
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts-unread --beta 0 --counts all

## An excluded motion limit

In `B-open-limit` use ρ = κ = 0.040. The [first pair](../r436/REPLAY.md#why-contact-matters)
fixes w₁ = 0, both magnitudes 0.14 and m,p ≥ 0.14.
The next requires x = 0.18 and y = 0.18+w₂. The N
reading +0.20 ± 0.38 after wrapping allows y ≤ 0.18
or y ≥ 0.22. But y > m ≥ 0.14. Thus the raw possibilities
are exactly

    w₂ in (−0.040,0] ∪ {+0.040}.

Every value works at m = p = 0.14. Only the isolated point
can give m ≥ 0.20, for example with m = 0.21, p = 0.16.
Use c = (0,−0.020). The negative side can approach −0.040
at an effective allowance of 0.020. Attaining +0.040
requires 0.060. Fixed endpoints allow ε₀+min(β,ε₀)
around c₂ because of the first reading. On one scale
the allowance is just ε₀ and u = 0 fits every w in
the raw set that passes the second reading.

| ε₀ | β | Fixed | Same scale | Least signed choice, fixed / same scale |
|---:|---|---|---|---|
| 0.010 | [0,0.010) | D ≤ 0.030+β | D ≤ 0.030 | 1 / 1 |
| 0.010 | [0.010,0.080] | D < 0.040 | D ≤ 0.030 | 1 / 1 |
| 0.030 | [0,0.030) | D < 0.040 | D < 0.040 | 1 / 1 |
| 0.030 | [0.030,0.080] | D ≤ 0.040 | D < 0.040 | 4 / 1 |

At ε₀ = 0.010 the smallest D is max(0,0.010−β)
with fixed endpoints and 0.010 with one scale, both
included. At ε₀ = β = 0.030 the fixed interpretation
first permits +0.040 with u = 0.030. This closes the
upper limit without changing its value. A change of
−0.040 remains impossible. The tests approach an open
limit to within 10⁻⁵⁰ µm using exact fractions.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit@3/100 --beta .029999999999999999 --measurement combined --counts lower --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit@3/100 --beta .03 --measurement combined --counts lower --paths
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit --epsilon .01 --beta .009 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit --epsilon .01 --beta .01 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit --epsilon .01 --beta .049999999999999999 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit --epsilon .01 --beta .05 --measurement combined --support --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-reverse --epsilon .01 --beta .05 --measurement combined --support --counts lower --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-open-limit --epsilon .03 --beta .03 --measurement combined --support

### Isolated points and impossible histories

* In `A-isolated` and `B-isolated` one indicated zero
  is fixed at 0. The [other](../r435/REPLAY.md#when-equality-decides)
  ranges in {−0.040} ∪ [0,0.030) in A and [−0.030,0] ∪
  {+0.040} in B. All c equal 0. The extra match needs the
  isolated point. With fixed endpoints it enters exactly
  when ε₀ ≥ 0.020 and β+ε₀ ≥ 0.040. On one scale ε₀ ≥ 0.040
  is necessary and sufficient. All of these contacts close.
* In `B-singleton` the first two w are 0.020 and 0 with
  indications of 0, followed by the informative B check.
  With ε₀ = 0.015 the fixed history requires β ≥ 0.005.
  At equality u = 0.005 and one count suffices. Every larger
  bound permits four to be needed. On one scale the first
  reading already rules out the entire history. At ε₀ = 0.010
  the fixed history requires β ≥ 0.010, with u = 0.010
  forced and one count sufficient throughout that range.
* In `displaced-band` the [two checks](../r436/REPLAY.md#one-band-for-both-checks)
  require |w₂−w₁| < 0.010. The indications are −0.020
  and +0.020. Both references require ε₀ > 0.015 because
  z₂−z₁ ≥ 0.040−2ε₀. This suffices at u = 0 by moving
  the two positions equally towards one another.
* In `full-change-swap` the indicated endpoints fix
  w₁ = −h, w₂ = +h, c = (+h,−h). In either interpretation
  ε₀ = 2h is necessary and sufficient. D = 0.8. These
  positions are on a linear scale even at the phase cut.
* In `A-stages-from-zero` with ε₀ = 0.010 the history fits
  from β = 0 under either rule. A target needs w below
  −0.0295, since y = 0.23+w, m ≥ y and m < 0.2005.
  The first fixed endpoint caps |u| at 0.010. On one scale
  the middle reading directly bounds |w| by 0.010. Neither
  reaches the target. Reporting a separated pair here
  would assume a feasible target.
* In `split-middle` at ε₀ = 0.10 and β = 0 the ends are
  −0.10 and +0.10. The middle lies in [−0.10,−0.05] ∪
  [0.05,0.10]. Each transition alone can vanish. The least
  simultaneous D is 0.15. In `conflict` at ε₀ = 0.010
  and β = 0.020 a cap of zero fails but every positive
  cap works.

    python -BS -m physics_first.ring_lag_reference_query --scenario A-isolated --epsilon .02 --beta .019999999999999999 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_reference_query --scenario A-isolated --epsilon .02 --beta .02 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-isolated --epsilon .02 --beta .02 --measurement combined --counts lower --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-isolated --epsilon .019999999999999999 --beta .08 --measurement combined --counts lower --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-singleton --beta .02 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario B-singleton --epsilon .01 --beta .01 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-singleton --epsilon .01 --beta .010000000000000001 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario displaced-band --epsilon .015 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_reference_query --scenario displaced-band --epsilon .015 --beta .000000000000000001 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario displaced-band --epsilon .015000000000000001 --beta 0 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario full-change-swap --beta .8 --calibration
    python -BS -m physics_first.ring_lag_reference_query --scenario full-change-swap --epsilon .8 --beta 0 --calibration
    python -BS -m physics_first.ring_lag_reference_query --scenario A-stages-from-zero --epsilon .01 --beta .0195 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario A-stages-from-zero --epsilon .01 --beta .019500000000000001 --measurement combined

## What changed across the examples

Use [all 267 earlier cases](../r437/cases.csv) from 98 sources
and keep the four [planned radius controls](PLAN.md#predictions-and-controls)
separate. Count each case once per question if the answer differs
anywhere in the exact overlay. Categories can overlap. A change in
a minimum requires both targets and the corresponding comparisons
to be available at the same bound. The comparisons describe these
records, with no probability interpretation.

| Question | Earlier cases | Radius controls |
|---|---:|---:|
| Different reachable tiles, including infeasible targets | 107 | 4 |
| History or target availability differs | 27 | 0 |
| Different union including unavailable answers | 102 | 4 |
| Different order lists when both targets are possible | 75 | 4 |
| Different attainable disjoint maximum in some selection | 69 | 4 |
| Different ability to attain all four lists in some selection | 23 | 0 |
| Different ability to attain all four maxima in some selection | 10 | 0 |
| Different least choice in some selection | 60 | 3 |
| Different least choice with equal sharp D and contact | 50 | 1 |
| Different least choice with identical pre-target physical tuples | 28 | 1 |

The [1,135 cells](comparison.csv) for the earlier cases include
extra tiles under fixed endpoints only. In 22 cases a possible
target under fixed endpoints can face an impossible history on
one scale. In another five both histories can fit while only
fixed endpoints permit the target. In `A-stages` the difference
can also occur before the fixed target is possible.

Among the earlier cases the change in least choice always favors
one scale. Across all maps for pairs, 46 cases change with
positions and hidden alignment, 51 with positions and known
alignment and 43 with both signed changes. In that last test
the transitions from fixed to same scale are as follows.

| Fixed | Same scale | Cases |
|---|---|---:|
| 4 | 1 | 24 |
| Even 4 can match | 2 | 15 |
| 2 | 1 | 2 |
| 4 | 0 | 1 |
| 1 | 0 | 1 |

The 16 cells of the four controls go the other way. All four
give extra tiles on one scale. The three that change a minimum
are `B-radius`, `A-radius-missing` and `B-radius-missing`.
The exception `four-radius` changes the simultaneous maximum.
A pattern across the earlier cases would have missed this
reversal.

### Physical paths and motion

At the full budget, the pre-target physical tuples give
a different classification from the reachable tiles.

| A tuple can occur exclusively under | Earlier cases | Radius controls |
|---|---:|---:|
| Neither reference, sets equal including empty sets | 104 | 2 |
| Fixed endpoints only | 41 | 0 |
| Same scale only | 52 | 2 |
| Each reference has some tuple the other lacks | 70 | 0 |

For example, in `B-middle@1/100` fixed endpoints give exclusive
tuples for 0 < |u| ≤ 0.010. The same scale gives exclusive
tuples for 0 < |u| ≤ 0.030. At a nonzero correction the first
and last zeros are 0 in the former, u in the latter. In
`A-open` the exclusive correction set on one scale includes
an isolated −0.030. See [exclusive.csv](exclusive.csv) for
every signed component.

In 61 earlier cases the upper motion answer changes. In 22
the fixed history alone can fit at some bound. In 34 the
fixed upper value is larger somewhere both fit. In two
only fixed endpoints can reach an otherwise identical upper
limit, and in three only the same scale can reach it.
In the two missing-middle controls the same scale gives
a larger value. The [exact formulas](profiles.csv) keep
contact and the winning signed transition.

## Reader

Run the [reader](../../../physics_first/ring_lag_reference_query.py)
at the repository root in the [replay environment](#clean-replay).
It needs only the standard library and the saved order and mark
information. Use exact integers, decimals or fractions, with
an explicit decimal or fraction for tiny values. Attach a
negative fraction with `=` outside a quoted pair. All lengths
in these commands are µm except map averaging widths in mm.

### Start with a named record

Use `--list` for all 271 names or `--help` for options. Check
the echoed inputs. The 267 inherited records use the R437
allowances. A suffix such as `@1/200` fixes ε₀. Use the
unsuffixed original to change it with `--epsilon`. The added
`B-radius` and `four-radius` already specify ε₀ = 0.015.
Omit `--beta` to see the whole sweep. Supplying a bound adds
assignments at that value without changing the sweep.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --measurement combined --counts lower
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle@1/100 --measurement combined --counts lower --beta 3/200 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --measurement combined --counts lower --beta .015 --support --ids --limit 3
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --calibration
    python -BS -m physics_first.ring_lag_reference_query --scenario B-middle --epsilon .01 --calibration --beta .015 --edges .2 .1 --support

1. Each answer has **Fixed endpoints** and **Same scale**
   blocks. `--paths` adds the signed corrections with a
   physical tuple exclusive to that block before the target.
   It gives the full u union and the first β admitting a
   difference. For the answer at one β restrict that union
   to [−β,β]. This option is intended for short histories.
2. Read the motion limit and contact first. A singleton
   formula applies only at that point. A named transition
   is one way to reach or approach the limit. At a specified
   β the smallest feasible cap, sharp bound on every fit
   and examples at both ends describe the calibration alone.
3. Each assignment shows w,a₊,a₋ and z,r₊,r₋ together with
   signed u, step magnitudes x+,x−, absolute mismatch and
   signed reading residuals. **Keeping w fixed** gives the
   full correction window for the displayed indicated path.
   Its least β may differ from the earliest possible match.
   On one scale changing u while holding w fixed also moves z.
4. Check the history and target entries before the first
   matches. `>` excludes contact. Read triples in the order
   **number of matching orders / disjoint in the union /
   most disjoint at one setting**. The least choice covers
   all settings. Local costs give the possibilities at a
   particular setting. `fail` allows a four-count match.
5. The saved verdict distinguishes an impossible history,
   an impossible target, a missing signed link, separation
   and matching at some or all settings. Full-list and maximum
   tile numbers follow count order. A dash means none. Joint
   tile numbers test all four columns together.
6. At one β inspect every reachable tile. A physical setting
   can fail the target. The example is one band and calibration
   in that tile. **Possible u in this tile** allows any band
   there. It may be wider than the interval for the displayed
   example.
7. `--support` at a given β gives both physical and indicated
   marginal ranges for the history or each tile. For a target
   selection with candidate orders it also gives the physical
   ranges conditional on each geometry matching the saved
   column. Independent choices from these ranges can conflict.

### Which saved record?

Defaults select pairs, positions alone, hidden horizontal
alignment, all maps, two counts and up to one detailed match
per tile. Use `--measurement combined` for both signed changes
in circulation, `--problem original` for an identified original
and `--horizontal known` for known alignment. Use `--map` with
its width or `--order` for a restricted selection. `--ids` lists
every matching saved order. `--limit 0` suppresses the detailed
examples of matching tracings. Display limits do not affect
the decision.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --measurement combined --map narrow 0 --counts none --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario A-pin --measurement combined --map narrow .5 --order 19375 --counts lower --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --measurement combined --order 13285 --counts none --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --measurement combined --order 16435 --counts none --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --measurement combined --order 22 --beta 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --measurement combined --map upper 0 --beta 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared-line --measurement combined --map upper 0 --beta .01
    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --measurement combined --problem original --horizontal known --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario B-pin --problem original --beta 0
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts --problem original --counts all --beta .02 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario fixed-22 --order 22 --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario fixed-1893 --order 1893 --beta 0 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario different-maxima --counts all --beta .4 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario different-lists --counts all --beta .4 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario same-maxima --counts lower --beta .4 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario four-margin --counts all --beta .02 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario four-repeated --counts all --beta .02 --ids
    python -BS -m physics_first.ring_lag_reference_query --scenario four-counts-up@1/100 --counts all --beta .02 --ids

### Supply the observations directly

For a named case use `--zeros` and a quoted sequence to replace
the full list of indications. Use `?` for any missing entry.
`--unread` removes all indications. `--rho` and `--mismatch`
override the named values. Fix m and p with `--edges`.
`--calibration` omits the target and selection.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --zeros "0 ?" --beta .02 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --unread --beta .02 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared --rho .03 --mismatch .025 --epsilon .01 --beta .02 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-relaxed --beta .04 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-repeat --epsilon .01 --beta .01 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-reversed --epsilon .01 --beta .01 --measurement combined --support

For a custom history give `--mismatch` and `--rho`. Supply
one quoted `--pair` per occurrence in order, with these fields.

    l k forward ℓ₊ η₊ backward ℓ₋ η₋ A B C E

Use P,N,U for step directions. A,B are the limits on a₊,
C,E those on a₋. Omitting all four uses [−3h,4h] and
[−4h,3h], enough for every allowed w and step. **Named
records keep their actual intervals**, including the
finite windows in the inherited case called `unrestricted`.
Supply any zero indications as above. For a target use
`--a` and `--b` or a single `--exact` for s, `--bound` for ν,
`--direction` with `positive`, `negative` or `unresolved`,
`--reading` for ℓ and `--radius` for its circular error η.
The physical radius of the zero is `--rho`.

    python -BS -m physics_first.ring_lag_reference_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --zeros "0 0" --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --beta .015 --support
    python -BS -m physics_first.ring_lag_reference_query --pair "0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07" --pair "0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19" --mismatch 0 --rho .02 --zeros ".02 0" --a -.001 --b .001 --bound .2 --direction unresolved --reading .35 --radius .25 --measurement combined --counts lower --epsilon .01 --beta .005 --support --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --mismatch 0 --rho 0 --exact .35 --bound .2 --direction unresolved --reading .075 --radius .0755 --beta 0 --counts none
    python -BS -m physics_first.ring_lag_reference_query --pair "0 0 U 0 0 U 0 0 -.4 -.4 -.4 -.4" --pair "0 0 U 0 0 U 0 0 .4 .4 .4 .4" --zeros ".4 -.4" --mismatch .4 --rho .4 --calibration --epsilon .8 --beta 0 --support
    python -BS -m physics_first.ring_lag_reference_query --pair ".15 .25 P .175 .025 N -.2 .05" --mismatch 0 --rho .02 --epsilon 0 --calibration --beta .04 --support

### Controls and boundaries

The examples include no checks, a pinned zero, repeated
occurrences, incompatible observations and a disconnected
middle. At a forward half step the wrapped offset is negative.
The last two commands impose the same exact band and compare
contact with a tiny positive allowance.

    python -BS -m physics_first.ring_lag_reference_query --scenario empty --beta 0 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario empty --beta .8 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario pinned-zero --beta 0 --measurement combined --support
    python -BS -m physics_first.ring_lag_reference_query --scenario A-stages --beta .08 --measurement combined --counts all --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-once --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario B-twice --epsilon .01 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario conflict --beta .04 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario conflict-equal --beta .04 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario wrong-reading --beta .8 --measurement combined
    python -BS -m physics_first.ring_lag_reference_query --scenario common-band --epsilon .005 --beta .015 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario partial-band --beta 0 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario split-middle --epsilon .15 --beta 0 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario split-repeat --epsilon .15 --beta .05 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario missing-edge --beta 0 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario unrestricted --beta .8 --calibration --support
    python -BS -m physics_first.ring_lag_reference_query --scenario zero --beta 0 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario near-zero --beta .01 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario zero-resolved --beta 0 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario at-radius-limit --beta .4 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario outside-limit --beta .8 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario forward-half --beta .4 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario backward-half --beta .4 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario half-unresolved --beta .4 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario half-impossible --beta .4 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario half-or-ordinary --beta .4 --support
    python -BS -m physics_first.ring_lag_reference_query --scenario half-open --edges 0 0 --beta 0
    python -BS -m physics_first.ring_lag_reference_query --scenario half-open --edges 0 0 --beta .000000000000000001

## Independent checks

The [independent calculation](../../../tests/ring_lag_reference_oracle.py)
uses signed shortest paths directly from the raw observations.
It keeps the correction and all step magnitudes in the graph.
It reads no projected local intervals, band rows, target
tiles or motion lines from the solver when forming its answers.

### A signed graph on the raw data

For each combination of circular components use both signs
of each coordinate, with v₋ᵢ = −vᵢ and v₀ = 0. Use indices
1,2,3 for m,p,u, then one w per occurrence, then all the x,y.
An empty history has a harmless unused position. A bound
vⱼ−vᵢ ≤ a gives arcs i → j and −j → −i of length a. Mark
both for strict inequality. Represent a sum by subtracting
a negative vertex. Include the brackets, direction and
circular components, mismatch, raw intervals on x+w and
w−y, edges and |u| ≤ 2ρ. Use the radius and measurement
rows from [one occurrence](#one-occurrence) with both signs.

A path bounds the difference between its final and initial
values. Add lengths and keep strictness if any arc is strict.
At equal length use the strict walk. A negative cycle or a
strict cycle of length zero rules out the branch. Conversely
in their absence every simple cycle with a strict arc has
positive slack. There are finitely many, so shortening all
strict arcs by some sufficiently small positive amount leaves
no negative cycle. Shortest distances from a new source with
zero arcs to all vertices supply feasible potentials f.
Reflection supplies −f(−i). Averaging gives opposite signed
values and v₀ = 0, meeting all original strict bounds.

The closure uses exact integers. On a common denominator
encode a length by twice its scaled value, subtracting one
for strictness. Add one back when adding two odd lengths.
Reject branches with a negative encoded diagonal. Write
N(i,j) for the **negative** shortest length from i to −j,
with its strict flag. Then vᵢ+vⱼ ≥ N(i,j), strictly for a
marked shortest path. The stronger lower bound wins, with
strictness stronger at equal value.

### Bands, corrections and absolute positions

Insert external bounds vᵢ ≤ aᵢ. Each gives 0 → i and
−i → 0. Use entries for +u and −u with a = β, and include
the dummy bound v₀ ≤ 0. To restrict the band add both signs
of its sides with their true contact. For **every** pair of
entries including repetitions require

    N(i,j) ≤ aᵢ+aⱼ.

Use strictness if the path or either entry is strict. Every
new simple cycle goes through 0 and has at most one new arc
on each side. The dummy covers a missing new arc. Every
violated pair gives a forbidden walk and hence a forbidden
simple cycle. Thus these tests suffice. With β free they
give the earliest feasible budget. With both m,p pinned
they give all the m,p,β inequalities. Alternatively leave
only the original |u| ≤ 2ρ and pin m,p,u to recover the
entire m,p,u projection.

At a feasible budget and band rectangle, including all
applicable external entries, put

    V(i) = maxₖ (N(i,k) − aₖ)
    N′(i,j) = max(N(i,j), V(i)+V(j)).

A shortest path either avoids new arcs or splits at 0.
The latter case gives the second expression by reflection.
Carry all strict flags through ties. The lower bound for a
single signed coordinate is max(N(i,i)/2,V(i)). Test the
opposite sign for its upper end. This gives u and all the w.
For w+u use the sum of two signed vertices. Its lower end is

    max(N′(i,j), (N′(i,i)+N′(j,j))/2).

Indeed demanding vᵢ+vⱼ ≤ q adds two reflected arcs. A
simple cycle using one forces q ≥ N′(i,j). A cycle with
both forces 2q ≥ N′(i,i)+N′(j,j). Apply strictness from
the return paths. Test the two negatives to get the upper
end. This verifies physical positions without combining
unrelated marginal witnesses.

The [archive tests](../../../tests/test_ring_lag_reference_archive.py)
compare the projected unions in both directions. To find
an uncovered point retain earlier rows of an alternative
and negate its first failed row, reversing contact. Test
the new rows by signed closure. Thus equality includes
boundary pieces. Exact equality at β = 0 applies to the
**sets** even if eliminating variables first leaves
different redundant inequalities. The builder also pins
u = 0 in the local rows and checks equality there.

### Direct check at fixed edges

At given m,p obtain the x and y intervals by checking
each raw reading directly at exact contacts and in the
open gaps. For each combination X,Y let X′ be X clipped
by Y widened by κ, and Y′ be Y clipped by X widened by κ.
Reject empty results. With the endpoint intervals [A,B]
and [C,E], the w range is the intersection

    [A,B] − X′
    [C,E] + Y′
    [(A+C−κ)/2, (B+E+κ)/2].

Here interval subtraction uses opposite ends and propagates
contact. To see sufficiency intersect X with [A−w,B−w]
and Y with [w−E,w−C]. Both must be nonempty. The lower
end of either must fit below the upper end of the other
plus κ, keeping strictness. Expanding the maxima and minima
gives exactly the three tests and the X,Y compatibility
above.

For fixed endpoints clip the result by the physical radius
and translate each measured interval into a set of u via
the reading. For one scale clip it by the reading if present
and reflect every interval in the radius test to get its
permitted u. Intersect across occurrences. Compare with
the graph at all saved example bands and the nine points
of {0,h/2,h}² for every record. At a supplied physical path,
the same calculation uses w = z or w = z−u before testing
each occurrence. This checks corrections even when c is missing.

### Independent check of whole path differences

The [second path calculation](../../../tests/ring_lag_reference_inclusion.py)
starts from each closed graph. Project onto all w by pinning
both signs of each vertex in the pair tests. These constraints
include the effect of the original radius and readings for
**some** correction. Reattach the physical radius and reading
inequalities at the specified u. This is exact because the
remaining raw checks and band depend only on w. A witness
for their feasibility with some correction can use any
other correction satisfying these reattached rows at that w.

For the archived same-scale branches check on each use that
every sum of two distinct, like-signed w follows from the
individual bounds, including strictness. Then all remaining
two-position constraints are differences unchanged by
w = z−u. Single-position rows transform into signed graph
rows. For fixed endpoints sums already apply directly to z.
On each side subtract the other using signed closure. Remove
implied rows, skip disjoint alternatives and branch over
violations of the shortest remaining list of constraints.
The branches can overlap. Project each surviving piece
onto u by its reflected distances and merge. Compare every
component with [exclusive.csv](exclusive.csv).

The redundancy test is specific to this proof. The general
calculation preserves sums. A [test](../../../tests/test_ring_lag_reference.py)
removes the readings from the inherited `unrestricted`
history at κ = 0 and ρ = h. With both physical zeros at
0.4 and u = −0.2, both indicated values on one scale would
be 0.6. The finite endpoint intervals then make the first
magnitude at least 0.2 and the second at most 0.2. They
need strict order. Moving u just above −0.2 restores a
solution. Discarding the constraint on their sum can miss
this contact.

### A signed change and its contact

For consecutive w vertices i,j require vⱼ−vᵢ ≥ q.
The extra arcs j → i and −i → −j of length −q give

    q  ≤ −N′(i,−j)
    2q ≤ −N′(i,i) − N′(−j,−j).

As in the sum test, one or both arcs can occur in a new
simple cycle. Carry strictness from the return paths.
Exchange i,j for the opposite direction. Each branch is
convex. Merge the resulting signed intervals across branches.

On a proposed [profile piece](profiles.csv) each graph
inequality is affine in β. Intersect the piece with each
branch domain and ask whether a signed change can exceed
the proposed line anywhere. For an excluded upper limit
also rule out equality. Conversely the named transition
and sign must supply the entire interval, allowing different
branches to cover different parts. For an excluded end
close only the final change inequalities in this last test,
preserving branch entry requirements. In a feasible branch
one can approach its bound. Test joins and coverage of the
full domain separately. This [proof](../../../tests/ring_lag_readings_oracle.py)
does not rely on the intersections used to build the curve.

For the smallest feasible change cap at a given β use
[walks with counted transition arcs](../r435/REPLAY.md#paths-with-a-known-number-of-transitions).
After closing the graph with the budget retain the signed w
vertices. Allow the full indicated width implied by |w| ≤ 3ρ
at origin zero. For n occurrences a simple cycle can use
at most 2n transition arcs. This gives the independent cap
threshold and inclusion. Validate each actual small and
large fit against **both** endpoint scales and all readings.

### Check the complete saved answers

Use [absolute mark cells](../../../tests/ring_lag_mismatch_oracle.py)
from both explanations. Refine the two edge axes at the
absolute mark changes and tile boundaries, retaining
singletons and open intervals. Require constant target
feasibility and all four match lists throughout each
production tile. Intersect the absolute cells with the
raw graph to obtain the earliest β for each outcome.
Check all entries and intervening intervals. Check each
fixed-reference result against the previous shared model
including the original continuum tables.

Recheck all 31,230 order identities, same-map exclusions,
reversals, signed products, links and numerical assignments.
Reconstruct the absolute starting and ending marks, four
movements and every reference count used. Verify each true
offset against the reading, direction and same band, and
check the horizontal relation. Recover the residuals.

Use the [matching and cover checks](../r435/REPLAY.md#absolute-marks-and-disjoint-comparisons)
for 3,344 certificates over 38 groups and 88 selections,
and the earlier 8,976 minima. Matching vertices include
the map identity. Check the cover against every edge,
and its size against the matching. Test the union lists,
local lists, maxima and tile references, both joint claims
and the robust and local costs in all four columns.

The [reader checks](../../../tests/ring_lag_reference_reader.py)
parse the answers as printed. The [command checker](../../../tests/check_ring_lag_reference_examples.py)
also reads each original argument list independently.
Recompute the conclusions, correction intervals, both
coordinate projections, step directions, signed changes,
residuals, assignments and the absolute marks of displayed
orders. Require the parser to consume every line.

### Extended checks

The [extended program](../../../tests/check_ring_lag_reference.py)
divides the work into 146 parts in eight groups. Each runs
separately. The [verification record](resources.txt) gives
the counters, times, maxima and exit status.

| Group | Parts | Coverage |
|---|---:|---|
| `lattice` | 6 | 14³ ordered triples × 9 edge pairs × 3 mismatch caps × 2 references, with 17 β values per case. Compare the first feasible bound, movement caps and contact against direct enumeration. |
| `ranks` | 16 | 10,804 weak orderings of bracket and circular contacts with varied raw intervals, 9 direction pairs, 3 caps and both references. One indicated position is pinned. |
| `history` | 8 | Every unordered pair with repetition of 84 observations × 3 caps. Compare entire joint unions and upper curves, reversal and assignments. |
| `cross` | 16 | 271 histories × 231 previous targets. Independently verify thresholds, marks, union lists and reachable settings. |
| `spacings` | 16 | 4,096 varied histories with supplied physical paths, missing and displaced readings, repeated observations, sharp upper and lower bounds, whole reversal and interior swaps. |
| `origins` | 4 | Translate every record by 7/13, −19/3, h+10⁻¹⁸ and −10⁻¹⁸. Check complete decision schedules, upper curves, exclusive corrections, translated coordinates and witnesses. |
| `marks` | 40 | 5,937,400 absolute mark decisions. Check each setting, realize nonzero translations where available on the chosen path, verify every extra match at an actual band and check both true offsets. |
| `reader` | 40 | 88 selections × 4 count choices for each record. Check all β probes overall, one probe per map and choice, the full schedules, and every calibration-only probe. |

The lattice uses ρ = h/2 and fixed m,p in {0,h/2,h}.
The mismatch caps are 0,h/2,h. The allowances cycle through
0,0.05,0.4 by the indices of the triple. It includes missing
and displaced readings, positions outside ±h, repeats and
a contradictory observation. Reversing a triple preserves
its first entry and sharp upper limit. Reordering checks
with their readings preserves the first entry. The upper
limit can change.

The rank check uses the pinned w = 0 to give an independent
one-interval calculation for the other observation. Center
the second pair before projecting its raw windows, then undo
that translation. For one scale the reading at the pinned
check, if present, must already fit. Its physical radius
and that of the other check then require |w| ≤ 2h and
|w| ≤ h+β for the other w. With fixed endpoints intersect
the other position with ±h and apply the spread test when
both readings are present, along with each available
magnitude condition. The largest possible change from
the pin is the largest absolute endpoint, tracking contact.

For the varied histories compare the exact ranges of
permitted corrections for a proposed physical path at a
given band. Where a witness exists, require the recovered
path to equal the proposed one at every occurrence. For
histories with at least four checks also exchange checks
2 and 3 **with their readings**. Every band and decision
interval must be preserved, since no external change cap
links the checks. Compare the sharp motion bound and
attainment again using the independent graph.

Swapping checks 2 and 3 with their readings preserved the
decision intervals in all 1,771 eligible varied histories.
At the bound tested in each case the upper value or its contact
changed 932 times with fixed endpoints and 692 times on one
scale. The same checks in a different order can give the
same count decision and a different limit on motion.

Of 5,937,400 absolute mark decisions, 3,132,458 had a match
and 2,804,942 did not. The check reconstructed 50,550 extra
matches that required leaving the supplied setting. Each
used one actual band and calibration. No inference about
frequency in an experiment follows from these counts.

For the reader this gives 140,224 target queries and 1,672
calibration-only reports. The printed answers include
2,450,719 endpoint pairs. The checks distinguish the
indicated and physical positions of each endpoint and
keep the signed change between consecutive checks.

### Why the triple enumeration is exact

Use a tick of 1/160 µm for this control only. Raw positions
are fixed, m,p known, and every end of an allowed w interval
is an integral tick. The raw tick values and mismatch caps
in this check make the division by two exact in ticks.
Reading centers, errors, the radius and the 17 tested β
values are also integral ticks.

Take one interval per check. For fixed endpoints the
remaining system contains differences among 0,u,w₁,w₂,w₃.
For one scale use 0,−u,w₁,w₂,w₃ so the radius is also a
difference. A simple cycle has at most five arcs. Every
feasible cycle involving a strict inequality has at least
one tick of slack. Tightening every strict inequality by
one sixth of a tick therefore preserves feasibility.
The resulting shortest-path potentials can be placed on
the sixth-tick grid. This remains true after requiring a
closed integral bound on a difference.

The original sharp ends are integral ticks by shortest
paths. An attained end survives tightening at its exact
value by the extra-bound argument. For an open end each
simple path has at most four arcs, so tightening shortens
it by less than a tick. Thus an excluded upper limit is
the next integral tick above the enumerated maximum.
For the first feasible correction magnitude use the
preceding integral tick below the enumerated minimum.
Take the better sign and all choices of intervals. This
proves the enumeration for this particular check. The
main calculation and graph proof have no tick restriction.

## Reading the tables

There are **27 CSV files with 262,226 data rows**. Calibration
lengths and shifts are exact fractions of a µm. In an interval,
`left` and `right` equal to 1 include the respective ends.
`>=` includes a first possible bound and `>` excludes it.
`never` means no entry anywhere in the domain. `no link` means
the selected comparison lacks an eligible signed link. A blank
numeric field never implies zero.

| Starting point | Rows | What to read |
|---|---:|---|
| [cases](cases.csv) | 271 | Target, number of checks, κ, ρ, source, fixed ε₀ and flag for the four additional controls |
| [steps](steps.csv) | 660 | In order, the bracket, directions, circular fields, both indicated intervals and c when supplied |
| [windows](windows.csv) | 2,020 | Bracket and circular components before applying positions and directions. `common` is the magnitude overlap. |
| [scopes](scopes.csv) | 88 | Two problems, ten maps plus overall, two measurements and two horizontal rules. Eligibility precedes position filtering. |

Use `scenario` for the record and `mode` for the reference,
`fixed` or `scale`. Here `pair` indexes a calibration occurrence.
Tracing pairs have their own order IDs.

| Throughout the sweep | Rows | What to read |
|---|---:|---|
| [constraints](constraints.csv) | 5,582 | Coefficients of m,p,β. Sum their products and require ≤ `bound`, strictly < when `strict` is 1. Intersect within each component and take the union over components. |
| [joint](joint.csv) | 6,624 | Same convention with m,p,u at β = 2ρ. At a smaller β intersect with −β ≤ u ≤ β. |
| [exclusive](exclusive.csv) | 434 | Signed u with some physical tuple possible only under this reference before the target. Missing rows mean the set is empty. |
| [profiles](profiles.csv) | 522 | Sharp upper D = `base` + `rate` × β on the stated domain. `attained` refers to the motion limit, independently of the endpoints of the β interval. |
| [tiles](tiles.csv) | 1,106 | Rectangles in m,p, entry in each reference, target feasibility, four geometry lists and costs |
| [orders](orders.csv) | 3,794 | Match thresholds by geometry, IDs and signed links in corresponding order. Filter by scope. |
| [onsets](onsets.csv) | 47,696 | First history, target and match in each column by scenario, reference and scope |
| [ranges](ranges.csv) | 663 | β intervals with constant reachable tiles, state, union lists and costs. `joint` identifies a tile attaining the unfiltered lists. |
| [by_map](by_map.csv) | 45,760 | All 520 feasible-target intervals in each of the 88 selections |
| [comparison](comparison.csv) | 1,151 | Common subdivision with contacts, path differences, motion comparison, extra tiles, equality of unions, costs and references to the two intervals and profiles |

In `comparison`, the `exclusive` column names each side with
extra physical tuples at the given β. In the `motion` column,
`neither` and `only fixed` refer to history feasibility.
`same` requires equal upper ends and attainment. A side marked
`higher` has a larger upper value, and one marked `contact`
alone attains a shared value. `same_union` compares the matching
geometry lists including whether a target exists. The `hidden`
and `known` columns use positions alone. `signed` adds both
circulation changes.

Join `by_map` by scenario, mode, interval and scope. Read
four-element vectors in order 0,1,2,4. The `groups` point to
[R432 certificates](../r432/groups.csv) for the union lists.
`orders` and `disjoint` count matches and disjoint matches
in those unions. `attainable` counts the most disjoint
matches at one setting. `full_tiles` gives a tile attaining
each entire list or 0 if none. `best_tiles` gives one for
each local maximum. On an eligible row a blank `joint_lists`
or `joint_maxima` means no single tile realizes all four
corresponding results. For local certificates use that
tile's geometry lists and the same scope. Compare the
overall `least` with the possible `local_costs`.

| Motion before the target | Rows | What to read |
|---|---:|---|
| [motion](motion.csv) | 3,344 | β, smallest possible cap, upper limit, attainment, transition and sign |
| [fits](fits.csv) | 5,866 | Small and large examples for 2,933 feasible probes with band, u, actual D and correction window |
| [extremes](extremes.csv) | 16,238 | Each step of these examples on both scales, signed change, correction and residual |
| [changes](changes.csv) | 5,274 | Connected parts of the signed difference range for each transition |

Join by scenario, sample and mode, adding `end` for the
two examples. For transition i, sign +1 means zᵢ₊₁−zᵢ
and −1 the reverse. Both 0 mean no transition. An impossible
history has no upper bound reported. In `fits` and `pieces`,
`largest` is D of the example, `u_lo` and `u_hi` bound the
full window with w fixed, and `need` gives its least β.

| At a specified β | Rows | What to read |
|---|---:|---|
| [summary](summary.csv) | 3,344 | Both references at 1,672 sample bounds including every cut point and every intervening midpoint |
| [bands](bands.csv) | 3,053 | Band regions. Each populated field gives an upper bound on the named expression. |
| [corrections](corrections.csv) | 9,574 | Possible u before the target (tile 0) and in each reachable tile before choosing an example band |
| [pieces](pieces.csv) | 6,585 | One calibration per reachable tile including m,p,u,D, correction window and target feasibility |
| [assignments](assignments.csv) | 15,709 | Physical and indicated endpoints and zeros, steps, mismatch, wrapped offsets, circular errors, signed change, correction and residual |
| [positions](positions.csv) | 48,064 | Individual projections in z and w for the history (tile 0) and each reachable tile |
| [offsets](offsets.csv) | 6,524 | True target offset intervals at each example band |
| [results](results.csv) | 21,576 | Four choices at each feasible target setting. Geometry and witness IDs correspond in order. |
| [witnesses](witnesses.csv) | 704 | Distinct records with shifts, phases, true offsets, marks, starting heights, movements and counts for both explanations. `delta` is the 0.8 µm pitch. |

Join by scenario, sample, mode and tile where applicable.
Use `pair` within a path and `part` for intervals of a
projection. The first change is blank. On an unread check
the residual is blank but u still applies. An empty geometry
list in `results` means a possible target with no match in
that column.

For [the figure](lag_reference.png) take `B-shared@1/200`
sample 5 and `B-radius` sample 3. Scope 43 selects both
signed changes and hidden alignment. The first uses fixed
interval 2 and scale interval 1. The second uses fixed
interval 1 and scale interval 2. Their attainable counts
in interval 2 are 3,3,3,0. In interval 1 they are 3,0,0,0.
In tile 4 the `two` results point to witnesses 157 and
173 for geometry 1425 respectively. These are examples
within the same tiles. The [plot](../../../physics_first/plot_ring_lag_reference.py)
checks the simpler boundary assignments illustrated above
directly against the observations and tables.

## What is hardest to do in water?

**Producing the flow.** Can a series of launches reproduce
gap, tilt, circulation and core profiles together at the
same age? In the [9 mm model](../OVERVIEW.md#how-far-are-we-from-doing-this-in-water)
the partner reduces spreading by about 8.28 mm²/s while
enclosed area still grows by about 0.50 mm²/s. This comparison
of interpretations adds no evidence on launch scatter or
subsequent motion.

**Measuring it.** Can a reference visible through the filled
tank distinguish a scale displacement from real motion
against an independent reference? On one scale a common
translation disappears from the observed step. The physical
window can still decide whether that step fits. Two references
can agree on **every** possible physical path and still
disagree about the counts. Measuring only a bound on how
much the zero moved would leave that distinction unresolved.

1. Preserve the source of the two endpoints at every check,
   including unread checks. Keep the zero indications,
   separate source of the allowed physical interval, raw
   positions and intervals, times, order, repeats, step
   brackets, directions, circular readings and uncertainties.
   Check which observations actually share a correction.
2. A return to the starting position and even a constant
   feasible sequence give no guarantee of stability. Preserve
   signs and check approach effects and drift separately.
   No bound on what happened between observations follows.
3. Keep the phase and direction references fixed for this
   test. Check horizontal alignment and independent redrawing
   separately. A simultaneous reading against a truly
   independent reference could help locate the physical
   zero. Which check would be most informative remains open.

Stop at the endpoint comparison. No new sample, release,
design, placement search, retuning, additional velocity
error, noise simulation, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware,
FEM or historical allocation. No measured accuracy, drift
rate, probability or equipment tolerance. Preserve the
[R291 limits](../r291/PROTOCOL.md), [deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops. See the
[next task](../../../SESSION_HANDOFF.md#next-task).

## Clean replay

Before new science verify 51,322 earlier entries and the
29 separate R374 interruption hashes against disk, Git and
a fresh export of the published start. Reproduce [R437](../r437/REPLAY.md#clean-replay)
including all 25 phases, 111 extended parts and 151 reader
commands with the printed-answer checks. Bind the [plan](PLAN.md)
and [inputs](inputs.sha256) before the comparison. The
[verification record](resources.txt) distinguishes incomplete
R437 callers from the complete replay.

For R438 use a fresh local disk export of the result.
Start each command from its repository root. The [driver](replay.sh)
sources the [common definitions](../r387/phases.sh). Use
the versions in [resources.txt](resources.txt). Point
WATER_PYTHON at the numerical Python, WATER_SCIPY_PATH at
the SciPy installation and WATER_PLOT_PYTHON at the plotting
Python. Plotting uses Agg with PYTHONPATH unset. Set TMPDIR
to a private disk directory. In Bash prepare the environment
for each caller.

    export PATH="${WATER_PYTHON%/*}:$PATH"
    export PYTHONPATH="$WATER_SCIPY_PATH" LC_ALL=C PYTHONDONTWRITEBYTECODE=1
    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
    export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
    export MPLBACKEND=Agg MPLCONFIGDIR="$TMPDIR/mpl"
    ulimit -v 1572864

Use the commands below **separately in order**. Use one
numerical thread, 1,536 MiB address space and 420 s for
each command and phase. Retain local raw logs, UTC times,
elapsed clocks, peak memory and exit status. Preserve and
verify each result before starting the next caller. Every
phase uses a fresh folder and checks hashes before and
after. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional. If an outer caller stops, check the
timeout and worker too. Preserve the partial record. Verify
process state, limits, bindings and prior results before
considering any new ordinary call. These instructions confer
no permission to repeat a one-use allocation.

### The 28 phases

    timeout 420 bash docs/physics-first/r438/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r438/replay.sh bias_prerequisites
    timeout 420 bash docs/physics-first/r438/replay.sh maps
    timeout 420 bash docs/physics-first/r438/replay.sh traces
    timeout 420 bash docs/physics-first/r438/replay.sh comparisons
    timeout 420 bash docs/physics-first/r438/replay.sh response
    timeout 420 bash docs/physics-first/r438/replay.sh rounding
    timeout 420 bash docs/physics-first/r438/replay.sh recording
    timeout 420 bash docs/physics-first/r438/replay.sh starts
    timeout 420 bash docs/physics-first/r438/replay.sh intervals
    timeout 420 bash docs/physics-first/r438/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r438/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r438/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r438/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r438/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r438/replay.sh lag_band
    timeout 420 bash docs/physics-first/r438/replay.sh lag_report
    timeout 420 bash docs/physics-first/r438/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r438/replay.sh lag_steps
    timeout 420 bash docs/physics-first/r438/replay.sh lag_mismatch
    timeout 420 bash docs/physics-first/r438/replay.sh lag_zero
    timeout 420 bash docs/physics-first/r438/replay.sh lag_sequence
    timeout 420 bash docs/physics-first/r438/replay.sh lag_readings
    timeout 420 bash docs/physics-first/r438/replay.sh lag_bias
    timeout 420 bash docs/physics-first/r438/replay.sh lag_reference
    timeout 420 bash docs/physics-first/r438/replay.sh tests
    timeout 420 bash docs/physics-first/r438/replay.sh bias_tests
    timeout 420 bash docs/physics-first/r438/replay.sh reference_tests

Expect 2,862 and 131 prerequisite tests, then all 659 earlier
products including the 26 R437 tables and figure. In `maps`
also require the seven R375 and six R376 direct tables.
In `response` require 18,924 exact primal and dual R405
optima including 11,528 interior h. The `lag_bias` phase
reconstructs R437 and compares every field before reopening
the verified inputs. The `lag_reference` phase produces
the 27 R438 tables and figure, for 687 products in all.
Require byte equality for every product. The last three
phases repeat the 2,993 prerequisites and add 146 tests
for 3,139 targeted tests. The split releases process caches
between groups.

### The 146 extended parts

Use the same limits and separate callers. Preserve assertions
in the numerical Python. Sum the printed dictionaries by
group and compare the totals with [the record](resources.txt).
See [the extended checks](#extended-checks) for coverage.

    timeout 420 python -BS -m tests.check_ring_lag_reference lattice0
    timeout 420 python -BS -m tests.check_ring_lag_reference lattice1
    timeout 420 python -BS -m tests.check_ring_lag_reference lattice2
    timeout 420 python -BS -m tests.check_ring_lag_reference lattice3
    timeout 420 python -BS -m tests.check_ring_lag_reference lattice4
    timeout 420 python -BS -m tests.check_ring_lag_reference lattice5
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks0
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks1
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks2
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks3
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks4
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks5
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks6
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks7
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks8
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks9
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks10
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks11
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks12
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks13
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks14
    timeout 420 python -BS -m tests.check_ring_lag_reference ranks15
    timeout 420 python -BS -m tests.check_ring_lag_reference history0
    timeout 420 python -BS -m tests.check_ring_lag_reference history1
    timeout 420 python -BS -m tests.check_ring_lag_reference history2
    timeout 420 python -BS -m tests.check_ring_lag_reference history3
    timeout 420 python -BS -m tests.check_ring_lag_reference history4
    timeout 420 python -BS -m tests.check_ring_lag_reference history5
    timeout 420 python -BS -m tests.check_ring_lag_reference history6
    timeout 420 python -BS -m tests.check_ring_lag_reference history7
    timeout 420 python -BS -m tests.check_ring_lag_reference cross0
    timeout 420 python -BS -m tests.check_ring_lag_reference cross1
    timeout 420 python -BS -m tests.check_ring_lag_reference cross2
    timeout 420 python -BS -m tests.check_ring_lag_reference cross3
    timeout 420 python -BS -m tests.check_ring_lag_reference cross4
    timeout 420 python -BS -m tests.check_ring_lag_reference cross5
    timeout 420 python -BS -m tests.check_ring_lag_reference cross6
    timeout 420 python -BS -m tests.check_ring_lag_reference cross7
    timeout 420 python -BS -m tests.check_ring_lag_reference cross8
    timeout 420 python -BS -m tests.check_ring_lag_reference cross9
    timeout 420 python -BS -m tests.check_ring_lag_reference cross10
    timeout 420 python -BS -m tests.check_ring_lag_reference cross11
    timeout 420 python -BS -m tests.check_ring_lag_reference cross12
    timeout 420 python -BS -m tests.check_ring_lag_reference cross13
    timeout 420 python -BS -m tests.check_ring_lag_reference cross14
    timeout 420 python -BS -m tests.check_ring_lag_reference cross15
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings0
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings1
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings2
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings3
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings4
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings5
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings6
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings7
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings8
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings9
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings10
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings11
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings12
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings13
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings14
    timeout 420 python -BS -m tests.check_ring_lag_reference spacings15
    timeout 420 python -BS -m tests.check_ring_lag_reference origins0
    timeout 420 python -BS -m tests.check_ring_lag_reference origins1
    timeout 420 python -BS -m tests.check_ring_lag_reference origins2
    timeout 420 python -BS -m tests.check_ring_lag_reference origins3
    timeout 420 python -BS -m tests.check_ring_lag_reference marks0
    timeout 420 python -BS -m tests.check_ring_lag_reference marks1
    timeout 420 python -BS -m tests.check_ring_lag_reference marks2
    timeout 420 python -BS -m tests.check_ring_lag_reference marks3
    timeout 420 python -BS -m tests.check_ring_lag_reference marks4
    timeout 420 python -BS -m tests.check_ring_lag_reference marks5
    timeout 420 python -BS -m tests.check_ring_lag_reference marks6
    timeout 420 python -BS -m tests.check_ring_lag_reference marks7
    timeout 420 python -BS -m tests.check_ring_lag_reference marks8
    timeout 420 python -BS -m tests.check_ring_lag_reference marks9
    timeout 420 python -BS -m tests.check_ring_lag_reference marks10
    timeout 420 python -BS -m tests.check_ring_lag_reference marks11
    timeout 420 python -BS -m tests.check_ring_lag_reference marks12
    timeout 420 python -BS -m tests.check_ring_lag_reference marks13
    timeout 420 python -BS -m tests.check_ring_lag_reference marks14
    timeout 420 python -BS -m tests.check_ring_lag_reference marks15
    timeout 420 python -BS -m tests.check_ring_lag_reference marks16
    timeout 420 python -BS -m tests.check_ring_lag_reference marks17
    timeout 420 python -BS -m tests.check_ring_lag_reference marks18
    timeout 420 python -BS -m tests.check_ring_lag_reference marks19
    timeout 420 python -BS -m tests.check_ring_lag_reference marks20
    timeout 420 python -BS -m tests.check_ring_lag_reference marks21
    timeout 420 python -BS -m tests.check_ring_lag_reference marks22
    timeout 420 python -BS -m tests.check_ring_lag_reference marks23
    timeout 420 python -BS -m tests.check_ring_lag_reference marks24
    timeout 420 python -BS -m tests.check_ring_lag_reference marks25
    timeout 420 python -BS -m tests.check_ring_lag_reference marks26
    timeout 420 python -BS -m tests.check_ring_lag_reference marks27
    timeout 420 python -BS -m tests.check_ring_lag_reference marks28
    timeout 420 python -BS -m tests.check_ring_lag_reference marks29
    timeout 420 python -BS -m tests.check_ring_lag_reference marks30
    timeout 420 python -BS -m tests.check_ring_lag_reference marks31
    timeout 420 python -BS -m tests.check_ring_lag_reference marks32
    timeout 420 python -BS -m tests.check_ring_lag_reference marks33
    timeout 420 python -BS -m tests.check_ring_lag_reference marks34
    timeout 420 python -BS -m tests.check_ring_lag_reference marks35
    timeout 420 python -BS -m tests.check_ring_lag_reference marks36
    timeout 420 python -BS -m tests.check_ring_lag_reference marks37
    timeout 420 python -BS -m tests.check_ring_lag_reference marks38
    timeout 420 python -BS -m tests.check_ring_lag_reference marks39
    timeout 420 python -BS -m tests.check_ring_lag_reference reader0
    timeout 420 python -BS -m tests.check_ring_lag_reference reader1
    timeout 420 python -BS -m tests.check_ring_lag_reference reader2
    timeout 420 python -BS -m tests.check_ring_lag_reference reader3
    timeout 420 python -BS -m tests.check_ring_lag_reference reader4
    timeout 420 python -BS -m tests.check_ring_lag_reference reader5
    timeout 420 python -BS -m tests.check_ring_lag_reference reader6
    timeout 420 python -BS -m tests.check_ring_lag_reference reader7
    timeout 420 python -BS -m tests.check_ring_lag_reference reader8
    timeout 420 python -BS -m tests.check_ring_lag_reference reader9
    timeout 420 python -BS -m tests.check_ring_lag_reference reader10
    timeout 420 python -BS -m tests.check_ring_lag_reference reader11
    timeout 420 python -BS -m tests.check_ring_lag_reference reader12
    timeout 420 python -BS -m tests.check_ring_lag_reference reader13
    timeout 420 python -BS -m tests.check_ring_lag_reference reader14
    timeout 420 python -BS -m tests.check_ring_lag_reference reader15
    timeout 420 python -BS -m tests.check_ring_lag_reference reader16
    timeout 420 python -BS -m tests.check_ring_lag_reference reader17
    timeout 420 python -BS -m tests.check_ring_lag_reference reader18
    timeout 420 python -BS -m tests.check_ring_lag_reference reader19
    timeout 420 python -BS -m tests.check_ring_lag_reference reader20
    timeout 420 python -BS -m tests.check_ring_lag_reference reader21
    timeout 420 python -BS -m tests.check_ring_lag_reference reader22
    timeout 420 python -BS -m tests.check_ring_lag_reference reader23
    timeout 420 python -BS -m tests.check_ring_lag_reference reader24
    timeout 420 python -BS -m tests.check_ring_lag_reference reader25
    timeout 420 python -BS -m tests.check_ring_lag_reference reader26
    timeout 420 python -BS -m tests.check_ring_lag_reference reader27
    timeout 420 python -BS -m tests.check_ring_lag_reference reader28
    timeout 420 python -BS -m tests.check_ring_lag_reference reader29
    timeout 420 python -BS -m tests.check_ring_lag_reference reader30
    timeout 420 python -BS -m tests.check_ring_lag_reference reader31
    timeout 420 python -BS -m tests.check_ring_lag_reference reader32
    timeout 420 python -BS -m tests.check_ring_lag_reference reader33
    timeout 420 python -BS -m tests.check_ring_lag_reference reader34
    timeout 420 python -BS -m tests.check_ring_lag_reference reader35
    timeout 420 python -BS -m tests.check_ring_lag_reference reader36
    timeout 420 python -BS -m tests.check_ring_lag_reference reader37
    timeout 420 python -BS -m tests.check_ring_lag_reference reader38
    timeout 420 python -BS -m tests.check_ring_lag_reference reader39

### The 175 printed answers

Finally run all 175 [reader commands](#reader) in order
throughout this guide, beginning with [the 1.2 µm control](#controls-and-implications).
On Linux the following command runs each sequentially in a
fresh process and verifies every answer. Supply a new folder
on disk. Keep the same limits on the outer call too.

    timeout 420 python -BS -m tests.check_ring_lag_reference_examples --capture "$TMPDIR/reader438"

The [checker](../../../tests/check_ring_lag_reference_examples.py)
saves each output, error stream, timing, command and UTC
metadata. Omit `--capture` to verify existing files `001`
through `175`. Compare the two SHA-256 values with
[resources.txt](resources.txt). The first digest concatenates
standard outputs in order. For the second, prepend to each
output a dollar sign, one space, the command exactly as
printed without indentation and LF in UTF-8. Include each
command once even when also shown in the [report](../RING_LAG_REFERENCE.md).
