# Signed changes at the precision of each reading

[Report](../RING_AMBIGUITY.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_ambiguity_check.py) · [Checks](resources.txt)

## The sets to distinguish

Keep every [R395 input row](../r395/readings.csv) and the two
[definitions of alert and accurate](../r395/REPLAY.md#two-disjoint-groups-at-a-time).
Rebuild the 3,250 rows from [R394](../r394/REPLAY.md) and require
exact field equality. Verify the original 200 edges, signed changes,
costs, groups and orientation before comparing records. Refer to a
record by its problem and one-based id in R395. Tracing numbers 0 to
24 refer instead to the two positions in an assignment.

Let x and z be the signed changes around the facing and far outlines,
respectively. These letters index sections here. The sign of each
change uses the original local traversal. In the pairs problem the
two estimates use arbitrary reader order. Reversing that order changes
(x,z) to (−x,−z). For a known original, the second reading is always
the displaced one. The allowed signed input is then just (x,z) with
that orientation. The magnitude observation discards both signs
independently in either problem.

Each center represents one set. A second set uses the closed intervals
extending four times the original R394 cost on either side of that
center. Preserve a fixed side at zero. Take their Cartesian product
for a rectangle, allowing zero-width sides. For an unordered pair use
the union of the rectangle and its reflection through the origin.
For a magnitude observation take the absolute image of each interval,
including zero if contained. Use closed boundaries so touching counts
as a common input. The same rule applies to a point or a line.

## Deciding overlap

[Implementation](../../../physics_first/ring_ambiguity.py) · [Common readings](contacts.csv)
For each problem clear denominators of the recorded exact rational
values to use one common integer unit. Write a and g for a coordinate
of the alert and accurate case, with radii p and q already including
the fourfold multiplier. For each allowed sign s, compare the two
endpoints of the intersection

    L = max(a−p, s g−q)
    U = min(a+p, s g+q).

Check L ≤ U independently against |a−s g| ≤ p+q. A positive gap is
strict separation in that coordinate. Use both coordinates together,
testing the original signed direction and the allowed reflections.
Holding the alert fixed is sufficient, since simultaneous reflection of
both records preserves intersection. Check reversal explicitly. Check
the absolute image independently against the union of the sign choices.

In the contacts table each row is a distinct overlap when signs can
be discarded. The orientations column lists all reflections of the
accurate pair that yield overlap with the alert in the stored order.
The values same, both, facing and far name the coordinates to negate,
with same leaving both unchanged. The signed flag requires same or
both for pairs, and same for original. The two center flags test
coincidence with no allowance. A reused edge is an identical nonfixed
unordered move of the same section on the same map.

The chosen orientation gives priority to signed overlap. Among the
eligible orientations choose the largest smaller side length of
the common rectangle, breaking ties by the recorded orientation order.
Return both interval endpoints and their exact midpoint on both sides,
in mm²/s. Require that the common point and its corresponding reflection
lie in the two input rectangles. For a magnitude-only contact the
absolute values of the two coordinates give a shared observation.
The width column is the smaller side length. [Examples](examples.csv)
select the largest such width within each group, with the first
record retained on ties. The area column counts positive-area cases.
The second panel of the [figure](ambiguity.png) uses a positive-area
example without shared edges and an additional point in its interior.

## Limits on a guarantee

No monotonicity or continuity assumption is required. Each overlap
of an alert input set and an accurate input set rules out giving the
required answer everywhere on both sets. Conversely, for disjoint
unions of all alert inputs and all accurate inputs, membership in the
alert union separates the groups on these data. It says nothing
about new tracings. The center-only comparison has disjoint signed
sets, even across all ten maps. Individual numerical intervals still
leave ambiguity.

[Summary](summary.csv) · [Degrees](degrees.csv) · [Certificates](certificates.csv)
Count overlaps as links, using one link per pair of records even
when multiple orientations work. Restrict to the same map for
single and by_map. Allow any combination for pooled. The [matching
and cover proof](../r395/REPLAY.md#disjoint-conflicts) uses the same
graph definitions with a new meaning. The disjoint count is a lower
bound on the number of records for which a deterministic rule cannot
give a guarantee over the full set. A cover of that size leaves
disjoint opposite sets and proves the bound for this question. The
guarantee is about a decision on each whole set. It is not a lower
bound on wrong answers in any one actual realization. The boxes
retain all marginal costs without asserting that numerical errors
on repeated measurements can vary independently on a shared map.

The [method tests](../../../tests/test_ring_ambiguity.py) include 1,936
small integer interval comparisons with direct enumeration, exact
contacts, repeated edges, zero-width limits and sign reversals. The
[independent checks](../../../tests/test_ring_ambiguity_archive.py)
recover the original nodal changes and rational costs, enumerate
intersections with signed differences of centers and check every
witness, group, count, degree, matching and cover.

## Clean replay

Run separately in order from the root of a clean export.

    bash docs/physics-first/r396/replay.sh maps
    bash docs/physics-first/r396/replay.sh traces
    bash docs/physics-first/r396/replay.sh comparisons
    bash docs/physics-first/r396/replay.sh response

[Replay](replay.sh) · [Common definitions](../r387/phases.sh)
Path overrides are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON.
Disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. Verify 8,740 earlier entries, 29 interruption
hashes, 540 inputs and 16 result hashes before and after every phase.
Pass 1,138 prerequisite and 1,160 targeted tests. Reproduce 13 direct
tables, 201 prior products and five new tables and one figure byte
for byte. Keep the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
