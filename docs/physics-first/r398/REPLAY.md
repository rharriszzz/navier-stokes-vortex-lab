# Simultaneous matches on one map

[Report](../RING_COEXIST.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_coexist_check.py) · [Checks](resources.txt)

## Rebuild the equations

[Source check](../../../physics_first/ring_coexist_inputs.py) · [Links](links.csv) · [Equations](equations.csv)

Recover all five R397 tables by exact field comparison, including
the [16 numerical terms on each section](../r397/terms.csv), the
[R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time) and
all orientations. Work separately within each problem and map.
Link numbers start at one within each block. The alert and accurate
columns are ids in [R395](../r395/readings.csv). A link has exactly
one signed orientation that survives R397. If it is both, reverse
both signs of the accurate record. Keep the same orientation in
both sections. In the original problem only same is permitted.

Let x be the 16 actual numerical terms of one section, h their centers
and q their costs. The box is |xᵢ−hᵢ| ≤ 4qᵢ. The [R397 expressions](../r397/REPLAY.md)
for the alert and accurate changes are u·x and v·x. Coincidence on
this section means (u−s v)·x = 0 with the relative sign s. Divide
the integer coefficients by their greatest common divisor and make
the first nonzero coefficient positive. Keep a zero equation for
an identity. Reuse identical equations on the same side. In each
row of links, facing and far are the two equation numbers within
this problem, map and side. The vector order everywhere is

    x slope, z slope, r1, r2, r3, r4, e01, e02, e03, e04, e12, e13, e14, e23, e24, e34.

The first two terms are contributions per µm and the others are
position remainders and signed edge residuals. Values, distances
and supports are in mm²/s for the specified unit shifts. Multiply
by 10⁶ to get µm²/s. All stored fractions and comparisons are exact.

## Two equations on one side

[Implementation](../../../physics_first/ring_coexist.py) · [Ranges and certificates](ranges.csv)
Take two equations a·x = b·x = 0. Include the same equation twice
when required. Find the minimum and maximum of b·x subject to
a·x = 0. Start from the corner minimizing a·x. Terms with aᵢ = 0
can immediately take their best values for b. For each other term
we can increase a·x by at most 8qᵢ|aᵢ| at a rate of bᵢ/aᵢ in the
second expression per unit increase in the first. Fill these capacities
until a·x reaches zero. For a minimum take increasing rates. Exchanging
an increment at a higher rate for available capacity at a lower one
can only decrease b·x. For the maximum reverse the order. Ties and
zero capacities are harmless. The first equation is feasible by R397.

The interval from low to high is closed. If it contains zero,
interpolate the two assignments to make b·x exactly zero and save
the 16 values. Verify both equations, all bounds and substitutions
in both original readings of every affected link. If it misses zero,
supply integers u and v such that d = u a + v b satisfies

    gap = d·h − 4 Σ |dᵢ|qᵢ > 0.

This strictly separates the origin from the attainable values. Look
for such a direction independently among the coordinate axes and
normals to the nonzero vectors (aᵢ,bᵢ). The attainable image is a
sum of planar segments. Its sides are parallel to these generators.
A line image also has its own normal in the list and the axes check
its extent. The zero-dimensional case is covered by the axes. A
positive gap and a verified common assignment cannot both occur.
Every row supplies one or the other.

The independent tests check the endpoints using b−t a in the full
box. On a·x = 0 this has the same value as b·x. Take the largest
lower bound and smallest upper bound over zero and all ratios
t = bᵢ/aᵢ. These are breakpoints of the piecewise linear bounds.
An ordered fill can put all but one relevant coordinate at an end
of its interval. At the rate of that last coordinate the ordered
extremum saturates the corresponding bound. This includes a tie
and a fill that ends exactly at a corner.

[All two-link comparisons](pairs.csv) combine these tests across the
two sections. First and second refer to link numbers. Disjoint means
the links have four different records. Facing and far are success
flags. In [summary](summary.csv) facing_only and far_only count
exclusions on just that section and both counts exclusions on both.
All pairs with a known original are compared separately.

## Why both counts are exact

[Construction](../../../physics_first/ring_coexist_sets.py) · [Families](families.csv) · [Exclusions](exclusions.csv)

1. Make a graph of equations for a single section. Join two if they
   can hold together. Every simultaneously possible set is contained
   in a maximal clique, a set of mutually adjacent vertices that cannot
   be enlarged. Enumerate these candidates by branching on vertices
   with a pivot. A clique must use the pivot or a nonneighbor of it
   to be maximal. Record the resulting families as pairwise.
2. Try to construct common term values for a whole candidate. Setting
   the ten residuals to their centers is sufficient for a construction.
   Eliminate on the six remaining coordinates with exact row operations.
   Try independent column choices with the free coordinates at their
   centers or endpoints. Check each successful assignment against
   the full box and every original expression. Include all additional
   equations satisfied by that assignment.
3. Failure to construct does not exclude a family. For a rejection
   find a triple and an integer linear combination of its rows with
   the same strictly positive gap as in the two-equation test. To find
   combinations, take cross products of pairs of columns of the three
   rows. Use **all 16 costs** including residuals in the bound. At
   least one of the three equations must be absent. Branch into the
   three smaller sets obtained by omitting one equation. Stop on an
   explicit solution or a previously covered subset. An uncertified
   case would stop this calculation. None remained.
4. Retain the inclusion-maximal verified families as joint. Independently
   enumerate all subsets on each side, using bit sets with at most
   17 positions. Compare the union of all subsets of the saved families
   with every subset containing no forbidden pair, then no forbidden
   pair or excluded triple. This checks completeness independently of
   the branching. Across the 40 section problems the counts are 98,600
   for pairwise and 98,594 for joint, counting the empty subset in each.
5. Combine each facing family with each far family on this map. These
   numerical banks are separate by definition. Keep every link whose
   equations occur in both. The [bounds](bounds.csv) contain every
   such product and the original individual list. Each row records
   the active link numbers, a disjoint subset and one equally large
   cover of the links by record ids. Check every [common reading](readings.csv)
   for the joint products by substitution, including the chosen
   matching. Each product can have its own joint assignment.

Every realizable link set is contained in one of the joint products.
Adding links cannot decrease their number or the largest disjoint
subset. Conversely every joint product has an explicit assignment.
Maximize each count separately over these products. For each product
a matching proves the lower bound on the disjoint count. A cover of
the same size proves the upper bound because every disjoint link
needs a different member of the cover. The bounds agree for every
map and each problem. Totals are sums of map limits. No joint
assertion about physical errors on different maps is needed.

For a fixed assignment, the records outside a cover contain no
opposite labels with matching signed inputs. A rule can label those
records correctly by membership in the remaining alert set, with
simultaneous reversal treated as the same input for arbitrary reader
order. At most the covered records can be wrong. Every matching
requires at least that many errors. This proves the minimum possible
mistake count when the rule is chosen for that assignment, with one
unit per wrong record. Maximizing this minimum gives the disjoint
column. It does not optimize a single rule fixed in advance.

## The example and checks

On the Wide point map use links 1, 4 and 7. Their facing equations are
1, 3 and 6 and the far equations are identities. Their three conditional
solutions in ranges.csv supply the rows of the [figure](coexist.png).
The combined row A+B−C equals

    −r1 − r2 + r3 + r4 − e02 + e04 + e14 + e23 − e24.

This eliminates both slopes. Equation 5 can replace equation 3 for a
second exclusion. Repeat the two cuts on the Wide 0.46875 mm map with
its own centers and costs. The first joint family on each side of the
Wide point map gives the three disjoint matches in the report.

[Method tests](../../../tests/test_ring_coexist.py) check 972 small
rectangle cases and all 1,024 labeled graphs of five vertices, exact
and near ties, degeneracy, ordering, substitutions, triples, residual
costs and missing certificates. [Independent archive tests](../../../tests/test_ring_coexist_archive.py)
rebuild the rows, endpoints and group decisions, check all common
values and exclusions, enumerate subsets and verify every matching,
cover and count using only the standard library.

## Clean replay

Run separately and in order at the root of a clean export.

    bash docs/physics-first/r398/replay.sh maps
    bash docs/physics-first/r398/replay.sh traces
    bash docs/physics-first/r398/replay.sh comparisons
    bash docs/physics-first/r398/replay.sh response

[Replay](replay.sh) · [Shared definitions](../r387/phases.sh)
The path overrides are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON.
Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. Verify 9,869 earlier entries, 29 interruption
hashes, 574 inputs and 22 result hashes before and after each phase.
Pass 1,182 prerequisite and 1,210 targeted tests. Reproduce 13 direct
tables, 213 prior products and nine new tables and one figure byte for
byte. Preserve the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
