# Equal final reports on a fixed decimal scale

[Report](../RING_DISPLAY.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_display_check.py) · [Checks](resources.txt)

## From a drawing to a report

[Rebuild](../../../physics_first/ring_display_inputs.py) all six
[R408 tables](../r408/REPLAY.md) before testing final precision.
Preserve the [R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
and every earlier assignment, exclusion and check. There are 146
incompatible pairs and 1,023 pairs of passes. Against the known
original there are 100 misses and 138 moved passes. Exclude the
1,831 other pairs, two open readings and ten unchanged references.
Labels and true errors identify comparisons for testing. Neither
may be supplied to the warning.

An [order](../r405/orders.csv) compares records on one map. Use
both directions of the accurate record for pairs. Reversing it
reverses both movements and both signed circulation changes.
With a known original each record starts at drawing 0 and runs
forward. The position test uses 29,850 pair orders and 1,380 with
a known original. The combined test keeps only the 377 and 49
respectively that admit agreement of both signed circulation
changes under the [existing common terms](../r397/REPLAY.md).
Keep the [R398 assignments](../r398/readings.csv) and [R399
exclusions](../r399/REPLAY.md). No rounding of these changes or
new velocity errors. Each comparison may have its own witness.

All lengths are in µm. Use the [same two image rulers](../r407/REPLAY.md#why-the-components-can-be-compared-separately)
at zero reference drift. With 0 < δ ≤ 1 and phases φₓ and φ_z
in [0, δ), save each s ∈ {−1, 0, 1} at the nearest mark on its
axis, sending half ties to the higher mark. Hold phases fixed
on both sides and across all drawings on that map. Reuse the
marked original. For signed differences of u horizontal and v
vertical steps, the exact movement along flight is

    m = δ (u + √3 v)/2.

The final report is q times the nearest integer to m/q, with
q = 1/10 or 1/100. At a half tie choose the even integer. Thus
m and −m have opposite display codes even at a half tie. A match
requires equal codes on the facing side **and** equal codes on
the far side. It is possible only if each difference is at most q.
Equality deserves a check because two opposite ends of an even
code's interval can yield that same code.

## Screening without losing a tie

The [R408 bound](../r408/REPLAY.md#how-far-down-to-search) gives a
gap of at least (√3 − 1)/2 − (1 + √3)/24 > 0.1 for 0 < δ ≤ 1/24.
It also gives the exact infimum for each of the 3,290 geometries
over all allowed δ and phases. These infima are never attained.
The smallest is (2 − √3)/4 > 0.01. This eliminates all hundredth
matches. Only ten geometries have infimum below 0.1. They account
for 38 pair orders and 58 with the original known.

For each of these ten geometries examine all 300 [mark patterns](../r408/bands.csv).
Inside the open increment range of a pattern, let c be the larger
absolute difference between the two facing rates and the two far
rates. A rate is m/δ. Intersect the open range with 1/24 < δ ≤ 1
and cδ ≤ q. The 42 surviving [candidates](candidates.csv) have
different x and z gap patterns in every case. Equal phases give
identical patterns on both axes because the input levels are the
same. This rules out **all equal-phase choices**, including zero
offsets and any halfway tie.

For each of the four signed rates s, list the breakpoints strictly
inside the candidate interval,

    δ = (n + ½) q / |s|,   n = 0, 1, 2, …

A zero rate is constant. For each included endpoint and each
interior breakpoint evaluate all four display codes exactly.
Each open gap between breakpoints has constant codes, so one
interior sample suffices. Arithmetic in the basis 1, √3 uses
integers and exact denominators. No float determines a boundary,
code, order or inclusion. [Implementation](../../../physics_first/ring_display.py)

The [event table](events.csv) has 148 open intervals and 136
points. Of the points, 106 have at least one exact tie. The ties
column lists the indices of tied readings, numbered from zero
in facing A, far A, facing B, far B order. In all, 44 intervals
and 52 tie points match. Joining adjacent matches of the same
geometry, pattern and code pair gives 44 [windows](windows.csv).
No isolated match or missing interior point remains.

## The three pair ranges

Use [Wide order 22246](../r408/REPLAY.md#the-wide-pair), 13 → 17
against 23 → 12. Orders 25396 and 28336 repeat this on the other
two Wide maps. The signed circulation links have product codes
2/1, 2/1 and 3/1. For patterns 291 and 297 write

    a = (1 + √3)/2,   b = (2√3 − 1)/2.

The facing readings are −aδ and −bδ. Both far readings are aδ.
For a common display of magnitude n/10 the increment must satisfy

    (2n − 1)/(20b) ≤ δ ≤ (2n + 1)/(20a).

Both inequalities are strict when n is odd. Intersecting with
the allowed patterns leaves exactly three choices.

| Facing and far | Lower end | Upper end | Included ends | Patterns |
|---|---|---|---|---|
| −0.7, +0.7 | (13 + 26√3)/110 | (−3 + 3√3)/4 | Neither | 291 |
| −0.8, +0.8 | (3 + 6√3)/22 | (−17 + 17√3)/20 | Both | 291 |
| −0.9, +0.9 | (17 + 34√3)/110 | (−19 + 19√3)/20 | Neither | 291, 297 |

At δ = 0.54 pattern 291 requires φₓ in (0.19, 0.27] and φ_z
in (0.27, 0.35]. The two arrow pairs each report (−0.7, +0.7).
At two decimals the reports are (−0.74, +0.74) and (−0.67, +0.74).
At δ = 0.501 the smaller gap does not yield a shared tenth.
[Wide controls](wide.csv)

Movements alone also admit geometry 2533, 9 → 21 against 6 → 23.
The same ranges work after interchanging the sides, with codes
of opposite signs to the Wide example. Its patterns are 289 for
the first two ranges and 289 or 298 for the third. Geometry 1216
occurs on ten maps, 2533 on nine. Only the three Wide comparisons
of geometry 1216 retain signed links.

**Why do 19 other close pair orders fail?** In geometry 1212,
13 → 17 against 21 → 12, the facing magnitudes are aδ and bδ.
The far magnitudes are aδ and 3δ/2. Both sides could agree only
if all three magnitudes gave the same display. The extremes differ
by (2 − √3)δ, greater than 0.1 for δ > ½. Geometry 2523 interchanges
the two sides of this argument. These two geometries occur on ten
and nine maps respectively. Looking only at the larger of the two
gaps misses this obstruction.

## With the original known

The 58 candidate orders involve six geometries. Each can match
on the two movement displays in all three ranges below. **None**
also has a signed circulation link. The first range is attained
at its lower bound. The magnitude columns give the two competing
values on a side that changes. Final ties to even are essential.

| Absolute display on each side | Two magnitudes | Lower end | Upper end | Included ends |
|---:|---|---|---|---|
| 0.6 | 3δ/2 and √3δ | 11/30 | 13√3/60 | Both |
| 0.5 | δ and √3δ/2 | 3√3/10 | 11/20 | Neither |
| 0.6 | δ and √3δ/2 | 11√3/30 | 13/20 | Both |

For example, on the Lower point map compare 0 → 14 with 0 → 12
at δ = 11/30. Both facing positions are right. The far positions
are up and right respectively. In pattern 276 the positive x gap
is three steps and the positive z gap two. With horizontal phase
0.20 and vertical phase 0.15, the right reading is 0.55 and the
up reading 11√3/30. Both display as +0.6. The facing readings
also display as +0.6. This order is 29916. Pattern 282 also works.

## Reading the tables

- [Candidates](candidates.csv) give exact increment constraints
  from the gap test before display rounding. The steps for each
  record are facing x, facing z, far x, far z, after reversal.
- [Events](events.csv) and [windows](windows.csv) use integer
  display codes. Multiply by 10 to the power minus digits to
  recover µm. Exact length columns encode (x + z√3)/den. The
  suffix um gives a decimal illustration. The flags left and right
  tell whether the endpoints lo and hi belong to the interval.
- In each window the sample increment has phase arcs (lo, hi]
  in coordinates relative to the saved zero. Read these modulo δ.
  At any other increment in that window use the gaps h, k from
  the corresponding candidate, separately on each axis. The full
  arc is (max(V) − δ/2, min(V) + δ/2] modulo δ for
  V = {hδ − 1, 0, 1 − kδ}. A valid joint phase is any point in
  the product of these two arcs.
- [Orders](orders.csv) list all 96 candidates surviving the
  geometry screen, including failures. The endpoints are the
  original assignments before reversal. For “both”, exchange the
  two endpoints of record B. Join the window numbers to read all
  possible increments and phase patterns. The other orders in
  [R405](../r405/orders.csv) fail the gap screen.
- [Summary](summary.csv) counts each order once and also counts
  distinct alert and accurate record pairs regardless of order.
  Each of 88 scopes gives one map or the pool of within-map
  comparisons. Distinguish “no link” on Upper from “separated”.
  [Ranges](ranges.csv) gives the union over matching orders in
  each scope. Counts at the sample increment refer to orders that
  can match individually. They need not use the same offsets.

## Read a specific report

The [reader](../../../physics_first/ring_display_query.py) uses
only the standard library, R405 orders and their endpoints. It
calculates the displayed records directly. It never looks up the
precomputed matching windows. It accepts a fraction, a decimal
or three integer coefficients x z den for an exact length. Fix
either or both phases or allow all offsets. A specified order
also prints its nonmatching readings. The default selects pairs
with signed circulation required and one decimal place.

    python -BS -m physics_first.ring_display_query --increment .501 --x .2495 --z .2515 --order 22246
    python -BS -m physics_first.ring_display_query --increment .54 --x .23 --z .31 --order 22246
    python -BS -m physics_first.ring_display_query --increment .54 --x .23 --z .31 --order 22246 --digits 2
    python -BS -m physics_first.ring_display_query --increment .54 --x 0 --z 0
    python -BS -m physics_first.ring_display_query --increment 3 6 22
    python -BS -m physics_first.ring_display_query --increment 11/30 --problem original --measurement position --limit 1

## Independent checks

The [archive tests](../../../tests/test_ring_display_archive.py) use
only earlier independent readers and the standard library. Rebuild
the two groups for both references, both possible directions where
allowed, signed links, per-side assignments and geometry keys. Use
the R387 raw tracing positions. Repeat the gap screen at both
[R408 bounding roots](../r408/REPLAY.md#independent-checks), even
for geometries ruled out by the stored infima. Check the small
increment tail independently. The candidate sets must agree.
The [method tests](../../../tests/test_ring_display.py) additionally
test a full-width tie and a singleton between two open ranges.

For each candidate, solve for every possible **display code**
on each side separately. Absolute true movement is at most √3.
The coordinate grid changes it by at most (1 + √3)/2 since δ ≤ 1.
Thus integer codes −40 through 40 more than cover the tenths.
Hundredths were already excluded. For component differences u, v
and tenths code n, invert both ends of the code interval. The two
increment bounds in increasing order come from the two values

    (2n ± 1)(u − v√3) / (10(u² − 3v²)).

An identically zero rate can only report zero. Include half ties
only for even n. Intersect the two recording intervals on each
side, then both sides and the full image pattern constraint.
This independent calculation must recover every match and every
exclusion without using the production breakpoint sweep.

Also regenerate the event list, evaluate both sides of every
crossing and each included tie directly. Reduce √3 squared to 3
before substituting the rational bounds and applying the standard
library's exact rounding of fractions. This preserves exact
half ties involving irrational increments. Check every candidate,
event, match, excluded endpoint and decimal at both bounds.
Reconstruct the phase arcs from raw distances to marks at every
window sample. These increments exceed ⅓, so indices −6 through
6 suffice. Check each phase breakpoint, both seams and every
open phase interval. Verify all orders and counts. For the unions
test each endpoint of the inputs and outputs, and a point in
each intervening interval.

## Clean replay

Use a fresh disk export of the repository root and run the following
commands separately in order. Keep one numerical thread, 1,536 MiB
address space and 420 s per command including the outer limit for each
phase. The [driver](replay.sh) uses the [shared setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the interpreter and library paths if needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw output local.

    timeout 420 bash docs/physics-first/r409/replay.sh maps
    timeout 420 bash docs/physics-first/r409/replay.sh traces
    timeout 420 bash docs/physics-first/r409/replay.sh comparisons
    timeout 420 bash docs/physics-first/r409/replay.sh response
    timeout 420 bash docs/physics-first/r409/replay.sh rounding

Before and after each phase verify 17,535 earlier entries, 29 R374
interruption hashes, 803 bound inputs and 20 result hashes. Require
1,524 prerequisite and 1,556 targeted tests. Recover the seven R375
and six R376 direct tables. Compare 310 generated files byte for
byte, from R379 through R409. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R408 and the seven
new tables with 648 data rows and [the figure](display.png).
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
