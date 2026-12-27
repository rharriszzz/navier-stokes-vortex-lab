# Checking the effect of saving each outline coordinate once

[Report](../RING_REUSE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_reuse_check.py) · [Checks](resources.txt)

## What is recorded

Use one of the ten modeled velocity maps at the 9 mm release. Each
tracing t combines a facing outline at position f and a far outline
at position b, with t = 5f + b. Positions 0 through 4 are unchanged,
left, right, down and up. Each move away from 0 is 1 µm. Use the
[original coordinates](../r387/assignments.csv) in a common frame.
The flight direction in the horizontal and vertical plane is
(1/2, √3/2). For a record i → j, subtract the movement of the far
outline from that of the facing outline. If the result is (x,z) in
µm, the true change in spacing along flight is Pᵢⱼ = (x + z√3)/2 µm.

| [R395 problem](../r395/REPLAY.md#two-disjoint-groups-at-a-time) | Alert | Accurate | Outside | Order |
|---|---:|---:|---:|---|
| Pairs | 146 incompatible | 1,023 pairs with two passes | 1,831 | Either tracing first |
| Original | 100 misses | 138 moved passes | 10 unchanged and 2 unresolved | Original first |

Use the labels only to evaluate the test. A warning would see the
reported change in spacing and, in the combined test, both changes in
circulation. Compare records only on the same map. Neither the warning
nor the recording operation changes the estimates of slowing.

On each map assign a signed error u_f to the saved facing coordinate
and v_b to the saved far coordinate along flight. Both errors have
magnitude at most h/2 in µm. Use them every time those coordinates
appear. For tracing t and record i → j,

    eₜ = u_f − v_b
    Yᵢⱼ = Pᵢⱼ + eⱼ − eᵢ.

When the original is known, impose u₀ = v₀. This sets e₀ to zero.
The common value can vary, affecting other tracings that use only
one of those two coordinates. In the pairs problem all ten coordinates
are free. Adding a constant on either section leaves each spacing
change invariant whenever the shifted assignment is still admissible.

## Inclusion in the earlier model

Every such assignment satisfies |eₜ| ≤ |u_f| + |v_b| ≤ h for all
25 tracings at once. It gives **one** admissible [R401 assignment](../r401/REPLAY.md#one-spacing-per-tracing)
with identical readings, also when the original is known. Leave the
entire circulation assignment untouched. Thus any set of matches,
including any disjoint subset, works in R401 at the same bound.
A minimum may stay fixed or increase. Counts taken at two different
minima need not be ordered.

The converse can fail. For example the four errors on any rectangle
of positions satisfy

    e( f,b ) − e( f,c ) − e( g,b ) + e( g,c ) = 0.

A separate recorded spacing for each tracing need not have this
property. Sharing can matter even for four distinct tracings.

## Sharp bound for one order

Compare alert record i → j with accurate record k → l. Set s = +1
for the saved order. For pairs also allow s = −1, reversing the
accurate record. Reversing both records at once gives no further
case. Apply s to all three changes together. For the combined test
keep only an order that admits equality of both signed circulation
changes. An absent circulation link stays absent for every h.

    D = Pᵢⱼ − s Pₖₗ
    Yᵢⱼ − s Yₖₗ = D + eⱼ − eᵢ − s eₗ + s eₖ.

[Expand each e](../../../physics_first/ring_reuse.py) into its two
coordinates. Collect the signed coefficients, merging u₀ and v₀
when required **before** taking absolute values. Call the collected
coefficients c and put W = Σ |c|. The correction lies between
−Wh/2 and Wh/2. Each e contributes two opposite unit coefficients.
The sum remains zero, so W is even and at most eight. The sharp bound
for D ≠ 0 is

    h = 2 |D| / W.

Every smaller bound leaves a gap of at least |D| − Wh/2 > 0. At the
bound take each coordinate with nonzero c to −sign(D) sign(c) h/2.
This attains equality. Every one of those endpoints is necessary,
since any smaller contribution leaves a strictly positive gap. A
zero coefficient imposes no restriction. Substitute both original
readings with all unused coordinates set to zero for the individual
witness. Those free coordinates may move the common value in a joint
assignment. For D = 0 the first bound is zero. If W vanishes, the
same linear combination of the true coordinates vanishes as well.
Neither degeneracy occurs between these opposite groups.

The [R400 integer comparison](../r400/REPLAY.md#exact-order-and-gaps)
uses the sign of x + z√3. For opposite signs compare x² and 3z².
No decimal takes part in choosing a minimum. Since W divides 24,
h lies on the lattice (x + z√3)/24 µm with integer coefficients
and the reported changes lie on the corresponding lattice with
denominator 48. The code uses twelve times h and twenty-four times
the changes in R400 units. The tables reduce each exact fraction and
round separately to nine places by integer square root. A nonzero
irrational term rules out halfway ties. For the rational part the
denominator left after multiplication by 10⁹ divides three.

## Joint upper bounds and assignments

[Input recovery](../../../physics_first/ring_reuse_inputs.py) rebuilds
the five R401 tables and checks every field. It uses R400 positions,
levels and gaps, the R397 signs, R398 exclusions and assignments, and
the full-range R399 families. Preserve both slopes, four position
remainders and ten signed residuals on each section. Each numerical
term may differ from its center by four times its recorded cost.
The [R398 proof](../r398/REPLAY.md#why-both-counts-are-exact) covers
every feasible set of circulation equalities by at least one product
of two maximal families. Each product specifies common numerical
values for all its links. This coverage includes exclusions that
require three equations. The coordinate errors are independent of
the choice of those numerical values.

At the first h on one map and for one test, retain every order
attaining that bound. Other orders have a positive gap or a missing
circulation link. For spacing alone consider the entire list. For
the combined test restrict it to each full-range circulation product
in turn. Within a product, two orders conflict exactly when a saved
coordinate must be at opposite endpoints. If no two choices conflict,
their union gives a simultaneous assignment. Enumerate all maximal
sets of mutually compatible choices. Substitute the resulting errors
into both readings of every retained order.

Count each link once across alternative orders. A matching uses no
record twice, though traces and coordinates can recur. A cover has
at least one endpoint of every link. A matching and a cover of the
same size certify the largest disjoint count on that graph. Adding
links cannot decrease either maximum, so the maximal sets suffice
for both upper bounds. Maximize the two counts separately. The
individual graph combines all links even when no one assignment
can realize it.

## Reading the tables

A map is identified by case and width_mm. Zero width denotes a
point reading. Use [R395 record numbers](../r395/readings.csv)
within each problem. Position means the change in spacing alone.
Combined adds both signed changes in circulation. Same preserves
the saved order. Both reverses the two circulation changes and the
spacing change of the accurate record together.

For a length named h, read **(h_x + h_z √3) / h_den** in µm.
The same convention applies to every four-column length. The _um
field is rounded. Blank lengths denote unavailable matches. The
minus and plus lists assign −h/2 and +h/2 to the indicated u and v
coordinates. Set unlisted values to zero for the displayed witness.

- [Thresholds](thresholds.csv) gives W by order, every minimizing
  order for spacing alone and the first h for each test. A blank
  circulation_link means that neither circulation order works.
  Otherwise use the [local R398 link number](../r398/links.csv).
- [Prior](prior.csv) follows every earlier first contact, using
  [R401 local link numbers](../r401/contacts.csv). Prior_weight
  multiplies h in that model. Weight multiplies h/2 here. Fixed_order
  uses the earlier order and the listed endpoints. Best minimizes
  over all allowed orders for the test. At_first indicates whether
  that link still attains the map's first bound, allowing reordering.
- [Contacts](contacts.csv) lists every order at the first h on
  each map. Link numbers are local to problem, map and measurement.
  First and second give the tracing numbers in saved order for
  A (alert) and B (accurate). The signed difference D is
  (dx + dz√3)/2 µm. Common is the shared reading in A's order.
- [Compatibility](compatibility.csv) checks every pair of ordered
  contacts in that block. Opposed lists coordinates requiring both
  signs. For combined contacts the circulation_products field lists
  every common pair of [R398 joint families](../r398/families.csv),
  facing/far. A blank there rules out the pair. For position alone
  this field has no role.
- [Bounds](bounds.csv) gives the individual graph and every maximal
  joint assignment in each product. Facing and far reference the
  same family numbers for combined results. Links and matching use
  local contact numbers. The two cover columns use R395 ids.
- [Summary](summary.csv) compares map minima. Eligible counts all
  links with finite thresholds. Unchanged and delayed partition
  those by comparison with their own R401 minima. Retained counts
  the earlier first links still first on the map. Individual counts
  all first links and separate is their maximum disjoint count.
  Joint_links and joint_disjoint require one assignment. The final
  two columns give the best other count at each of these maxima.
- [Totals](totals.csv) sums the first_ columns at the earliest h
  over the maps. The own_ columns use each map's own first h.
  These bounds can differ. Each map receives its own assignment.
  An absent match contributes zero to both sums.

## Checking the minimum without searching over h

[Support](support.csv) groups orders by W, before selecting an order
for spacing alone. Counts include 29,850 orders for pairs and 1,380
for original in the position test. The combined test includes just
the 377 and 49 signed circulation links, one order per link. For
each W the smallest absolute D determines the first h in that group.
At_minimum counts orders attaining that gap. The last three columns
give one attaining pair of record ids and its order.

| Problem and test | W = 2 | W = 4 | W = 6 | W = 8 |
|---|---:|---:|---:|---:|
| Pairs, spacing | √3/2 | √3/4 | √3/6 | 1/4 |
| Pairs, combined | √3/2 | 1/2 | 1/3 | √3/2 |
| Original, spacing | (√3 − 1)/2 | (√3 − 1)/4 | — | — |
| Original, combined | √3/2 | 1/4 | — | — |

Entries are the **smallest h in µm** for that column. Take the
smallest entry on each row. For pairs with spacing alone, the 29
first contacts all compare 11 → 19 with 23 → t where t is 0, 6
or 12. The stored order t → 23 reverses. Lower point omits t = 6.
All share one alert record per map and can hold together. None of
the 96 previous first contacts remains first. Of the 14,925 position
comparisons, 984 tie in order and 2,675 switch strictly from one
order to the other relative to R401. For 227 of the 377 circulation
links the circulation signs require a larger h than spacing alone.

In the combined test the order is fixed. Compare W with the
[earlier tracing weight](../r401/thresholds.csv) T. The ratio of
the new to the earlier h for the same order is **2T/W**. For pairs
it is one for 42 links, 4/3 for 119, two for 194 and four for 22.
For original it is one for nine and two for 40. Every one of the
eight pair links with gap √3/2 µm has W = 2. No link can match
sooner by choosing a different order for only one of the readings.

## The new match on Narrow

Use [records 1476 and 1223](../r400/readings.csv) on Narrow point.
The first moves the facing position from down to up and the far
position from right to left. The second moves them from center to
up and from center to down. The signed changes and errors are

    Y₁₇→₂₁ = 1 + √3 + u₄ − u₃ − v₁ + v₂
    Y₀→₂₃  =     √3 + u₄ − u₀ − v₃ + v₀
    Difference = 1 + u₀ − u₃ + v₂ − v₁ + v₃ − v₀.

Here lengths are in µm. Set u₀, v₂, v₃ to −1/6 and u₃, v₀, v₁
to +1/6. Set all others to zero. The induced spacing errors at
17, 21, 0 and 23 are +1/3, −1/6, −1/3 and +1/6. The changes both
become √3 + 1/2. Varying the shared u₄ shifts both by the same
amount. In this pairs example e₀ is free.

[R398 link 82](../r398/readings.csv), joint family 1 on each section,
gives common signed circulation changes of −636.770024851 and
−210.223400674 µm²/s after rounding. Multiply the earlier mm²/s
by 10⁶ for µm²/s. The [R395 differences](../r395/readings.csv)
between slowing estimates are 2.1406 and 1.3500 percentage points
of the modeled slowing. The original classifications use their
full uncertainty tests. The same tracings attain the bound at both
other widths. Use link 82 at 0.1875 mm and 75 at 0.500 mm.

The former first match uses [records 1285 and 1500](../r401/contacts.csv).
The difference for 3 → 19 and 23 → 24 reduces to −√3/2 + u₃ − u₀.
At h = √3/2 µm choose u₃ = +h/2 and u₀ = −h/2, all others zero.
Both changes become −√3 µm. In the [figure](reuse.png) each line
ends at its first zero. Until then the smallest remaining gap in
its specified order is |D| minus the maximum available correction.
The dashed line uses 4h under R401. The other two use h and 3h.

## Why 38 becomes 20

With the original known, the earliest spacing-only bound is
h = (√3 − 1)/4 µm on every map. Write the moved tracing number alone
because every record starts at 0. Here are the four [Narrow point
contacts](contacts.csv) with the required signs in units of h/2.

| Miss | Pass | Minus | Plus |
|---|---|---|---|
| 14 | 6 | u₁, v₄ | u₂, v₁ |
| 14 | 18 | u₃, v₄ | u₂, v₃ |
| 16 | 12 | u₂, v₁ | u₃, v₂ |
| 16 | 24 | u₄, v₁ | u₃, v₄ |

For example the first and third rows require opposite signs at
**both u₂ and v₁**. Each of the four combinations between groups
conflicts on two coordinates. Within each group both rows hold
together, sharing a miss. These four contacts recur on nine maps.
Lower point has only the two for 16. This accounts for all 36
[coordinate conflicts](compatibility.csv) and gives 9 × 4 + 2 = 38
individual links, 9 × 2 + 1 = 19 individually disjoint, 20 together
and 10 disjoint together. The [bounds](bounds.csv) attain both
joint maxima. All other first contacts in their respective blocks
are compatible.

For the first **combined** original match on Narrow, records 103 and
119 compare 0 → 2 and 0 → 18. At h = 1/4 µm use u₀ = v₀ = v₃ = +1/8
and u₃ = v₂ = −1/8 µm. Then e₀ = 0, e₂ = +1/4 and e₁₈ = −1/4 µm.
Both changes are −1/4 µm. Setting both original coordinates to zero
would remove this construction. Family 1 on each section gives
circulation changes of zero and −240.178569997 µm²/s on Narrow point.

## Map-specific first contact with circulation

Point readings count separately for each placement. Listed widths
are square widths in mm in addition to the point map. Each h is in
µm. The first h at a placement is the same across its listed maps.
Counts sum the contacts at each map's own bound.

| Placement | Additional widths | Pairs h | Pair links | Original h | Original links |
|---|---|---:|---:|---:|---:|
| Lower | 0.500 | √3/2 | 1 + 3 | √3 | 3 + 4 |
| Upper | 0.500 | None | 0 | None | 0 |
| Narrow | 0.1875, 0.500 | 1/3 | 1 + 1 + 1 | 1/4 | 1 + 1 + 1 |
| Wide | 0.46875, 0.500 | 1/2 | 1 + 1 + 1 | √3/2 | 2 + 2 + 2 |

All 10 pair links and all 16 original links can hold without record
reuse in their respective problems. Seven of the 17 earlier first
pair links and all 16 earlier first original links remain first on
their own maps. Retaining a link does not imply an unchanged bound.
For example, Wide now retains just the 13 → 17 versus 23 → 12
comparison on each map, with h doubled to 1/2 µm. The other
[earlier Wide link](prior.csv) now needs 1 µm. Neither Upper map
has a feasible signed circulation link at any h.

## Independent verification

[Method tests](../../../tests/test_ring_reuse.py) exercise both
orders, zero and repeated records, a rectangle identity, common
offsets, reinforcement, cancellation on each side, a free original
offset, near ties below display precision, absent links and synthetic
conflicts where the two maxima require different assignments.

[Archive tests](../../../tests/test_ring_reuse_archive.py) use the
standard library alone. They identify each coordinate from the
original x,z offsets. Enclose √3 between the adjacent rationals
R/D and (R + 1)/D from [R400](../r400/REPLAY.md#exact-order-and-gaps),
where D here denotes 10¹⁹. Check exact order on the required range.
The absolute coefficients of a change in half µm units are at most
four. A difference uses at most eight. The coefficients of h with
denominator 24 are at most 96. A reported change with denominator
48 has coefficients at most 24 × 4 + 4 × 96 = 480. It suffices to
exclude an integer in every interval from zR/D to z(R + 1)/D for
1 ≤ z ≤ 960. Check each rounded length at both enclosing endpoints.

Enumerate all 1,024 coordinate corners for pairs and all 512 with
u₀ = v₀ for original. Evaluate the two movements directly, without
collecting coefficients. The extreme corrections at corners bound
the whole box by linearity. Check that every completion of the
forced signs attains the bound. Verify all 31,230 allowed orders,
the minimum for each comparison, the retained circulation signs and
the induced R401 readings. Recover every previous first contact
and check the grouped lower bounds.

At each map's first h, evaluate all corners for the 20 spacing
problems and 37 complete circulation products. These are
(10 + 27) × 1,024 + (10 + 10) × 512 = **48,128** cases. With no
circulation link the check at zero is supplemented by the signed
exclusion for every h. Group all readings by their actual values.
For pairs only, identify a tuple and its simultaneous negative.
For each key the product of group sizes counts links and the smaller
size counts disjoint links. Every feasible first-contact assignment
extends to a corner on its unused coordinates, so no larger set is
missed. Independently verify every maximal set, matching and equal
cover. Substitute the reported assignments also when unused errors
are set to zero. Check each pair of contacts against the two
corner sets and the shared circulation products.

## Clean replay

From a fresh export run the four commands separately in order with
disk scratch, one numerical thread, 1,536 MiB address space and 420 s
per command. The [driver](replay.sh) sources [the shared definitions](../r387/phases.sh).
Interpreter and library overrides are WATER_PYTHON, WATER_PLOT_PYTHON
and WATER_SCIPY_PATH. See [resources](resources.txt) for versions.

    bash docs/physics-first/r402/replay.sh maps
    bash docs/physics-first/r402/replay.sh traces
    bash docs/physics-first/r402/replay.sh comparisons
    bash docs/physics-first/r402/replay.sh response

Verify 12,363 earlier entries, 29 R374 interruption hashes, 652
inputs and 20 result hashes before and after each phase. Require
1,298 prerequisite and 1,330 targeted tests. Reproduce 13 direct
tables and all 252 R379–R402 products byte for byte, including
eight new tables with 16,863 records and the [figure](reuse.png).
Keep all [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
