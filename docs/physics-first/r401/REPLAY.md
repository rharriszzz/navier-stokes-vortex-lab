# Checking first contact with errors in recorded spacing

[Report](../RING_CONTACT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_contact_check.py) · [Checks](resources.txt)

## One spacing per tracing

Use the [R387 tracing numbers](../r387/assignments.csv). On one map,
tracing t = 5f + b has facing position f and far position b. Positions
0 through 4 mean unchanged, left, right, down and up. Each step from
position 0 is 1 µm. In the same laboratory frame compute the facing
position minus the far position along flight. Only differences of
that spacing between tracings enter the comparison. Preserve the
[record ids and group membership](../r395/readings.csv).

| Problem | Alert | Accurate | Outside the comparison | Allowed order |
|---|---:|---:|---:|---|
| pairs | 146 incompatible | 1,023 with two passes | 1,831 | either tracing first |
| original | 100 misses | 138 passes | 10 unchanged and 2 unresolved | original first |

A record i to j uses the second tracing minus the first. For the
[relative movement](../r400/readings.csv) with components x and z
in µm, keep the signed flight projection P = (x + z√3)/2 µm.
The change reported for this record is

    Yᵢⱼ = Pᵢⱼ + eⱼ − eᵢ,       −h ≤ eₜ ≤ h.

The same tracing always has the same eₜ on one map. With a known
original fix e₀ = 0. Otherwise tracing 0 also has the full allowance.
Adding one offset to every spacing cancels in each difference.
The error affects only the stored spacing. Every integral uses the
old position, traversal and velocity data. This constraint describes
one possible dependence between the records. It supplies no model
for how an outline was located.

[Input checks](../../../physics_first/ring_contact_inputs.py) recover
both sets of coordinates, the flight basis and all 3,250 movements.
Compare every field of the R400 readings, levels, links and gaps.
Reconstruct the R395 groups, five R397 tables and nine R398 tables,
including the excluded pairs and triples. Check the maximal full-range
equation sets and substitute the assignments from both R398 and R399.
Retain all 16 numerical terms per section of each map, including the
ten signed residuals. Each term can differ from its center by up to
four times its recorded cost. The [prior proof](../r398/REPLAY.md#why-both-counts-are-exact)
covers every feasible set by at least one product of a facing family
and a far family. Each product has a verified common assignment.
The two problems and all ten maps are evaluated separately.

## The exact bound for one comparison

Fix the alert order i to j and compare it with accurate record
k to l using a single relative sign s. For pairs test s = +1 and −1.
For original test only +1. Reversing both records together gives the
same equality. For the combined measurement require s to work for
both signed circulation changes as well. [R397](../r397/REPLAY.md)
allows at most one such sign per link here. A missing link stays
absent for every h because e never enters the circulation calculation.

    Yᵢⱼ − s Yₖₗ = D + eⱼ − eᵢ − s eₗ + s eₖ
    D = Pᵢⱼ − s Pₖₗ

[Collect the coefficients](../../../physics_first/ring_contact.py) by
tracing number, dropping the fixed original when applicable. Call
these coefficients cₜ and their total absolute value W = Σ |cₜ|.
The absolute change of the difference is at most Wh. If D is nonzero
and W positive, the first possible equality is exactly

    h = |D| / W,       eₜ = −sign(D) sign(cₜ) h   for cₜ ≠ 0.

This choice attains equality. At any smaller bound the gap is at
least |D| − Wh > 0. At first contact **each** nonzero coefficient
must contribute its full amount in the required direction. A zero
coefficient imposes no restriction. For D = 0 start at zero. A
vanishing W describes an identity for consistent tracing data.
Reversing an order can change both D and W. Minimize the quotient
over permitted signs and keep every minimizing order.

For four distinct tracings W = 4. If a common tracing contributes
twice with the same sign, one coefficient has magnitude two and W
remains four. If its contributions cancel, W = 2. With a known
original both records start at 0, leaving just the two other errors.

All decisions use integers. The [R400 representation](../r400/REPLAY.md#exact-order-and-gaps)
compares x + z√3 with zero by checking x² against 3z² when the terms
oppose. For h and the common reported changes, store four times the
value in that representation. Thus columns ending in _x and _z
denote **(x + z√3)/8 µm**. The denominator works because W divides
four. Integer square root rounds the _um columns to nine places for
display. The exact coefficients govern every test, including at a
closed endpoint.

## Which contacts can hold together?

Take the smallest h for one problem, map and measurement. At that
bound any match must attain its own minimum in at least one allowed
order. All other comparisons have a strict gap. Use every minimizing
order as a separate candidate. For the combined measurement first
restrict the candidates to one complete R398 product at a time.
For spacing alone all candidates are available.

Two candidates can coexist in that product exactly when no tracing
requires opposite endpoints. This is sufficient for any number of
candidates within the product. Their required signs form one consistent
assignment and zero works at unused tracings. Enumerate every maximal
set of pairwise compatible candidates. Every possible simultaneous
set is contained in one of them. Directly evaluate both reported
changes for every retained candidate. Count a link once even if it
has two orders.

A matching uses no record twice. A cover lists records that touch
every link in the graph. A matching and a cover of equal size prove
that no larger matching exists. Adding links cannot decrease either
the total or the disjoint maximum, so maximizing separately over the
complete products and maximal sets supplies two upper bounds with
attaining assignments. Disjoint records can still use the same tracing.
The individual graph is a union over assignments and need not itself
have a common assignment.

## Reading the tables

The map key is case and width_mm. Zero width is a point reading.
Position means the recorded change in spacing alone. Combined adds
both signed circulation changes. The value 'same' keeps the saved
order and 'both' reverses the two circulation changes and the spacing
change of the accurate record together.

- [Thresholds](thresholds.csv) has one row per same-map comparison.
  Alert and accurate are R395 record ids. The two weights give W in
  each permitted order. Position_orders lists the orders attaining the
  first position contact. Circulation_link uses the local R398 number.
  Blank combined fields mean there is no allowed circulation match.
- [Contacts](contacts.csv) gives every order at the first contact of
  each map and measurement. Link numbers start at one within that
  problem, map and measurement. Apply the order to record B (accurate).
  Here dx and dz give the signed D using **(dx + dz√3)/2 µm**, as in
  R400. Minus and plus list tracings assigned −h and +h. The common
  change is in record A's order. For a combined match use any joint
  row in bounds containing this link to find the two R398 families.
- [Bounds](bounds.csv) gives a matching and an equally large cover
  for each graph. Links and matching use the local contact numbers.
  Cover columns use R395 ids. Joint rows include the error assignment.
  Facing and far are [R398 family numbers](../r398/families.csv)
  when circulation is required. An empty graph has both counts zero.
- [Summary](summary.csv) lists each map's first h, blank for no
  contact. Compared counts all opposite-group comparisons. Eligible
  counts those with a finite h. Individual counts links at first
  contact. Separate is the largest matching among those individual
  links. Joint_links and joint_disjoint maximize the respective
  counts with one assignment on that map. The last two columns report
  the best other count subject to each maximum.
- [Totals](totals.csv) distinguishes first_ (only maps attaining the
  earliest h across the ten) and own_ (each map at its own first h).
  The latter can add counts at different bounds. Maps with no contact
  contribute zero. No assignment is shared between maps.

## Examples and cross-checks

Use the [R400 changes](../r400/readings.csv) and the [R398 signed
readings](../r398/readings.csv) with the individual [thresholds](thresholds.csv).
Circulation in the earlier tables is in mm²/s. Multiply by 10⁶ for µm²/s.

- **Narrow, two tracings.** On the point map, records 1285 and 1500
  are R398 link 18. Tracings 3 → 19 give −3√3/2 µm and 23 → 24 give
  −√3 µm. Assign −h to 3 and 24 and +h to 19 and 23 at h = √3/8 µm.
  Both become −5√3/4 µm. Family 1 on each section gives common
  circulation changes of zero and −210.223400674 µm²/s after rounding.
  The same tracing numbers attain the minimum at widths 0.1875 and
  0.500 mm. The group labels stay the same. The two record ids
  change with the map, as shown in [contacts](contacts.csv).
- **Narrow, known original.** On the point map, 0 → 14 and 0 → 6
  (records 115 and 107) give (1 − √3)/2 µm and zero. Their first
  spacing match needs (√3 − 1)/4 µm. No signed circulation match
  exists for that comparison. Records 103 and 119 (0 → 2 and 0 → 18)
  give −1/2 µm and zero. At h = 1/4 µm choose e₂ = +h, e₁₈ = −h
  and e₀ = 0. Both then give −1/4 µm. Family 1 on each section
  gives zero and −240.178569997 µm²/s after rounding.
- **The first R399 match.** [Records 1984 and 1936](../RING_ALLOWANCE.md#the-first-match)
  compare 9 → 13 and 6 → 13 on Narrow at 0.500 mm. Their changes are
  1 + √3 and (1 + √3)/2 µm. The difference in the saved order acquires
  e₆ − e₉. Take h = (1 + √3)/4 µm, e₆ = −h and e₉ = +h. Their common
  value is 3h + e₁₃. This tests cancellation while letting the common
  reading move. R399 facing family 2 and far family 277 attain the
  first numerical match. The required recording error is larger than
  that for other links on this same map.
- **Order can change the answer.** Among the 14,925 comparisons using
  position alone, 728 strictly prefer the order with the larger gap
  at zero error. For Lower point records 85 and 26, keep 3 → 19 and
  1 → 3. Tracing 3 contributes twice with the same sign. The bound is
  (4√3 − 1)/8 µm. Reversing the second record reduces the gap but
  cancels tracing 3. It needs (2√3 + 1)/4 µm. Neither order has a
  circulation match here. In 1,987 comparisons both orders attain
  the same first position bound. Among the 377 signed circulation
  links 306 have W = 4 and 71 have W = 2. In 130 the circulation
  order requires a strictly larger h than spacing alone.

## Why 17 becomes 11

Take each map at its own first combined contact in the pairs problem.
All spacing signs in each block agree wherever they overlap, even
before testing joint circulation feasibility. The [bounds](bounds.csv)
give the following alternatives in **local R401 contact numbers**.
Each listed set can hold together. Every pair across alternatives
fails the [R398 two-link check](../r398/pairs.csv), eight exclusions
on the far side of Lower and three on the facing side of Wide.

| Grid and width in mm | First h in µm | Alternative sets | Maximum together | Disjoint together |
|---|---:|---|---:|---:|
| Lower point | √3/4 | {1, 2} or {3} | 2 | 1 |
| Lower 0.500 | √3/4 | {1, 4, 5} or {2, 3} | 3 | 3 |
| Each Narrow map | √3/8 | {1} | 1 | 1 |
| Each Wide map | 1/4 | {1} or {2} | 1 | 1 |
| Each Upper map | No contact | Empty | 0 | 0 |

On Lower point, contacts 1 and 2 share alert record 109. The upper
bounds on the two sums are 2 + 3 + 3 + 3 = 11 and 1 + 3 + 3 + 3 = 10.
The assignments attain both. With a known original, all 16 first
combined contacts can hold together without repeating any record.

On Wide point R398 link 2 compares 4 → 23 with 24 → 23, reversing
the accurate record. Tracing 23 cancels. Although the gap is √3/2 µm,
this match needs √3/4 µm. R398 links 6 and 8 each have a gap of 1 µm
and four distinct tracings. Both reach 1/4 µm individually. Link 6
compares 9 → 13 with 24 → 23. Link 8 compares 13 → 17 with 23 → 12.
The two contacts agree on the errors at 13 and 23. They require
[facing equations 5 and 7](../r398/equations.csv). Subtracting the
seventh row from the fifth gives a combination whose [lower bound](../r398/ranges.csv)
exceeds 7.903 µm²/s even with all residuals. It cannot vanish.

## Independent verification

[Method tests](../../../tests/test_ring_contact.py) check zero,
common offsets, repeated and reversed records, a fixed original,
order ties, absent measurements, near cancellation below display
precision and every order of four endpoints on a small tracing set.
Synthetic conflicts check that maximizing total and disjoint counts
can require different assignments.

[Archive checks](../../../tests/test_ring_contact_archive.py) run
with the standard library alone. Start with the original coordinates,
R395 groups, R394 circulation terms and R400's independent enclosure
of √3. Check that the rational intervals preserve strict ordering
through coefficients ±96 in eighths of a µm. Check each rounded
value at both rational endpoints. For each order enumerate all
corners of the distinct spacing errors and directly evaluate the
two changes. A linear expression attains its extrema at corners.
This independently bounds the possible correction and identifies
every sign forced at equality.

To verify simultaneous coverage, branch on the two choices at
each tracing, keeping the contacts still possible on that branch.
After each split discard subsets of another branch. All later
intersections preserve inclusion. At first contact every feasible
assignment extends to a corner by choosing endpoints for unused
tracings. Compare the resulting maximal sets with the saved ones.
For every construction, group **all** records by their readings
after substitution, using the tuple and its negative as one key
only in the pairs problem. For each key, multiply the two group
sizes to count links and use the smaller size to count disjoint
links. Check the individual and joint matchings and covers separately.
Earlier tests check all 98,594 admissible subsets of circulation
equations and regroup all 824 R399 products.

The initial method test for tracing 13 incorrectly expected the same
common value for three choices of e₁₃. The two readings remain equal
and both move by e₁₃. The corrected test checks each reading against
2h, 3h and 4h respectively before the data comparison. The method,
inputs, independent checks and limits were unchanged.

## Clean replay

Run the four commands separately in order from the root of a fresh
export. Use disk scratch, one numerical thread, 1,536 MiB address space
and 420 s per command. The [driver](replay.sh) uses the [shared
definitions](../r387/phases.sh). The interpreter and library overrides
are WATER_PYTHON, WATER_PLOT_PYTHON and WATER_SCIPY_PATH. See the
[resource record](resources.txt) for the versions used here.

    bash docs/physics-first/r401/replay.sh maps
    bash docs/physics-first/r401/replay.sh traces
    bash docs/physics-first/r401/replay.sh comparisons
    bash docs/physics-first/r401/replay.sh response

Verify 11,712 previous entries, 29 R374 interruption hashes, 634
inputs and 17 result hashes before and after each phase. Require
1,266 prerequisite and 1,298 targeted tests. Reproduce 13 direct
tables and all 243 generated products, including the five new tables
with 16,651 rows and the [figure](contact.png), byte for byte.
Keep the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
