# Checking reference shifts between tracings

[Report](../RING_REGISTRATION.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_registration_check.py) · [Checks](resources.txt)

## The two recorded movements

Keep the five [saved positions](../r387/assignments.csv) on each
side of each map. Their coordinates projected along flight in µm are

    position     0       1       2       3       4
                 center  left    right   down    up
    q            0      −1/2    +1/2    −√3/2   +√3/2.

One tracing t = 5f + b uses facing position f and far position b.
Save one error u_f per facing position and one v_b per far position,
each of magnitude at most h/2. After reuse, add the same shift aₜ
to both positions, with |aₜ| ≤ g. Use these same values everywhere
on the given map. Each of the ten maps has its own unknowns. For
a record i → j the warning sees

    Fₜ = q_f + u_f + aₜ       Bₜ = q_b + v_b + aₜ
    (Fⱼ − Fᵢ, Bⱼ − Bᵢ).

The combined test appends the two signed circulation changes in that
order. Use the [R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
only for evaluating the warning. A warning has no access to absolute
errors, true slowing or labels. There is no probability law on the
errors. Recording leaves the real outlines, flow, velocities,
circulation and estimated slowing fixed.

Compare each alert i → j with each accurate k → l on the same map.
Take the difference of their readings, multiplying **all** the
accurate readings by s before subtraction. Use s = +1 for the saved
order and s = −1 for reversal. Reversing both records together gives
no further comparison.

| Reference | Alert | Accurate | Outside the two groups | Orders |
|---|---:|---:|---|---|
| Pairs | 146 incompatible | 1,023 with two passes | 1,831 others | Either |
| Original | 100 misses | 138 moved passes | Ten references and two unresolved | Original first |

For the original set i = k = 0, s = +1 and u₀ = v₀. Leave this
shared coordinate error free within its bound. The shift a₀ has
the full allowance g. Its contribution cancels from the contrast,
even though it can change both reported movements.

[Input recovery](../../../physics_first/ring_registration_inputs.py)
reconstructs all nine R403 tables including 94 first orders and all
eight R402 tables including 93 first orders. It checks the R395
groups, R397 signs, R398–R399 assignments and exclusions, R400
positions and R401 spacing changes. Preserve the ten 9 mm maps,
widths, placements, point repeats, both origins, 0.500 mm pitch and
correction, signed traversals, support, charges and residuals.

## Why a shift cannot buy a smaller spacing bound

Subtract the far movement from the facing movement. Both reference
shifts vanish. This gives the [R402 spacing change](../r402/REPLAY.md#what-is-recorded)
exactly for the same saved errors. The operation commutes with
reversal. It works for every record at once, with the same circulation
terms. At any g each set of matches, including a disjoint set, must
therefore fit R402 at the same h. Setting g = 0 gives [R403](../r403/REPLAY.md)
exactly. At fixed h increasing g can only add feasible sets.

Adding a constant to every shift on a map leaves all readings
unchanged. If the extreme shifts are L and U, subtracting their
midpoint minimizes the maximum absolute shift and gives (U − L)/2.
Thus the minimum **span** of references needed for any feasible set
is twice its minimum g. This equivalence uses the freedom to shift
the whole reference, including a₀.

## A closed bound for each order

Collect the signed tracing coefficients cₜ by adding −1 at i, +1
at j, s at k and −s at l, including repetitions. Before reference
shifts let the facing and far differences between the two records be
D_f + p_f·u and D_b + p_b·v. The vectors p_f and p_b collect c
by facing and far positions respectively. The true differences
D_f and D_b use the positions above.

To agree in both movements the two differences must first agree
with one another. This is the earlier spacing test. Form its
coefficient vector d from (p_f,−p_b), merging u₀ and v₀ for the known
original. With W = Σ|dᵣ| the first positive spacing bound is

    h = 2 |D_f − D_b| / W.

At equality each coordinate with nonzero coefficient must be at
−sign(D_f − D_b) sign(dᵣ) h/2. Any smaller contribution leaves a
strict gap. Every comparison here has positive h. For pairs the two
coordinate lists are independent. In the original comparison the
starts cancel. A coefficient of the shared center can occur on both
sides only when the two ends use that center on opposite sides.
The ends are moved tracings, so neither can use both centers. The
two contributions to d therefore reinforce in that case. Every
coordinate active in either difference is fixed, as the [order
calculation](../../../physics_first/ring_registration.py) checks.
Unused coordinates may affect an individual reading but leave its
difference from the other record fixed.

Call the resulting signed difference on each side r. Both movements
agree exactly when

    r + Σ cₜ aₜ = 0.

Write T = Σ|cₜ|. The shift term has magnitude at most Tg. For T > 0
the sharp closed bound is g = |r|/T. Choose aₜ = −sign(r) sign(cₜ) g.
For any smaller allowance the remaining gap on each side is at least
|r| − Tg. An identity with T = 0 requires r = 0 and takes g = 0.

For each comparison first minimize h over the allowed orders. Then
minimize g among **all** orders attaining that h. With circulation
use only an order permitting both signs to agree under the full
shared allowance. Missing links stay absent at every g. Never take
one order for movement and the other for circulation.

## A single assignment for several matches

At a map's first h for a test, only the first R402 contacts can
participate. For each subset, intersect the forced coordinate signs.
An opposite pair of signs on one coordinate excludes the subset at
every g. In the combined test require at least one common [R398
product of circulation families](../r398/REPLAY.md#why-both-counts-are-exact).
Each such product supplies an assignment of the 16 terms per section
within four times their recorded costs. Keep both slopes, four
position remainders and ten signed residuals per section. The
[R399 verification](../r399/REPLAY.md) also checks full-range
coverage. Choosing shifts cannot repair a circulation exclusion.

With the surviving coordinates and any such product, shifts are the
only remaining unknowns. If all residuals vanish, zero shifts suffice.
For a single order use the bound above. For every remaining subset
the [joint calculation](../../../physics_first/ring_registration_joint.py)
checks that the shift equations share a common set of unit terms
with identical signs and that the other terms are private to one
equation each. The method would stop on a different pattern.

Let X be the sum of the w shared signed shifts. Equation m has
residual rₘ and pₘ private terms. Each sum of n signed shifts can
take every value between −ng and ng. Thus X must lie in every interval

    [−wg, wg]       and       [−rₘ − pₘg, −rₘ + pₘg].

The intervals have common intersection exactly when every pair
intersects. The largest lower endpoint must lie below or at the
smallest upper endpoint. This gives the least g as the largest of

    |rₘ|/(w + pₘ)        and        |rₘ − rₙ|/(pₘ + pₙ)  for m ≠ n.

Choose X closest to zero in the intersection. Fill the signed terms
up to their bounds until each required sum is reached. Allow the
last term to take an interior value. Substitute both reported
movements on every order. For an independent lower certificate
multiply the shift equations by the stored integers and sum them.
If the resulting coefficients are Cₜ and residual A, then

    |A| ≤ g Σ |Cₜ|.

Each positive bound attains equality with a nonzero right-hand
coefficient sum. At zero, nonnegativity supplies the lower bound.

Enumerate the empty set too. At any g take all subsets whose bound
is at most g. Collapse orders of a common link before counting.
A matching uses no record twice. A cover touches every link, so a
matching and cover of the same size certify the disjoint maximum.
Maximize total links and disjoint links independently over the
subsets. Compute the same quantities for the union of individually
possible links, where the assignments need not agree. The only
possible changes occur at the finite subset bounds. Include equality
at each threshold and carry values forward to the next one.

## The Narrow matches

For pairs with circulation, [R402 link 1](../r402/contacts.csv) on
Narrow compares 17 → 21 with 0 → 23. At h = ⅓ use u₀ = v₂ = v₃ = −⅙
and u₃ = v₀ = v₁ = ⅙ µm, leaving unused terms zero. In the order
facing, far, the readings before reference shifts are

    17 → 21      (√3 − ⅙,  −⅔)
     0 → 23      (√3/2 + ⅙,  −√3/2 − ⅓).

Both differences are √3/2 − ⅓. The shift term is
a₂₁ − a₁₇ − a₂₃ + a₀. Set a₁₇ = a₂₃ = g and a₂₁ = a₀ = −g.
At g = (3√3 − 2)/24 both records give (3√3/4, −½ − √3/4) µm.
Their common change in spacing is √3 + ½ µm. The left panel of
the [figure](registration.png) follows these shifts from zero to
that first g. The original spacing has no special status here.

On Narrow point these are records 1476 and 1223. [R398 family
1 on both sides](../r398/readings.csv) gives common circulation
changes −636.770024851 and −210.223400674 µm²/s after rounding.
Multiply the stored fractions in mm²/s by 10⁶. Use link 82 at
point and 0.1875 mm and link 75 at 0.500 mm. The [slowing values](../r387/assignments.csv)
in the report use point readings in mm²/s. Their decisions stay fixed.

With the original known, compare 0 → 2 with 0 → 18 at h = ¼. Take
u₀ = v₀ = v₃ = ⅛ and u₃ = v₂ = −⅛ µm. Before shifts the movements
are (0, ¼) and (−√3/2 − ¼, −√3/2). The difference on each side
is √3/2 + ¼. Now the correction is a₂ − a₁₈. At g = (1 + 2√3)/8
take a₂ = −g, a₁₈ = g and a₀ = 0. Both give (−g, ¼ − g), retaining
the change in spacing −¼ µm. Changing a₀ within its allowance moves
both records by the same amount. On Narrow point these are records
103 and 119, link 2. Joint family 1 on each side gives 0 and
−240.178569997 µm²/s.

## Why all 29 need half a micrometre

For pairs with movements alone all ten maps first admit spacing
equality at h = ¼ µm. The accurate records are reversed. Write
t for the end of 23 → t when comparing with 11 → 19. Only t = 0
works at g = 0. The complete list of first spacing contacts uses
t = 0, 6, 12 except that Lower point omits 6.

| End t | Residual rₜ in µm | Individual g in µm |
|---|---:|---:|
| 0 | 0 | 0 |
| 6 | +½ | ⅛ |
| 12 | −½ | ⅛ |

On the nine maps with all three choices, one set of coordinate
errors is −⅛ at u₀, u₁, u₂, v₃, v₄ and +⅛ at the rest. The shift
equations are

    aₜ = rₜ + X       with X = a₁₉ − a₁₁ + a₂₃.

For 0 and 6 together take X = −¼ and a₀ = −¼, a₆ = ¼. Set
a₁₁ = ¼, with the remaining shifts zero. For 0 and 12 reverse
the signs and use 12 in place of 6. Each choice needs at least
¼ because the two end shifts differ by ½. Lower point recovers
its two matches here. For 6 and 12 together subtract the equations
to obtain a₆ − a₁₂ = 1. Thus g ≥ ½. Taking a₆ = ½, a₁₂ = −½
and all other shifts zero works for all three. Every selection on
a map shares 11 → 19. One link already attains the disjoint maximum.

| g in µm, closed lower end | Individual over ten maps | Together | Disjoint together |
|---|---:|---:|---:|
| 0 | 10 | 10 | 10 |
| ⅛ | 29 | 10 | 10 |
| ¼ | 29 | 20 | 10 |
| ½ | 29 | 29 | 10 |

The right panel of the [figure](registration.png) uses these
[aggregate levels](aggregate.csv). At g = ⅛ the individual count
has reached 29 while the joint count remains at ten. The blue
dashes and solid green line coincide before this jump and from
½ onward.

## Which known-original matches can coexist?

For movements alone the earlier h is (√3 − 1)/4 µm everywhere.
All records start at tracing 0. The [original endpoint conflicts](../r402/REPLAY.md#why-38-becomes-20)
are still present for every g. Write A = (3 + √3)/8 and
B = (1 + 3√3)/8, both in µm. Here A ≈ 0.591506 and B ≈ 0.774519.

| Miss against pass | Residual | First g | Maps |
|---|---:|---:|---:|
| 14 against 6 | +2A | A | 9 |
| 14 against 18 | +2B | B | 9 |
| 16 against 12 | −2A | A | 10 |
| 16 against 24 | −2B | B | 10 |

Lower point has only the two using 16. On each other map every
row using 14 conflicts with every row using 16. For instance 14
against 6 and 16 against 12 require opposite errors at u₂ and v₁.
At A there are 19 individual matches but at most one per map at a
time. At B both rows for the same miss work together. For 14 take
a₁₄ = −B, a₁₈ = B and a₆ = 2A − B. This last shift is strictly
interior. For 16 take a₁₆ = B, a₂₄ = −B and a₁₂ = B − 2A.
Use the corresponding saved coordinates in [subsets](subsets.csv).
The joint limit rises from ten to 20 and the disjoint limit stays
at ten. The 38 individual matches at B include 19 individually
disjoint links.

## All maps with signed circulation

Use each map's own first h here. Widths are in mm and all bounds
are in µm. Letters P and O stand for (3√3 − 2)/24 and (1 + 2√3)/8
respectively. A zero shift means the earlier R402 first contacts
already work with both movements. All matches listed on any one
row for a given problem hold together without record reuse as soon
as the displayed g is reached. The original column lists the two
ends after the common start. In pairs the accurate record is shown
in its agreeing orientation.

| Placement and widths | Pair h | Pair g | Pairs | Original h | Original g | Original ends |
|---|---:|---:|---|---:|---:|---|
| Lower point | √3/2 | 0 | 7 → 23 against 8 → 21 | √3 | 0 | 4 against 3, 9 against 8, 14 against 13 |
| Lower 0.500 | √3/2 | 0 | Same plus 13 → 17 against 11 → 18 and 17 → 23 against 18 → 21 | √3 | 0 | Same plus 19 against 18 |
| Upper point and 0.500 | — | — | None | — | — | None |
| Narrow point, 0.1875 and 0.500 | ⅓ | P | 17 → 21 against 0 → 23 | ¼ | O | 2 against 18 |
| Wide point, 0.46875 and 0.500 | ½ | 0 | 13 → 17 against 23 → 12 | √3/2 | 0 | 2 against 22 and 4 against 24 |

At their own first h the eight eligible maps start with seven pair
matches or 13 original matches. The three Narrow maps add one each
to reach ten or 16. At the **earliest h across maps** only Narrow
contributes. All three matches in each problem appear at once.
Neither Upper map has any signed link for either problem.

## Coverage beyond the first ties

For each opposite-group comparison fix h separately at its own first
spacing bound in the corresponding test. Exclude missing links from
the finite columns. A positive g is needed exactly when the earlier
R403 threshold is larger than the R402 threshold.

| Problem and test | Compared | Finite | Zero shift suffices | Positive shift required |
|---|---:|---:|---:|---:|
| Pairs, movements | 14,925 | 14,925 | 1,067 | 13,858 |
| Pairs, combined | 14,925 | 377 | 177 | 200 |
| Original, movements | 1,380 | 1,380 | 472 | 908 |
| Original, combined | 1,380 | 49 | 40 | 9 |

Of 29,850 pair orders, 2,014 have tracing weight two and 27,836
have weight four. All 1,380 original orders have weight two.
For movements alone 984 pairs tie in order at the first h. Of these,
570 still tie in g, 201 favor the saved order and 213 favor reversal.
For example on Lower point compare 9 → 23 and 12 → 24. The first
h in either order is (1 + 3√3)/6. In the saved order g is
(3√3 − 5)/24 ≈ 0.008173, against 1/12 ≈ 0.083333 in reverse.
See [assignments 905 and 906](witnesses.csv). No signed circulation
link exists for these two records.

Of the 292 subsets, 40 are empty and 171 others are feasible.
The remaining 81 require opposing saved coordinates. These include
36 pairs, 36 triples and nine quadruples in the original problem.
In 37 feasible sets two equations give the sharp lower certificate.
All are in the movement-only pairs problem. The 95 map levels
include zero even where no contact exists. There are no open gaps
in these finite bounds.

## Reading the tables

Each case and width_mm identifies a map. Zero denotes the point
reading. The position test uses both movements. Combined adds both
signed circulation changes. The order same preserves the saved
orientation. The order both reverses every change of the accurate
record. Alert and accurate refer to [R395 record numbers](../r395/readings.csv).
A circulation_link is a local [R398 link](../r398/links.csv).

A length with suffixes x, z and den means (x + z√3)/den µm in
lowest terms. The um column rounds to nine places by integer square
root. No halfway ties occur because an irrational part rules out
a tie and the rational denominator divides 3 × 10⁹ after reduction
on the 1/192 µm lattice. Compare signs and squares of integers
exactly. No displayed number chooses a match.

- [Orders](orders.csv) gives the first h and residual r for each
  order, the tracing weight T and the least g there. At_h marks
  a minimum h for movements alone. At_both marks the best (h,g)
  among those orders. Only an order eligible for circulation has
  a circulation link here.
- [Witnesses](witnesses.csv) supplies the saved errors, shifts
  and two common readings for every order. The same four endpoints
  in the same order and problem can recur on different maps. Each
  order row references one of 3,290 distinct constructions. Sharing
  the formula places no constraint across maps.
- [Thresholds](thresholds.csv) gives the minimum pair (h,g) for
  each test on each comparison. Spacing_orders lists all earliest
  orders by h. Position_orders retains the ones attaining the least
  g at that h. Blank combined fields preserve missing links.
- [Contacts](contacts.csv) keeps every R402 first order at the
  map's own first h, including ones needing more than the first g.
  First marks every tie at the least g. Contact and link numbers
  restart per problem, map and test. Link keeps the earlier local
  number. First and second list the tracing numbers in saved order
  for records A and B. Facing and far are the common signed movements
  in A's order.
- [Subsets](subsets.csv) enumerates every selection of contacts.
  Bit j−1 of mask selects contact j. Products lists all facing/far
  circulation family pairs that admit this selection in the combined
  test. Opposed lists coordinates forced to both endpoints. A blank
  g excludes the selection for all shifts. Multipliers apply in
  ascending contact order. The matching and cover refer to the graph
  of selected links even for excluded selections.
- In all three assignment tables, minus and plus set the coordinates
  u and v to −h/2 and +h/2. Tracings lists the indices of nonzero
  shifts. For each index in turn use the corresponding shift_x and
  shift_z entries and common shift_den. Unlisted values are zero.
  The empty selection needs no assignment.
- [Levels](levels.csv) gives every distinct finite subset threshold
  and zero. The individual graph has individual links, with separate
  giving its disjoint maximum. Links and matching use R402 link
  numbers. Cover columns list R395 records. Joint_links counts the
  most links under one assignment. Joint_disjoint counts the most
  without record reuse. The two masks select attaining subsets,
  maximizing the other score in case of ties.
- [Summary](summary.csv) reports each map at its first h. Compared,
  eligible and zero refer to the complete set of comparisons on
  that map at **their own** h. Zero counts those needing no shift.
  The first_ counts use the map's earliest g at the map's first h.
  Recover_links and recover_disjoint give the least g reaching the
  respective R402 maxima, shown with prior_ prefixes. Missing maps
  have zero counts and no onset or recovery bound.
- [Aggregate](aggregate.csv) and [totals](totals.csv) sum over
  independent maps at the same g. Scope first uses only maps
  attaining the earliest h across maps. Scope own fixes each
  available map at its own first h. Maps counts contributing maps.
  Compared, eligible and zero in totals still count all comparisons.

## Independent checks

[Method tests](../../../tests/test_ring_registration.py) cover the
signed orders, changed and unchanged references, an arbitrary common
translation, free original shift, shared endpoints that cancel or
double, zero spacing, interior shifts, incompatible coordinates,
separate maxima, exact rounding, refusal of unsupported geometry
and deliberately broken certificates. For 125 systems of three
differences, compare the joint bound with half the span of their
true coordinates.

[Archive tests](../../../tests/test_ring_registration_archive.py)
use the standard library and independent archive readers. Rebuild
the movement differences from the actual horizontal and vertical
offsets. As in [R403](../r403/REPLAY.md#independent-checks), project
all coordinate corners, factoring into the two sets of 32 choices
with equal center signs for a known original. At the first h the
spacing equality supports this box. Its entire face is the convex
hull of the attaining corners. Verify that all such corner images
give a single residual on the diagonal. Enumerate reference signs
on the **distinct tracing numbers** to find the available range.

Enclose √3 between R/D and (R+1)/D, with D = 10¹⁹ and
R = 17320508075688772935. Check by squaring. For 1 ≤ z ≤ 8192
both products with z have the same floor. This suffices to order
the saved lengths with coefficient magnitudes at most 4096 on a
common lattice in units of 1/192 µm. Check both enclosing ends
for rounding and for the assignments in all 31,230 orders.
Recover the 16,305 comparisons, missing links, both order minima,
and the R403 zero-shift limit.

For each of the 292 subsets independently intersect R402 winning
corners and evaluate the signed circulation changes on all applicable
family products. Form the image of every corner of the distinct
reference shifts in the space of movement differences. Try all
multipliers −1, 0, 1 per equation. The largest ratio of absolute
weighted residual to maximum absolute weighted corner response
is a lower bound by linearity throughout the shift box. Verify the
supplied multipliers against the corner image. Sufficiency follows
by direct substitution of the saved shifts, including interior
values. This argument needs no assumption on the form of the shared
terms and no claim that small multipliers solve other problems.

Regroup **all** readings at each feasible nonempty construction.
For pairs identify a tuple with its simultaneous negative. Each
bin contributes the product of the two group sizes in links and
the smaller size in disjoint matches. Independently try every
subset of links for disjointness, verify each matching and cover,
then check every level, first tie and earliest recovery in both
aggregations.

## Clean replay

Run these commands separately in order from a fresh export with
disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. The [driver](replay.sh) sources the [common
definitions](../r387/phases.sh). Use WATER_PYTHON, WATER_PLOT_PYTHON
and WATER_SCIPY_PATH to override the local paths if necessary.
See [resources](resources.txt) for the environments and timings.

    bash docs/physics-first/r404/replay.sh maps
    bash docs/physics-first/r404/replay.sh traces
    bash docs/physics-first/r404/replay.sh comparisons
    bash docs/physics-first/r404/replay.sh response

Verify 13,730 prior entries, 29 R374 interruption hashes, 696 inputs
and 22 result hashes before and after each phase. Require 1,357
prerequisite and 1,385 targeted tests. Reproduce 13 direct tables
and all 272 R379–R404 products byte for byte, including nine new
tables with 51,375 data rows and the [figure](registration.png).
The [optional signal observer](../../workflow/REPLAY_SIGNALS.md)
runs separately around each phase. Keep raw logs local. Preserve
the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
