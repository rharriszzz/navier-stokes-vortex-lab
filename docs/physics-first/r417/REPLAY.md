# Unequal shifts on the two sides

[Report](../RING_UNEQUAL.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_unequal_check.py) · [Checks](resources.txt)

## A single observation

[Recover](../../../physics_first/ring_unequal_inputs.py) the six
R416 tables and [the same groups and controls](../r416/REPLAY.md#what-is-added-to-the-record).
Within one map compare an incompatible pair (a) with a pair
of accurate estimates (b). Keep the four signed movements,
facing x and z then far x and z. Retain the signed starting
counts on both sides, or their difference facing minus far.
Optionally retain **both ordered reference gap counts on
each side**. A warning sees none of the true errors, labels,
actual offsets or hidden shifts. Use one fixed grid within
either explanation, g = 0. Reuse the saved original.

The 146 incompatible and 1,023 accurate pairs give 14,925
within-map comparisons. Compare both orders of b for 29,850
orders, reversing all signed changes together. Against a
known original use only the order starting at 0 for 100
misses and 138 moved passes, 1,380 comparisons. Exclude the
1,831 other pairs, two open readings and ten unchanged
references. “Combined” retains the [common signed numerical
assignments](../r397/REPLAY.md) and requires both changes in
circulation to agree for that comparison. There are 377
eligible links for pairs and 49 against known originals.
No new velocity term enters. A rule handling different
numerical assignments could encounter more conflicts.

Use 0 < δ ≤ 1 µm and nearest marks with ties up. In one
explanation the phase φ of the outline levels is the same
for both sides. At side j the center reference is at −sⱼ
relative to its local zero. With m(z) = floor((z − φ)/δ + ½),
the starting count is m(z) − m(−sⱼ). Read reference gaps
between −1 − sⱼ, −sⱼ and 1 − sⱼ, in µm. The shifts are
unwrapped and fixed across both drawings. Each can differ
from the other within the closed bound |sⱼ| ≤ ρ ≤ δ/2.
“Common” requires the same pair of shifts in both explanations.
“Separate” lets them propose different pairs within the same
bound. Both are existence tests. They do not say that every
pair within a bound would give the indicated result.

## First admissible bounds

The [six geometries](../r416/REPLAY.md#why-the-difference-suffices)
are the only possible movement conflicts in **⅔ < δ < 1**.
There are none at smaller positive spacings, either boundary,
or against an identified original. Write K for the number
of steps separating the two initial height differences with
unshifted references. K = 1 in geometries 177, 481, 1425
and 1577. K = 2 in 22 and 1893. The two possible orderings
of vertical cells are AB and AC as before.

Put w = 1 − δ and L = 3δ − 2, in µm. A finite entry in the
table gives the infimum of ρ. A match requires **strictly
more**. A dash means no match even at half spacing. Results
hold both for retaining the two starts and for retaining
their difference. No further rounding is used.

| Shift pair across explanations | Both gaps per side | K = 1 | K = 2 |
|---|---|---|---|
| Common | No | 0 | — |
| Common | Yes | w if δ > ⅘, otherwise — | — |
| Separate | No | 0 | w |
| Separate | Yes | min(w, L)/2 | min(2w, max(w, L)) if δ ≠ ⅘, otherwise — |

At δ = ⅘ the last expression for K = 2 reaches δ/2, so
no allowed radius exceeds it. The last row changes expression
at δ = ¾, where w = L, and at ⅘, where 2w = L. The next
sections give a finite exact verification for **all** real
spacings and radii in scope, including unattained limits.

## From mark indices to intervals

For the proof normalize distances by δ. Let x = w/δ ∈ (0,½)
and y = ρ/δ ∈ [0,½]. Here x is a spacing parameter. The
horizontal grid offset plays no role in these inequalities.
Choose the outline phase in (−½,½] after normalization. Call
it α for a and β for b. Let t = ½ − x. The three half-open
cells from [R414](../r414/REPLAY.md#three-cells-are-sufficient)
are A = (−t,t], B = (−½,−t] and C = (t,½]. Use α in A and
β in B or C as dictated by the movements. At either side,
write θ for α or β and u for sⱼ/δ. Then

    n = m(0) − m(−sⱼ)
    θ + u − n ∈ (−½,½].

The saved start equals the count relative to the saved
zero plus n. There are only three possible n for A, namely
−1, 0, 1. For B only −1 and 0 are possible, for C only
0 and 1. Within one explanation the two n values differ
by at most one because the two shifts differ by at most
one spacing, including ties.

Write af, ab, bf, bb for n in explanation a then b, facing
then far. Let df, db be the two unshifted differences a
minus b in [the earlier table](../r416/geometry.csv).
The facing difference now is df + af − bf, the far difference
db + ab − bb. Require equality of these two results when
only their difference is saved. Require both zero when
both heights are saved. Reversing both records adds the
same movements to both starting counts in the comparison,
preserving either condition.

If each explanation has equal shifts on the two sides
then af = ab and bf = bb. No solution exists as in R416.
For common shift pairs the order between α and β is fixed.
For AB, each of af − bf and ab − bb is either 0 or 1.
For AC each is −1 or 0. Thus their difference cannot cancel
a two-step deficit. This proves both common K = 2 exclusions
directly.

Each remaining path assigns a target reference cell on each
side, shared by both explanations if recording gaps. If the
gaps are omitted use the full (−½,½] instead. Add n to
the cell endpoints, giving a lifted interval (l,u] for
phase plus normalized shift. [Cases](cases.csv) gives the
32 selections of geometry type, mode, retained information
and gap requirement, with all orders. [Paths](paths.csv)
gives 520 candidate assignments before checking the phases.
The gap letters describe the reference. A hyphen means the
full interval.

## Eliminating shifts and phases

For each explanation i use three intervals Jᵢⱼ = (lᵢⱼ,uᵢⱼ].
Index 0 is the source cell and indices 1 and 2 are the
lifted reference cells. Write e₀ = 0 and e₁ = e₂ = 1.
For an individual target the allowed shift must lie in
the translated interval and in [−y,y]. Thus possible phases
are precisely

    Lᵢ < θᵢ ≤ Uᵢ
    Lᵢ = maxⱼ (lᵢⱼ − eⱼ y)
    Uᵢ = minⱼ (uᵢⱼ + eⱼ y).

With separate shifts it suffices that Lᵢ < Uᵢ for both i.
For common shifts, the two translated target intervals on
side j must also overlap. Equivalently, for j = 1 and 2,

    lₐⱼ − uᵦⱼ < α − β < uₐⱼ − lᵦⱼ.

This test is sufficient. On each side we need the intersection
of three intervals, the two translated targets and [−y,y].
Pairwise intersection gives a common point. If the largest
lower endpoint meets the smallest upper endpoint, their
two contributing intervals must both admit that point.
The strict and weak inequalities above retain that convention.

Let D and E be the largest lower and smallest upper bounds
in the last display. The exact additional requirements are

    D < E,     Lₐ − Uᵦ < E,     D < Uₐ − Lᵦ.

Indeed the phase differences attainable from the two phase
intervals are (Lₐ − Uᵦ, Uₐ − Lᵦ), open at both ends. For a
witness choose an interior difference, then an interior α
in the intersection of the two phase intervals after adding
that difference to the second. Recover β by subtraction.
Choose shifts from the actual intersections on each side.
With independent choices take the phase midpoints directly.

### Exact verification across spacings

Expand each comparison of maxima and minima into all
pairwise inequalities. Each takes the form

    c + m x < k y,     k = 0, 1 or 2.

For k = 0 retain the strict requirement c + m x < 0.
Otherwise divide by k to get a strict lower bound on y.
This explains why contact alone never suffices even though
the original shift limits are closed. The [implementation](../../../physics_first/ring_unequal.py)
keeps the lines as exact rational pairs (constant, slope).
Discard one line from a maximum only if another is at least
as large at both x = 0 and x = ½, hence throughout. In the
paths table the strict and lower columns encode the remaining
pairs with a comma inside each pair and spaces between them.

At fixed x, discard a path if any strict requirement fails
or its largest lower bound reaches ½. Take the smallest
remaining maximum over paths. All nonempty minima are
nonnegative here. To verify the entire range, include 0, ½,
¼ and ⅓ and every intersection of the remaining lines,
the candidate formulas divided by δ, zero and ½. Between
successive cuts the order of all those affine functions
is constant, including lines that agree identically. Test
every interior cut separately. On each open interval check
the **two coefficients** of the winning line against the
formula. At a singleton compare their values. Check empty
solutions in the same partition.

[Envelope](envelope.csv) has all 400 intervals and singletons
across 32 cases. Lower and upper refer to x. The sample x
corresponds to spacing 1/(1+x). A winning path appears with
its coefficients in normalized units. Infimum is in µm
at that sample. Blank indicates no match, even at y = ½.
Both the midpoint between the threshold and the maximum
radius and the maximum itself have direct witnesses for
every feasible case. Check the absence of a match at the
infimum too.

## Which comparisons can still match?

[Results](results.csv) uses one sample spacing per region
with each exact boundary taken separately. Apply the
infima above for other spacings. Here lower and upper
are in µm of **radius**. Each open interval and its
endpoints are separate rows. The surviving geometry list
is empty, includes all K = 1 cases or includes all six.
The K = 2 conflicts never occur on their own. A known
horizontal phase rules out 481 and 1577. For the remaining
matches it can take any value.

| Initial difference in steps | Position, x hidden | Position, x known | With circulation, either x |
|---|---:|---:|---:|
| None survive | 0 / 0 | 0 / 0 | 0 / 0 |
| 1 | 36 / 30 | 16 / 10 | 3 / 3 |
| 1 and 2 | 56 / 30 | 36 / 10 | 3 / 3 |

Each entry gives comparisons and the most that use disjoint
records. Each comparison has only one matching order.
These are individual possibilities. No simultaneous
realization on a single set of grids is asserted.

[Groups](groups.csv) lists the counts for all 264 selections
of problem, map or overall, measurement, horizontal knowledge
and surviving set. Both Upper maps lack signed links.
The matching column supplies order IDs with no repeated
records. The two cover columns supply record IDs touching
all comparisons, equal in total number to the matching.
This certifies maximality. Recover record IDs, eligible
horizontal cells and signed assignments from [the earlier
orders](../r414/orders.csv). [Witnesses](witnesses.csv)
supplies 472 examples for all surviving geometries by row.
Gap pairs are printed lower then upper, joined by a plus.
Use the listed s with a minus sign for center displacement.

### Three Narrow checks

The three signed conflicts have geometry 1425 and orders
13285, 16435 and 19375. Compare 15 → 23 against 0 → 23.
The facing outline starts down or centered, then is up.
The far outline starts centered, then is down. The following
are exact examples with both starting heights retained.
Phases are given modulo δ. Shifts are signed and unwrapped.
All quantities in this table are in µm.

| δ | ρ | Phase a | Shifts a | Phase b | Shifts b |
|---|---|---|---|---|---|
| 0.8 | 0.001 | 0 | −0.00075, 0.00025 | 0.4005 | −0.00075, 0.00025 |
| 0.8 | 0.101 | 0.1495 | 0.07575, −0.02525 | 0.5 | −0.1005, 0.1005 |
| 0.9 | 0.11 | 0.005 | −0.1075, 0.1025 | 0.455 | −0.1075, 0.1025 |

All three give starting counts (−1, 0) and movements
(0, 2, 0, −1) in both explanations. In the first row the
reference gap patterns are A and A against C and B, so
reading the gaps distinguishes the two. In the second
row both give C and A. This takes separate shift pairs
and ρ > 0.1. In the last both give A and A with a common
shift pair. [Narrow](narrow.csv) contains 136 checks,
including the lower endpoints, ¾ spacing, the half-step
bound and the difference alone.

## Independent controls

The [archive tests](../../../tests/test_ring_unequal_archive.py)
use a graph of differences. Assign nodes to zero, α, β
and the negatives of the normalized shifts. Share the
shift nodes between explanations in common mode. Each
constraint l < v − u ≤ h gives edges u → v of cost h
and v → u of cost −l, the second strict. Limit shift
nodes with two closed edges to and from zero, each of
cost y. A cycle must have nonnegative total cost, strictly
positive if any edge is strict.

These conditions on simple cycles suffice. Reduce all
strict edge costs by the same sufficiently small positive
amount. There are finitely many simple cycles so no
negative cycle arises. Distances from a new source with
zero edges to all vertices then satisfy all inequalities.
Translate the result to fix the zero node. Each simple
cycle can use at most two radius edges. Solve all the
cycle bounds with integer costs after scaling by twice
the denominator of x, retaining inclusivity separately.

Compare every saved path and optimum against the graph
at each partition point and at ⅛, ½ and ⅞ of each open
interval. Check pruned assignments at four further x
values. Recover the 472 witnesses and the Narrow checks
from nearest absolute marks. Check order membership, coverage,
disjoint certificates and a direct subset search per map.
[Method and reader tests](../../../tests/test_ring_unequal.py)
also exercise common displacements, ties, reversal, small
positive radii and exact spacing boundaries.

## Reader

Use the [standard-library reader](../../../physics_first/ring_unequal_query.py)
from the repository root. It uses R405 orders. Give decimal
or fractional quantities in µm. Omit the radius to get all
ranges. The default requires the same shift pair, both
starts, both gap counts per side and signed circulation
agreement. An example also prints the fields left out.

    python -BS -m physics_first.ring_unequal_query --increment .8 --measurement position
    python -BS -m physics_first.ring_unequal_query --increment .8 --omit-gaps --radius .001 --order 13285 --horizontal known
    python -BS -m physics_first.ring_unequal_query --increment .8 --mode separate --radius .1
    python -BS -m physics_first.ring_unequal_query --increment .8 --mode separate --radius .101
    python -BS -m physics_first.ring_unequal_query --increment .9 --mode common --radius .11 --order 13285
    python -BS -m physics_first.ring_unequal_query --increment .9 --mode separate --measurement position
    python -BS -m physics_first.ring_unequal_query --increment .9 --mode separate --measurement position --keep difference --radius .21 --order 22
    python -BS -m physics_first.ring_unequal_query --increment .7 --mode separate --measurement position --horizontal known
    python -BS -m physics_first.ring_unequal_query --increment 3/4 --omit-gaps --measurement position --mode separate
    python -BS -m physics_first.ring_unequal_query --increment 2/3 --omit-gaps --mode separate
    python -BS -m physics_first.ring_unequal_query --increment .8 --problem original

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r417/replay.sh maps
    timeout 420 bash docs/physics-first/r417/replay.sh traces
    timeout 420 bash docs/physics-first/r417/replay.sh comparisons
    timeout 420 bash docs/physics-first/r417/replay.sh response
    timeout 420 bash docs/physics-first/r417/replay.sh rounding
    timeout 420 bash docs/physics-first/r417/replay.sh recording
    timeout 420 bash docs/physics-first/r417/replay.sh starts

Before and after each phase verify 24,707 earlier entries, 29 R374
interruption hashes, 970 bound inputs and 20 result hashes. Require
1,768 prerequisite and 1,796 targeted tests. Recover seven R375
and six R376 direct tables. Compare 373 generated files byte for
byte from R379 through R417. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411–R415. Starts covers R416–R417 with the seven new
tables, 2,052 data rows, [figure](unequal.png) and expanded tests.
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
