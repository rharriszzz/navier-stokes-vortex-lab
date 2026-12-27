# Checking the two signed movements

[Report](../RING_MOVEMENTS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_movements_check.py) · [Checks](resources.txt)

## What the warning may use

Use the [R387 coordinates](../r387/assignments.csv) of each outline
relative to its own original, in a common frame. Each position is
center, left, right, down or up, numbered 0 to 4. Each move from
center is 1 µm. Project along flight using

    q = (0, −1/2, 1/2, −√3/2, √3/2) µm.

For tracing t = 5f + b save facing Fₜ = q_f + u_f and far Bₜ = q_b + v_b.
Each of the ten signed errors is at most h/2 in magnitude. Reuse a
coordinate on every appearance on its map. For record i → j use

    (Fⱼ − Fᵢ, Bⱼ − Bᵢ).

In the combined test append the two signed circulation changes from
the [R397 expressions](../r397/REPLAY.md). Keep all original signed
traversals. No labels, absolute errors or true slowing enter the
warning. The true drawings, velocities, circulation and estimates of
slowing remain fixed. Use no probability law.

Compare the [R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
within each map. For pairs compare 146 incompatible records with
1,023 having two passes. Omit the remaining 1,831. Use s = +1 for
the saved orientation and s = −1 to reverse the accurate record.
The CSV value `both` negates **all** readings of that record
together. Reversing both records would give no additional case.
For a known original compare 100 misses with 138 moved passes, leaving
ten fixed references and two unresolved readings out. Subtract the
original first, allow only s = +1 and impose u₀ = v₀ with the common
value free. A constant added to either section cancels in its
movements whenever the shifted errors still satisfy the constraints.

[Input recovery](../../../physics_first/ring_movements_inputs.py)
rebuilds all eight R402 tables and compares every field. This keeps
the R395 groups, R397 signs, R398 and R399 assignments and exclusions,
R400 positions, R401 spacing comparisons and 93 R402 first contacts.
Preserve both origins, the 0.500 mm pitch and correction, point
repeats, widths, placements, support, decisions, charges and residuals.

## Inclusion and first equality

Subtracting the far movement from the facing movement gives the true
spacing change plus (u_f − v_b) at the end minus (u_f − v_b) at the
start. This is exactly [R402](../r402/REPLAY.md#what-is-recorded) for
the same errors. The subtraction commutes with reversal. It preserves
every simultaneous match, with exactly the same circulation terms
and any restriction on reuse of records. At a given h, every attainable
set here is attainable there. Counts at different h need no such order.

For one order, write the difference of the two facing movements as
D + c·u. Here D is the true movement of the alert record minus s times
that of the accurate record. Give start and end coefficients −1 and
+1 on the first record and s and −s on the second. Collect all repeated
positions before computing W = Σ|c|. Do the same on the far side with v.
Each W is 0, 2 or 4. Zero weight also forces D = 0.

For pairs, the largest correction in either direction is Wh/2.
When W is positive, the least h for that section is H = 2|D|/W.
Use H = 0 for W = 0. Any smaller allowance leaves a gap of at least
|D| − Wh/2 on the limiting section. The two sections are independent,
so the first joint h is the larger of their two H values. On each
section take errors −sign(D) sign(cᵣ) H/2. Zero terms can stay at zero.
This attains the bound even when the other section needs a larger
allowance. The section with slack may need interior errors.

For the known original both starts cancel. Join each pair of ends
that must record the same position on one side. Also join the two
center positions. In each connected group the recorded coordinates
must coincide. Intervals of radius h/2 about the true positions have
a common point exactly when the largest minus smallest position is
at most h. Take the midpoint of the two extremes. The largest span
over groups gives the sharp bound. For instance, comparing 0 → 1 with
0 → 10 joins −½, 0 and +½ µm in one group. Here the joint bound is
1 µm though each section separately needs only ½ µm. This control
checks the shared center. No extra center constraint binds strictly
among the actual opposite groups.

[Exact code](../../../physics_first/ring_movements.py) uses integer
pairs for (x + z√3)/2 µm. Order by signs and, when needed, compare
x² with 3z². Internally store twelve times h and twenty-four times
each coordinate error, with an extra integer divisor for interior
assignments. In [orders](orders.csv) each signed gap is (x + z√3)/2.
Columns ending in x, z and den for other lengths mean (x + z√3)/den
in µm. Read the ten assignment entries in order u₀ through u₄ then
v₀ through v₄, using the common errors_den. Display lengths use the
[R402 rounding rule](../r402/REPLAY.md#sharp-bound-for-one-order).
No display value selects a match.

## Results and all first ties

The [thresholds](thresholds.csv) minimize over permitted orders after
evaluating each one. Both signs minimize the movement bound for 5,218
pairs. The sole allowed circulation order fails to minimize the
movement bound for 168 of the 377 signed pair links. Missing circulation
links stay excluded at every h. No opposite groups match at h = 0.

| Problem and readings | Compared | Eligible | Same h as R402 | Larger h | R402 first links kept at new map minima |
|---|---:|---:|---:|---:|---:|
| Pairs, movements | 14,925 | 14,925 | 1,067 | 13,858 | 10 of 29 |
| Pairs, combined | 14,925 | 377 | 177 | 200 | 7 of 10 |
| Original, movements | 1,380 | 1,380 | 472 | 908 | 0 of 38 |
| Original, combined | 1,380 | 49 | 40 | 9 | 13 of 16 |

[Follow the 93 earlier orders](prior.csv) · [Group by limiting section](support.csv)

For movements alone, 11 → 19 and 23 → 0 match at h = 1/4 µm on
each of the ten maps. The true signed differences are −½ and +½ µm,
both weights are four and both bounds bind. The known-original
movement bound is (√3 − 1)/2 µm everywhere. These two bounds were
1/4 and (√3 − 1)/4 µm respectively for spacing alone.

With circulation required, all first ties are below. Each “against”
compares an alert record with the accurate record in the order that
makes the signs agree. For original, list the two ends after the
common start 0. Widths are in mm. Point denotes zero width.

| Placement and widths | Pair h in µm | Pairs at the bound | Original h in µm | Original ends at the bound |
|---|---:|---|---:|---|
| Lower, point | √3/2 | 7 → 23 against 8 → 21 | √3 | 4 against 3, 9 against 8, 14 against 13 |
| Lower, 0.500 | √3/2 | Same plus 13 → 17 against 11 → 18 and 17 → 23 against 18 → 21 | √3 | Same plus 19 against 18 |
| Upper, point and 0.500 | None | None | None | None |
| Narrow, point, 0.1875 and 0.500 | (2√3 − 1)/4 | 15 → 23 against 18 → 21 | √3/2 | 16 against 1 |
| Wide, point, 0.46875 and 0.500 | 1/2 | 13 → 17 against 23 → 12 | √3/2 | 2 against 22 and 4 against 24 |

The [94 contact rows](contacts.csv) give every movement pair and
a witness at the relevant closed bound. Their contact and link numbers
restart by problem, map and test. Circulation link numbers refer to
[R398](../r398/links.csv). Only one order attains each first link here.
Every such contact can be attained individually at a corner. Across
all signed circulation links, 199 of 377 pairs and 9 of 49 original
comparisons need at least one interior error at their own thresholds.

## Two comparisons on Narrow

Use point readings. [Earlier](../r402/contacts.csv) the first signed
combination compared 17 → 21 with 0 → 23, link 82. At h = 1/3 µm,
take u₀ = v₂ = v₃ = −1/6 and u₃ = v₀ = v₁ = 1/6, with other errors
zero, in µm. The facing movements are √3 − 1/6 and √3/2 + 1/6.
The far movements are −2/3 and −√3/2 − 1/3. The difference on each
section is √3/2 − 1/3. For all errors at this h the two differences
range independently over

    [√3/2 − h, √3/2 + h] × [√3/2 − 1 − 2h, √3/2 − 1 + 2h].

This gives the [rectangle](movements.png). Equal spacing changes
require the diagonal. Both movements agree only at (0,0).
For this comparison the facing bound is √3/2 and the far bound is
(2 − √3)/4. At h = √3/2 set u₀ = −√3/4, u₃ = √3/4, v₀ = v₁ =
(2 − √3)/8 and v₂ = v₃ = −(2 − √3)/8. Set unused errors to zero.
The common readings are 3√3/4 and −½ − √3/4. Using only corners
would give a far correction that is an integer multiple of h. It
cannot supply the required 1 − √3/2.

Instead 15 → 23 and 18 → 21 match first on Narrow. Both facing
movements go from down to up. The far movements go from center to
down and from down to left. Their difference is ½ − √3, and the
correction is 2v₃ − v₀ − v₁. Take v₃ = h/2 and v₀ = v₁ = −h/2 at
h = (2√3 − 1)/4. With all other errors zero the reported movements
are √3 and −¼ µm on both records. The [circulation assignment](../r398/readings.csv)
for point link 79 in families (1,1) gives about −636.770 and
−210.223 µm²/s. Family (2,1) also works.

## Wide in reverse order

Point link 8 admits reversal. In the saved order the accurate
record is 12 → 23. After reversing it, compare 13 → 17 with
23 → 12. True facing movements are −(1 + √3)/2 and (1 − √3)/2.
The far movement is (1 + √3)/2 for both. The facing correction to
the difference is u₃ + u₄ − 2u₂. Its maximum 2h can reach 1 at
h = 1/2 µm. Choose u₂ = −¼, u₃ = u₄ = ¼ and zero elsewhere.
Both facing movements become −√3/2. Shared families (2,1) give
the [reported circulation values](../RING_MOVEMENTS.md#why-wide-now-comes-first).
Here and on Narrow multiply the R398 fractions by 10⁶ to convert
mm²/s to µm²/s. The [slowing estimates](../r387/assignments.csv)
use the paired model in their original units of mm²/s.

## The known original

For movements alone put h = (√3 − 1)/2 µm. On **each** section
use errors (0, −h/2, h/2, h/2, −h/2). This records left with down
and right with up. Tracing 14 can match 12, 22 and 24. Tracing 16
can match 8 and, except at Lower with point readings, 6 and 18.
This gives 4 + 9 × 6 = 58 matches together. Every link uses either
14 or 16. Choosing 14 against 12 and 16 against 8 proves that two
disjoint matches per map are attainable and optimal.

With circulation required, the earlier Narrow match of 2 against
18 needs (1 + √3)/2 µm for both movements. The far ends are right
and down. The new first match of 16 against 1 needs only √3/2 µm.
Both far ends are left. The facing ends are down and center. At this
h take u₀ = v₀ = −h/2 and u₃ = h/2 with zero elsewhere. This gives
zero facing movement and (√3 − 2)/4 µm far movement. On Wide use
u₀ = v₀ = h/2 and u₄ = −h/2 to satisfy both first matches together.

## Why the simultaneous counts are exact

Keep all 16 numerical terms per section, each within four times
its original cost. The [R398 coverage proof](../r398/REPLAY.md#why-both-counts-are-exact)
and [R399 check](../r399/REPLAY.md) cover every simultaneously
feasible set of circulation links by full-range products of maximal
families. Each product fixes a shared numerical assignment. Position
errors can be chosen independently. Restrict the first orders to each
such product, or use all orders for movements alone.

For a set of allowed orders form two equations per order on the
recorded positions. Merge the two origin columns for the original.
In units of 1/48 µm the position centers are 24(x + z√3) and the
error radius is 24h. The [joint calculation](../../../physics_first/ring_movements_joint.py)
uses the existing [rational solver](../../../physics_first/ring_allowance.py)
to minimize the largest absolute error with unit costs. Substitute
1.732 and 1.733 for √3 in both centers and the bound. If needed,
double the number of decimal places and repeat with enclosing
neighbors. If both ends fit, interpolate errors affinely in the
radical. Equality and both sides of every box constraint are affine,
so all hold throughout. Recheck at √3 exactly.

If one end fails, use its integer multipliers on the equations.
With combined row d and vector q of the ten true positions, require

    d·q − (h/2) Σ |dᵢ| > 0

at √3 before excluding anything. A positive gap rules out the orders
with nonzero multipliers holding together. Every feasible subset omits
one of those orders. Branch on each possible omission. An assignment
covers all its subsets. Retain every maximal attainable set. An
unverified numerical decision stops the calculation.

In these data, all allowed orders in **each** of 20 movement blocks
and 37 circulation products fit together. Of the 57 [search rows](search.csv),
18 have no allowed order. No further position exclusion was needed.
For each block at least one product covers every first link. The
[97 bound rows](bounds.csv) include 40 individual graphs and 57 joint
assignments. Collapse alternative orders of a link before counting.
A matching exhibits disjoint links. An equal-size vertex cover proves
no larger matching exists. Maximizing either count also achieves the
other here. The two extra conditional maxima in [summary](summary.csv)
and [totals](totals.csv) check this. The maps have independent errors.
Sum only maps attaining the global minimum for first_ columns and
use each map's own first bound for own_ columns.

## Independent checks

[Method tests](../../../tests/test_ring_movements.py) include all
625 endpoint combinations per section in both orders, all original
end pairs, zero, offsets, reversal, repeated terms, interior errors
and a synthetic set of three equalities with every pair feasible but
no joint solution. This last control exercises the exclusion branches.

[Archive tests](../../../tests/test_ring_movements_archive.py) run
without site packages. Rebuild each movement from the saved x,z
positions. Enclose √3 between R/D and (R + 1)/D with D = 10¹⁹,
R = 17320508075688772935. Verify by squaring and exclude an integer
between zR/D and z(R + 1)/D for z = 1 to 4,096. This suffices to
compare saved coefficients bounded by 2,048 on a common lattice.
Check rounding and substitute assignments at both enclosing ends.

Project all coordinate corners onto the two movement differences.
Factor the enumeration into two sets of 32 signed choices, retaining
only equal center signs for the original. This covers 1,024 or 512
corners respectively. The full image is their convex hull. Check
supporting lines normal to all chords plus the coordinate axes.
These include every edge normal. A segment needs its perpendicular
and a coordinate of nonzero extent. A point needs only the axes.
For a direction n and support m of the dimensionless corrections,
equality requires 2|n·D| ≤ hm, where D here is the true difference
vector. The maximum required bound over these lines is sufficient
by convexity. The spacing test uses direction (1,−1). Check corner
attainability separately.

Recover all orders, exact thresholds and ties. Regroup the complete
signed readings at each joint assignment, identifying a tuple with
its negative for pairs only. The smaller group size in each bin gives
its disjoint count. Verify matchings and covers independently. A set
outside the supplied feasible subsets must include an omission from
every maximal set. Enumerate minimal such choices and require a
strict exclusion within each, checking the weighted sum at every
corner. Test this coverage check on all 256 collections of subsets
of a three-element set.

## Clean replay

Run separately in order on a fresh export with disk scratch, one
numerical thread, 1,536 MiB address space and 420 s per command.
The [driver](replay.sh) sources the [shared definitions](../r387/phases.sh).
Interpreter and library overrides are WATER_PYTHON, WATER_PLOT_PYTHON
and WATER_SCIPY_PATH. See [resources](resources.txt) for versions.

    bash docs/physics-first/r403/replay.sh maps
    bash docs/physics-first/r403/replay.sh traces
    bash docs/physics-first/r403/replay.sh comparisons
    bash docs/physics-first/r403/replay.sh response

Verify 13,035 prior entries, 29 R374 interruption hashes, 673 inputs
and 22 result hashes before and after each phase. Require 1,330
prerequisites and 1,357 targeted tests. Compare the 13 direct tables
and all 262 R379–R403 products byte for byte. These include nine new
tables with 47,930 records and the [figure](movements.png). The
[optional diagnostic](../../workflow/REPLAY_SIGNALS.md) is separate.
Keep the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
