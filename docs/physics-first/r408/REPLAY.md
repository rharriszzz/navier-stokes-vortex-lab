# Smallest gap between two movement records

[Report](../RING_CLEARANCE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_clearance_check.py) · [Checks](resources.txt)

## Which readings are compared?

[Recover](../../../physics_first/ring_clearance_inputs.py) the six
[R407 tables](../r407/REPLAY.md) from the earlier controls. Keep
the [ten maps, 25 drawings, directions, labels and exclusions](../r407/REPLAY.md#what-the-warning-can-use).
For pairs compare a record of incompatible estimates with a record
of two passes. With a known original compare a miss with a moved
pass. The 1,831 other pairs, ten originals and two open decisions
stay outside these sets. Each comparison is within one map and
stands alone. The warning cannot use labels or true errors.

The [R405 order inventory](../r405/orders.csv) includes both
directions of the accurate record for pairs. Reversing it changes
the signs of both movements and both circulation changes. With the
original known, start both movements at drawing 0 and keep the
direction. A signed link means both circulation changes can agree
under the existing common terms. Retain the [R397 links](../r397/REPLAY.md),
[R398 assignments](../r398/readings.csv), [R399 exclusions](../r399/REPLAY.md)
and the R400–R407 checks. Neither the sampled velocities nor the
actual outlines depend on how we save the positions.

| Reference | Comparisons | Orders | Orders with a signed link |
|---|---:|---:|---:|
| Pairs | 14,925 | 29,850 | 377 |
| Known original | 1,380 | 1,380 | 49 |

For a single order let A and B be the two records and let f and b
denote their facing and far movements along flight, respectively.
All lengths below are in µm. With the signs already applied, use

    G = max(|f_A − f_B|, |b_A − b_B|).

The position test uses all the orders. The combined test restricts
them to orders with a signed link. Minimizing over maps compares
the gaps, without ever pairing records from different maps.

## How far down to search

Use zero reference drift, no additional velocity error and the
[R407 grid and projection](../r407/REPLAY.md#why-the-components-can-be-compared-separately).
For increment 0 < δ ≤ 1 use one phase φₓ on x and another φ_z on z,
each in [0, δ). Fix these across both outlines and all drawings
on that map. For each coordinate s ∈ {−1, 0, 1}, keep the mark

    φ + δ floor((s − φ)/δ + ½).

Ties go to the higher mark. Reuse the marked original even if its
saved coordinate differs from zero. Project a difference of u, v
steps as δ(u + √3 v)/2. Never round this result in the test.

Let T be the gap for this order with the true displacements. At
δ = 1/n for any positive integer n, subtracting the mark at zero
restores each true displacement, regardless of phase. Thus G = T
at those increments. At general δ each coordinate has error at
most δ/2. One projected position can change by at most (1 + √3)δ/4.
A difference between two movements contains at most four such terms.
Taking the maximum of two absolute values preserves the bound.

    T − (1 + √3)δ ≤ G ≤ T + (1 + √3)δ.

For ⅔ < δ ≤ 1 set both phases to zero. The three positions on
each axis occupy marks −1, 0, 1 in steps. This gives G = δT, so
the infimum is at most 2T/3. The 3,290 [distinct geometries](geometry.csv)
all have T ≥ (√3 − 1)/2 > (1 + √3)/8. Consequently

    T − (1 + √3)/24 > 2T/3.

This strict comparison removes every 0 < δ ≤ 1/24 from contention
for **each order**, even those that have no signed link. It also
shows convergence to T as δ tends to zero.

## Why a finite list suffices

Let a and b count the steps from −1 to 0 and 0 to 1 on one axis.
Each is the floor or ceiling of 1/δ, so both lie in 1 through 24
on the retained interval. Write y for the mark at zero, represented
in (−δ/2, δ/2]. The three errors are y minus the three residuals

    V = {aδ − 1, 0, 1 − bδ}.

The complete phase interval modulo δ is

    max(V) − δ/2 < y ≤ min(V) + δ/2.

The endpoints retain the tie rule. This arc is nonempty exactly
when max(V) − min(V) < δ. Equivalently |h − mδ| < δ for each of
(h, m) = (1, a), (1, b), (2, a+b). Intersect the open ranges on
both axes. The 300 [joint patterns](bands.csv) give their full,
unclipped ranges, sample increments, phase arcs at those increments
and raw mark indices. Use the formula above for all other increments.

For a fixed pattern, each difference between two signed movements
has integer coefficients times δ/2. The maximum of their two
absolute projections is G = cδ. R407 guarantees c > 0. The code
checks all 987,000 combinations of geometry and pattern, even
before requiring a signed link. It uses exact [quadratic numbers](../../../physics_first/ring_rounding.py)
and keeps all equal minima. For each pattern approach its lower
edge from above. The excluded tail cannot contribute. Every
winning edge is greater than 1/24 and open. No minimum equals the
global infimum. At fixed δ use the active patterns only, so
minima there are attained.

The [profile](profile.csv) also separates every point 2/k for
2 ≤ k ≤ 48 and the control at ¾ from every intervening open
interval. Its rate is the least c over active patterns and orders.
Multiply by the actual increment anywhere on that row. Columns
called gap give the value at the point or midpoint in delta.
There are 95 rows for each of 40 nonempty scopes. The [summary](summary.csv)
includes four additional scopes without signed links. It reports
both G and G/2 at 1, ¾ and in the limit. In exact columns use
(x + z√3)/den. Decimals are for display only.

## The Wide pair

In [orders 22246, 25396 and 28336](wide.csv), compare 13 → 17
with 23 → 12. The accurate record is stored as 12 → 23 with order
“both”. The product codes are 2/1, 2/1 and 3/1 at widths 0,
0.46875 and 0.5 mm. On the facing side the first arrow goes from
right to down, the second from up to right. Both far arrows go
from down to right.

For ½ < δ < 1, pattern 291 uses (a, b) = (2, 1) on x and (1, 2)
on z. The facing movements in steps are (−1, −1) and (+1, −2).
The far movements both have (+1, +1). Thus

    f_A = −(1 + √3)δ/2,    f_B = (1 − 2√3)δ/2,
    b_A = b_B = (1 + √3)δ/2,    G = (2 − √3)δ/2.

For ½ < δ ≤ ⅔ the required phases, taken modulo δ, are

    1 − 3δ/2 < φₓ ≤ δ/2,     δ/2 < φ_z ≤ 5δ/2 − 1.

At δ = ⅔ the upper end on z wraps to 0. Both windows have
width 2δ − 1. For δ = 0.501 they are (0.2485, 0.2505] and
(0.2505, 0.2525]. Their midpoints yield G = 0.067121273 to
nine decimals. At δ = ½ the required windows have disappeared.
Every axis then has (2, 2) and the Wide comparison gives G = 1.
Other orders bring the combined minimum down to √3/2 at this
exact increment.

For ⅔ < δ < 1, pattern 297 can also attain the same gap. It
changes the negative x steps, unused by these drawings. At ¾ the
choice φₓ = 0 and φ_z = ½ works. The gap is 3(2 − √3)/8. At
δ = 1 all phases again give the true movements.

## Which comparisons limit the precision?

The [tied orders](ties.csv) give every winning pattern for every
order tied at map or overall level, with separate flags for each
test. A row for the infimum gives the **excluded** lower increment
and the movements in steps immediately above it. Join on band
to obtain the phase constraints. No offsets are claimed at a
vanishing arc. Counts below are orders, without double counting
patterns.

| Across all maps | G at 1 | G at ¾ | Infimum of G | Orders at 1, ¾, limit |
|---|---:|---:|---:|---:|
| Pairs, movements | ½ | 3(2 − √3)/8 | (2 − √3)/4 | 74, 38, 38 |
| Pairs, combined | √3/2 | 3(2 − √3)/8 | (2 − √3)/4 | 11, 3, 3 |
| Original, movements | (√3 − 1)/2 | 3(2 − √3)/8 | (2 − √3)/4 | 58, 58, 58 |
| Original, combined | √3/2 | 3√3/8 | √3/4 | 9, 9, 9 |

Movements alone give the same limiting gap (2 − √3)/4 on all
ten maps for both references. With signed circulation required,
the limits are as follows. Each width listed was tested separately.

| Map | Widths (mm) | Pairs | Known original |
|---|---|---:|---:|
| Lower | 0, 0.5 | (2√3 − 1)/4 | 2√3/3 |
| Upper | 0, 0.5 | No link | No link |
| Narrow | 0, 0.1875, 0.5 | (√3 − 1)/2 | √3/4 |
| Wide | 0, 0.46875, 0.5 | (2 − √3)/4 | √3/4 |

All finite limits in this table occur as δ approaches ½ from
above except for Lower with a known original, which needs an
approach to ⅔ from above. Against the original, 16 versus 1
on Narrow and 2 versus 22 or 4 versus 24 on Wide give the nine
closest combined orders. In each the far reading is identical.
On the facing side one drawing is centered and the other is down
or up. One vertical step gives the limiting gap √3/4.

## Interpreting final precision

Suppose that each movement may be reported anywhere in its own
closed interval of half-width w around its projected value. Two
reports can agree on both sides exactly when G ≤ 2w. Necessity
follows from the triangle inequality. Sufficiency follows by
taking the two midpoints separately. No requirement ties the
choices on different movements together in this interpretation.

Across all allowed increments, combined pairs stay distinct for
w ≤ (2 − √3)/8, including equality since the infimum is never
attained. Any larger w admits a possible overlap. With the original
known the analogous bound is √3/8. At a fixed ¾ µm increment
equality at w = 3(2 − √3)/16 already allows a shared report
between pairs. These results say nothing about where marks of
a deterministic final display fall or how likely a phase is.

## Look up an increment

The [reader](../../../physics_first/ring_clearance_query.py) uses
the standard library and the R405 order inventory. Give a fraction
or decimal in µm. By default it requires a signed circulation link
and checks pairs across all maps. Supply one or both phases to
fix them. It prints the full phase intervals containing any
selected offsets. It also works for increments below the cutoff.

    python -BS -m physics_first.ring_clearance_query --increment 1/2 --limit 1
    python -BS -m physics_first.ring_clearance_query --increment .501 --half-width .034 --map wide 0
    python -BS -m physics_first.ring_clearance_query --increment .501 --x .2495 --z .2515 --half-width .033
    python -BS -m physics_first.ring_clearance_query --increment 3/4 --problem original --limit 0
    python -BS -m physics_first.ring_clearance_query --increment 1 --measurement position --limit 1

## Independent checks

[The archive tests](../../../tests/test_ring_clearance_archive.py)
use no production study modules. For each s ∈ {−1, 0, 1} the
nearest mark can change at phase (s + δ/2) modulo δ. These lines
meet one another or the seam only at increments 2/k, including
1/n as a special case. Between crossings the order of all these
affine boundaries stays fixed. Check every event and midpoint,
including coincident ties and every gap in phase on each slice.
Extend the sweep to 2/49 and 2 to cover both unclipped outer
spans. Minimize the distance directly over indices −27 through
27, breaking ties toward the higher index. The maximum |s|/δ
is 24.5 in this extended range and the phase is less than one
increment. Test the Cartesian product of the resulting axis patterns
and reconstruct each archived arc at its sample increment.

Use the R387 coordinates, verifying each grouping of orders into
a geometry and all signed links and assignments separately.
Project the marked positions before taking the differences.
Set D = 10¹⁹ and R = 17320508075688772935. The checks establish
R² < 3D² < (R+1)². For a fixed increment all possible signed
difference vectors are in [−96, 96]². The 37,249 integer vectors
have the same strict ordering of their projections at both bounding
roots R/D and (R+1)/D. Their pairwise differences are affine.
For minima across **different** increments, compare every candidate
at both bounds by cross multiplication. Require identical winning
sets. Verify the cutoff, decimals, all profile rows, missing links,
orders, exact signs, examples, phase patterns and scope flags.
[Method tests](../../../tests/test_ring_clearance.py) also exercise
extreme scales and the closed-interval decision at equality.

## Clean replay

Use a fresh disk export of the repository root and run the following
commands separately in order. Keep one numerical thread, 1,536 MiB
address space and 420 s per command including the outer limit for each
phase. The [driver](replay.sh) uses the [shared setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the interpreter and library paths if needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw output local.

    timeout 420 bash docs/physics-first/r408/replay.sh maps
    timeout 420 bash docs/physics-first/r408/replay.sh traces
    timeout 420 bash docs/physics-first/r408/replay.sh comparisons
    timeout 420 bash docs/physics-first/r408/replay.sh response
    timeout 420 bash docs/physics-first/r408/replay.sh rounding

Before and after each phase verify 16,733 earlier entries, 29 R374
interruption hashes, 783 bound inputs and 19 result hashes. Require
1,495 prerequisite and 1,524 targeted tests. Recover the seven R375
and six R376 direct tables. Compare 302 generated files byte for
byte, from R379 through R408. Response includes the R405 exact
optimization checks. Rounding reproduces R406, R407 and the six
new tables with 8,192 data rows and [the figure](clearance.png).
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
