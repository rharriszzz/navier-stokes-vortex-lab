# Two limits on the reference shifts

[Report](../RING_MISMATCH.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_mismatch_check.py) · [Checks](resources.txt)

## What is observed?

[Recover](../../../physics_first/ring_mismatch_inputs.py) the
[seven R417 tables](../r417/REPLAY.md), their 2,052 data rows
and earlier controls. Compare two possible explanations of
one record on one map. In a the two estimates cannot both
lie within 1% of the same slowing. In b both estimates
are accurate. For each of the ten velocity maps retain the
five positions on each side, g = 0, reuse, known mark spacing
0 < δ ≤ 1 µm and nearest marks with ties up. Each explanation
uses one fixed grid. The outline levels have one common
vertical phase within that explanation. The regimes for
the horizontal phase are reported separately.

The 146 incompatible and 1,023 accurate pairs yield 14,925
same-map comparisons and 29,850 orders. For the second
order reverse both movements and both signed circulation
changes of b. With a known original use only the order
starting at 0. The 100 misses and 138 moved passes give
1,380 same-map comparisons. Keep 1,831 other pairs, two
open readings and ten unchanged originals outside these
groups. Combined measurements also require agreement on
both signed circulation changes with a [common numerical
assignment](../r397/REPLAY.md) per comparison. This gives
377 eligible pair links and 49 against known originals.
Keep the original velocity data and numerical allowances.

With vertical phase φ use m(z) = floor((z − φ)/δ + ½).
At each side j, the displacement of the center from its
own zero is −sⱼ and stays fixed through redrawing. Save
the four signed movements and the starting counts

    m(z_f) − m(−s_f),     m(z_b) − m(−s_b)

or just the first count minus the second. Here f denotes
facing and subscript b denotes far. Optionally include the
ordered counts across the reference gaps −1 − sⱼ to −sⱼ
and −sⱼ to 1 − sⱼ for both sides. All lengths are in µm.
No true positions, errors, signed shifts or class labels
are available to the warning.

The new condition is the second of the two closed bounds

    |s_f|, |s_b| ≤ ρ ≤ δ/2,       |s_f − s_b| ≤ η ≤ δ.

The center shifts are signed lengths. Use the unwrapped
difference even when its magnitude exceeds half a spacing.
Require the same pair of shifts in both explanations
(common) or allow each explanation its own pair under
these limits (separate). A possible conflict requires
existence of a match within the stated bounds.

## First bounds

The [six surviving geometries](../r416/geometry.csv) require
⅔ < δ < 1. There are no conflicts against an identified
original. For correctly located centers write K for the
absolute difference between the two explanations in their
starting height differences. K = 1 in 177, 481, 1425 and
1577, K = 2 in 22 and 1893.

Write w = 1 − δ and L = 3δ − 2. Each finite entry gives
the **two infima (R, M)** in µm. A conflict occurs exactly
when **ρ > R and η > M**. Neither infimum is attained.
A dash means no conflict under any allowed bounds.
The answers are the same whether saving both starts or
their signed difference.

| Shifts | Gaps | Spacing inside (⅔, 1) | K = 1 | K = 2 |
|---|---|---|---|---|
| Common | No | All | (0, 0) | — |
| Common | Yes | δ ≤ ⅘ | — | — |
| Common | Yes | δ > ⅘ | (w, 2w) | — |
| Separate | No | All | (0, 0) | (w, 0) |
| Separate | Yes | δ < ⅘ | (min(w, L)/2, min(w, L)) | (max(w, L), 2δ − 1) |
| Separate | Yes | δ = ⅘ | (0.1, 0.2) | — |
| Separate | Yes | δ > ⅘ | (w/2, w) | (2w, 2w) |

Thus a small bound on the difference alone can suffice
even when ρ = δ/2. For K = 1 with separate shifts and the
gaps, M reaches ¼ µm at δ = ¾ µm and tends to zero at both
ends of the open range. A **single positive** difference
bound cannot protect all these spacings. For K = 2, M
approaches 0.6 µm from the left of ⅘ and 0.4 µm from the
right. At ⅘ itself R reaches the maximum permitted radius,
so the two-step conflict is impossible.

### Where the two bounds come from

Use the [R417 cells and assignments](../r417/REPLAY.md#from-mark-indices-to-intervals).
Measure lengths in units of one step, with

    x = w/δ,      y = ρ/δ,      z = η/δ.

Use phase representatives in (−½, ½]. The outline patterns
are A for the incompatible pair and B or C for the accurate
pair. The corresponding cells are A = (x−½, ½−x],
B = (−½, x−½], C = (½−x, ½]. Their lower and upper gap
counts are (1, 1), (1, 2), (2, 1). On each side the lifted
target interval is the reference cell translated by the
integer n = m(0) − m(−sⱼ). If the gaps are omitted, use
(−½, ½] translated by n. Include only assignments that
agree on the retained starting information. Reversal of
both records adds the same signed movements to the starts,
so the conditions are unchanged.

In one explanation write θ for its normalized outline phase,
u_f and u_b for its normalized shifts, and (lⱼ, hⱼ] for its
two lifted intervals. From

    l_f < θ + u_f ≤ h_f,       l_b < θ + u_b ≤ h_b

we need z > l_f − h_b and z > l_b − h_f. Take the maximum
of all four such lines from the two explanations. Every
assignment also needs the [R417 absolute bounds](../r417/REPLAY.md#eliminating-shifts-and-phases).
The strict inequalities arise from half-open cells even
though the measurement bounds are closed.

For **separate** shift pairs these tests suffice on each
path. First select any interior phase from the permitted
R417 interval. The feasible shifts on each side form
the intersection of (lⱼ−θ, hⱼ−θ] with [−y, y]. Denote its
endpoints by aⱼ, bⱼ. Both intervals have positive width.
The two new inequalities give

    a_f < b_b + z,       a_b < b_f + z.

Clipping to [−y,y] preserves these inequalities because
each clipped interval has positive width and z > 0.
Pick u_f strictly between max(a_f, a_b−z) and
min(b_f, b_b+z). Then pick u_b strictly between
max(a_b, u_f−z) and min(b_b, u_f+z).

For **common** shifts the new lower bounds remain necessary.
A separate construction proves sufficiency for the minimum.
In every finite common case, M = 2R. Given ρ > R and η > M
apply the R417 common construction with radius min(ρ, η/2).
This exceeds R and automatically forces the difference to
stay within η. No assumption about independent shift choices
enters that argument.

### Checking the minimum over all assignments

In principle one assignment could minimize R and a different
one M, leaving a tradeoff. The [implementation](../../../physics_first/ring_mismatch.py)
checks that one path realizes both lower bounds. On each
of 32 [cases](../r417/cases.csv), retain only paths feasible
under the absolute half-step limit. Add the crossings of
all difference lines and the proposed formulas to the
earlier exact spacing cuts. The order of the affine terms
cannot change between successive cuts. Compare both
coefficients on each open interval, values at each interior
cut, and availability of any solution. Check each winning
pair against every feasible assignment and verify 0 ≤ M ≤ 2R.
In particular η ≥ 2ρ recovers R417 and η = 0 recovers
the [R416 common baseline](../RING_BASELINE.md).

[Paths](paths.csv) links the 520 [assignments](../r417/paths.csv)
to their mismatch lines, with each coefficient pair
constant,slope separated from the next by a space. Lines
dominated at both ends of [0, ½] can be discarded from
a maximum. [Bounds](bounds.csv) uses 400 open intervals
and singletons in x. In 236 of these a solution exists.
Subscripts c and m give constant and slope in normalized
units. The two thresholds in µm are for the stated sample
spacing 1/(1+x). Blank means no solution. The driver checks
both exact boundaries and four interior or maximum choices
of the two allowances for each feasible piece.

## Independent feasibility test

The [archive checks](../../../tests/test_ring_mismatch_archive.py)
assign vertices to zero, each outline phase and the negatives
of the shifts. Share the two shift vertices in common mode.
Use edges for the phase cells and lifted intervals as in
[the earlier graph](../r417/REPLAY.md#independent-controls).
Join the two shift vertices for each explanation with an
edge in **each direction** at cost z. This enforces the
closed bound on their actual difference. Retain the closed
cost y to and from zero for each shift.

Sum every simple directed cycle, tracking strict edges.
In half-step units each cycle condition reads

    a + b x + k y + j z ≥ 0

with strict inequality if any edge is strict. Both k and j
are nonnegative. The cycle test is sufficient by subtracting
a sufficiently small common positive amount from all strict
edge costs and using shortest distances. The finite simple
cycles containing a strict edge have positive slack before
that change.

The audit checks **whole open intervals** as well as
singletons. Substitute the saved line for y and set z to 1.
The conditions are now affine inequalities on x. Intersect
their solution intervals with the proposed spacing piece,
retaining every endpoint convention. The intersection must
be empty for each path. Repeat with y = ½ and z set to its
saved line. For excluded cases use both maximal allowances.
Check omitted assignments at both maxima across the full
open spacing range.

To establish sufficiency, substitute **both** lower lines
into the cycles for the indicated path. At both endpoints
of each piece every residual is nonnegative. For a strict
cycle with k = j = 0 the residual cannot vanish at both
endpoints, which also covers a singleton. Thus every strict
cycle is positive throughout the piece after increasing
both bounds by any positive amounts in range. This uses no
phase or shift construction from the production code.

## Counts and observations

[Results](results.csv) splits the mismatch axis [0, δ] for
each of the 228 [radius intervals and points](../r417/results.csv).
The prior column names the R417 row. Use the two symbolic
limits for other spacings. Each open mismatch interval and
each endpoint has its own row, 796 altogether. [Witnesses](witnesses.csv)
lists 1,072 constructions at the stated samples, one per
surviving geometry per row. The difference columns are
s_f − s_b. Use −s for physical center displacement.

The [groups](groups.csv) match the earlier 264 selections
byte for byte. Each entry below gives the number of possible
comparisons followed by the maximum with no record used
twice. These individual possibilities need not coexist.
In the table, x refers to horizontal alignment.

| Surviving values of K | Position, x hidden | Position, x known | With circulation, either x |
|---|---:|---:|---:|
| None | 0 / 0 | 0 / 0 | 0 / 0 |
| 1 | 36 / 30 | 16 / 10 | 3 / 3 |
| 1 and 2 | 56 / 30 | 36 / 10 | 3 / 3 |

Each comparison has a single matching order. A known
horizontal phase eliminates 481 and 1577. Both Upper maps
lack signed links. The [records and orders](../r414/orders.csv)
retain the identifiers and assignments. The matching column
gives disjoint orders. The cover columns list records touching
every comparison with total size equal to the matching.
The earlier subset search and certificate checks rerun.
Direct absolute marks check the two starts, reversal, gap
counts, difference and both displacement limits.

### Narrow at the boundary

On orders 13285, 16435 and 19375 the incompatible pair
15 → 23 and the accurate pair 0 → 23 can give matching
signed circulation changes. Set δ = 0.8, ρ = 0.101 and
η = 0.201 µm, with separate possible shifts. The horizontal
phase may be zero. The following values are exact in µm.

| Explanation | Vertical phase | Facing shift | Far shift | Signed difference |
|---|---:|---:|---:|---:|
| Incompatible | 0.1495 | 0.07575 | −0.02525 | 0.101 |
| Accurate | 0.5 | −0.1005 | 0.10025 | −0.20075 |

Both give starting heights (−1, 0) and movements
(0, 2, 0, −1). The facing reference counts are (2, 1),
the far counts (1, 1). At η = 0.2 or ρ = 0.1 no placement
can make these readings agree. Dropping the gaps allows
a match for every strictly positive pair of bounds.
[Narrow](narrow.csv) includes 252 endpoint and nearby
checks, with and without gaps, at 0.75, 0.8 and 0.9 µm
spacing. [Method tests](../../../tests/test_ring_mismatch.py)
probe both sides of each change in formula, the half-step
control and the unwrapped signed difference.

## Reader

Run the [standard-library reader](../../../physics_first/ring_mismatch_query.py)
from the repository root. It recovers comparison orders
from R405. Supply decimal or fractional lengths in µm.
The default allows separate possible shifts with ρ = δ/2.
It keeps both starting heights, the ordered gap counts on
both sides and signed circulation. Without a mismatch bound
the reader lists all ranges. With one it gives examples,
also printing the omitted fields. The reported difference
is signed, but the supplied bound is on its magnitude.

    python -BS -m physics_first.ring_mismatch_query --increment .8
    python -BS -m physics_first.ring_mismatch_query --increment .8 --radius .1 --mismatch .8
    python -BS -m physics_first.ring_mismatch_query --increment .8 --radius .101 --mismatch .2
    python -BS -m physics_first.ring_mismatch_query --increment .8 --radius .101 --mismatch .201 --order 13285 --horizontal known
    python -BS -m physics_first.ring_mismatch_query --increment .8 --mismatch .001 --omit-gaps --order 13285
    python -BS -m physics_first.ring_mismatch_query --increment .8 --mode common --measurement position
    python -BS -m physics_first.ring_mismatch_query --increment .9 --mode common --mismatch .201
    python -BS -m physics_first.ring_mismatch_query --increment .9 --measurement position
    python -BS -m physics_first.ring_mismatch_query --increment .9 --measurement position --order 22 --keep difference --radius .201 --mismatch .201
    python -BS -m physics_first.ring_mismatch_query --increment .7 --measurement position --horizontal known
    python -BS -m physics_first.ring_mismatch_query --increment 3/4 --measurement position --omit-gaps
    python -BS -m physics_first.ring_mismatch_query --increment 2/3 --measurement position
    python -BS -m physics_first.ring_mismatch_query --increment .8 --problem original

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r418/replay.sh maps
    timeout 420 bash docs/physics-first/r418/replay.sh traces
    timeout 420 bash docs/physics-first/r418/replay.sh comparisons
    timeout 420 bash docs/physics-first/r418/replay.sh response
    timeout 420 bash docs/physics-first/r418/replay.sh rounding
    timeout 420 bash docs/physics-first/r418/replay.sh recording
    timeout 420 bash docs/physics-first/r418/replay.sh starts

Before and after each phase verify 25,697 earlier entries, 29 R374
interruption hashes, 991 bound inputs and 19 result hashes. Require
1,796 prerequisite and 1,825 targeted tests. Recover seven R375
and six R376 direct tables. Compare 380 generated files byte for
byte from R379 through R418. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411–R415. Starts covers R416–R418 with the six new
tables, 3,304 data rows, [figure](mismatch.png) and expanded tests.
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
