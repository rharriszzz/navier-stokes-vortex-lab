# Checking the allowance for signed circulation matches

[Report](../RING_ALLOWANCE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_allowance_check.py) · [Checks](resources.txt)

## What stays fixed

Recover [the R395 labels](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
and compare every field of all five R397 and nine R398 tables before
using the fourfold result. Use the two groups of records separately.

| Problem | Requires warning | Accurate | Permitted relative signs |
|---|---:|---:|---|
| pairs | 146 incompatible pairs | 1,023 pairs with two passes | both unchanged or both reversed |
| original | 100 displaced misses | 138 displaced passes | both unchanged |

In each problem, on each of the ten maps, a link joins one record of
each kind. The records must have identical signed changes in circulation
on the facing and far sections after the permitted change of signs.
[Link numbers and orientations](../r398/links.csv) are local to one
problem and map. The two record numbers use [the R395 ids](../r395/readings.csv).
The maps, grid placements and averaging widths remain distinct.

Use the [16 R397 terms](../r397/terms.csv) of each section in this order

    x slope, z slope, r1, r2, r3, r4, e01, e02, e03, e04, e12, e13, e14, e23, e24, e34.

The two slopes are per µm. The other terms are four position remainders
and ten signed edge residuals. The centers h and costs q are in mm²/s
for the prescribed shifts. Multiply by 10⁶ to read µm²/s. A term xⱼ
may differ from hⱼ by at most t qⱼ. The dimensionless multiplier t runs
from zero to four. In particular t = 1 uses a quarter of the accepted
radius. This changes which assignments we examine. All uncertainty
charges and all earlier decisions on slowing stay fixed.

Share each term across all uses in a section. Different sections have
separate terms. One assignment consists of two vectors of 16 values
on one map. The two problems and the two objectives are optimized
separately. At t = 4 every possible link has a unique relative sign
choice. An orientation excluded there stays excluded at smaller t.

## The first multiplier for one link

For one section the equality between records becomes a·x = 0, using
the corresponding [R398 equation](../r398/equations.csv). For any row d
define its cost B(d) = Σ |dⱼ| qⱼ. The smallest and largest values
of a·x are a·h ± t B(a) since the terms may each take either endpoint.
Hence the first multiplier allowing zero is |a·h| / B(a). A fixed
zero needs no allowance. A fixed nonzero value never qualifies.
When the cost is positive, choose

    xⱼ = hⱼ − (a·h / B(a)) sign(aⱼ) qⱼ.

This attains equality. Check [both section minima](thresholds.csv)
and their maximum against the earlier signed result. Keeping a link
at equality uses a closed boundary throughout.

## The first multiplier for several equations

[Exact minimization](../../../physics_first/ring_allowance.py) · [Assignments and lower bounds](families.csv)

For a collection of rows A on one section, minimize t subject to
Ax = 0 and |xⱼ − hⱼ| ≤ t qⱼ. Put z = x − h + t q. With t and z
nonnegative the remaining requirements are

    zⱼ − 2t qⱼ ≤ 0
    Az − t Aq ≤ −Ah
    −Az + t Aq ≤ Ah.

The two signs impose equality. Coordinates with zero cost or absent
from every row can stay at their centers. Every active residual with
positive cost can move. If all equations hold at h, return t = 0.

An exact dual simplex calculation starts with slack variables basic.
The reduced costs start nonnegative. For a negative right hand side
choose the basic variable of least index among the violations. Pivot
on a negative coefficient in its row, minimizing reduced cost divided
by the absolute coefficient, breaking ties by variable index. This
keeps all reduced costs nonnegative. At feasibility take the original
variables from the basis and recover x. Differences of the reduced
costs of the two slacks for each equality give weights. Clear common
denominators and cancel the integer common factor.

Both sides of the result admit direct verification without trusting
the pivot choices. Check the box and every equality at the saved x.
For a positive optimum form the integer combination d = Σ wᵢ aᵢ from
the saved weights. Verify exactly

    B(d) > 0          d·h = t B(d).

For any smaller multiplier u the combination is at least
(t − u) B(d) > 0. Thus those equations cannot all be zero. This
argument charges every residual even if some happen to vanish in
the assignment. At zero the center and nonnegativity suffice.

## Covering all smaller ranges

Start with the [maximal simultaneous families at four](../r398/families.csv).
The [excluded pairs](../r398/ranges.csv) and [excluded triples](../r398/exclusions.csv)
stay excluded throughout the smaller boxes. Every possible selection
of equations fits inside a starting family.

1. For every current family find the least multiplier as above. Take
   the largest of these minima. At that multiplier every current
   family has a verified assignment.
2. To cover all strictly smaller multipliers, remove each equation
   that already needs this much space on its own. In any remaining
   family that still requires the limiting multiplier, at least one
   row with a nonzero weight has to go. Include every possibility
   obtained by dropping one such row. Keep other families unchanged.
3. Discard duplicates and subsets already contained in another
   candidate. Repeat. A tied limiting multiplier may recur. Each
   split removes at least one equation from the affected set. Stop
   when all remaining families can hold at the centers.

For each row of [families](families.csv) the equations column lists
the requested set, weights follow that order and values follow the
16-term order above. The met column includes every equality achieved
by this assignment. An intermediate set can attain its minimum along
with extra equations. At any multiplier keep only inclusion-maximal
sets whose minimum is at most that multiplier. For those sets met and
equations must agree.

## From section values to matches

[All certificates](bounds.csv) · [Joint readings](readings.csv) · [Five probes](summary.csv) · [Exact changes](steps.csv)

Pair a maximal facing family with a maximal far family whenever both
are maximal at the same multiplier. It suffices to visit the saved
minimum factors since no additional family appears between them.
Each joint row of bounds gives the two family ids and the first
factor for this product. Its common assignment still works at every
larger factor through four, even if a larger set becomes possible.
Substitute both vectors into both original records. Record every link
satisfying both equations and its two signed readings in mm²/s in the
alert orientation. Every attainable set of links is contained in at
least one such product. Each product is itself attainable.

In contrast, the individual rows of bounds test each link by its own
minimum at the five prescribed multipliers. There need be no common
assignment for the resulting list. For each list in bounds check a
matching of links with distinct records and an equally large cover
by record ids. Every link uses at least one covered record. This proves
that the matching is largest possible on that list.

| Column in summary | Quantity maximized on each map |
|---|---|
| individual | All links considered one at a time |
| separate | Disjoint links in the individual list |
| joint_links | All links with one common assignment |
| joint_disjoint | Disjoint links with one common assignment |
| disjoint_at_max_links | Disjoint links among assignments attaining joint_links |
| links_at_max_disjoint | All links among assignments attaining joint_disjoint |

The last two columns check whether both objectives can be attained
together. When the first maximum goes up, the best tie on the other
objective can go down. All four primary counts must be nondecreasing.
The rows marked all sum the separate map optima. A change in steps
applies from the listed factor **inclusive** until the next listed
factor **exclusive**, with the last row applying through four.
Fractions in the archive govern exact comparisons. Rounded percentages
are for reading the figure and examples.

## Independent verification

[Method tests](../../../tests/test_ring_allowance.py) · [Archive tests](../../../tests/test_ring_allowance_archive.py)

The independent check starts with the R394 costs and R395 readings.
Regroup all records by their two signed readings at each product,
identifying simultaneous reversal only for arbitrary tracings.
The product of the two group sizes at a reading counts the links
there. The smaller group size counts unavoidable wrong decisions for
the best rule at that assignment. Summing these smaller counts gives
an independent check on the disjoint maximum for that product.

For each section enumerate every equation subset without an R398
excluded pair or triple. Use a bit for each equation. Seed lower
bounds with the single-row minima and the weighted combinations,
each applied to its nonzero support. A superset inherits the largest
lower bound of any subset. Seed upper bounds with the equations
actually satisfied by each assignment. A subset inherits the smallest
upper bound of any superset. Propagate these facts by adding or
removing one bit. This check uses no simplex operations or branching
on weights. Require the two limits to agree for every feasible subset.

A set first becomes feasible at that common factor. It stops being
maximal as soon as any immediate superset becomes feasible. A tie
can leave it with no interval of maximality. Intersect the resulting
intervals on the two sections to recover every product independently,
then check every change of counts and both endpoint comparisons.

## Reading the examples

Use problem pairs, case narrow and width_mm 0.5. Local link 29
joins R395 records 1984 and 1936. With positions numbered original,
left, right, down, up from 0 to 4, tracing numbers use 5 times the
facing position plus the far position. On the facing section both
records run from 1 to 2. On the far section the difference between
the accurate and incompatible readings is

    d₁₃ − d₄₃ = x slope + z slope − r1 + r4 + e13 + e34.

This is [equation 2 on the far side](../r398/equations.csv). The
center is 8.980482290468 µm²/s and the full radius is 80.973579286350
µm²/s, rounded. Divide the center by the full radius to get the first
fraction of the full allowance. Links 29, 42 and 46 first hold together
with facing family 2 and far family 277. The common readings are in
[readings](readings.csv). The [matching](bounds.csv) selects links
29 and 42. Covering records 1984 and 1994 certifies the upper bound.

At t = 1/2, or 12.5% of the full allowance, keep facing family 2.
Far family 243 gives 12 links with four disjoint. Far family 270 gives
nine links with seven disjoint. Checking the competing products gives
the two different maxima. For the last increases use problem pairs,
case wide and width_mm 0.0 in [steps](steps.csv). Each percent field
is 25 times its factor rounded to nine decimal places. Use the exact
fraction when testing any endpoint. The many digits distinguish nearby
changes in this arithmetic model. They convey no experimental precision.

## Clean replay

Run the four commands separately in this order in the root of a clean export.

    bash docs/physics-first/r399/replay.sh maps
    bash docs/physics-first/r399/replay.sh traces
    bash docs/physics-first/r399/replay.sh comparisons
    bash docs/physics-first/r399/replay.sh response

[Driver](replay.sh) · [Shared definitions](../r387/phases.sh)
Override the paths with WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON.
Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. Verify 10,465 prior entries, 29 interruption hashes,
597 inputs and 17 result hashes before and after each phase. Pass
1,210 prerequisite and 1,238 targeted tests. Reproduce the 13 direct
tables, 223 R379–R398 products and six new tables and one figure byte
for byte. Keep all [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
