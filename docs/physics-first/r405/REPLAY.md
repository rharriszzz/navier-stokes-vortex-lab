# First agreement of the recorded movements

[Report](../RING_FRONTIER.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_frontier_check.py) · [Checks](resources.txt)

## What can match

Use the [same ten maps](../r387/assignments.csv) of a single modeled
9 mm release. Keep both origins, point repeats, widths, placements,
0.500 mm pitch and correction, traversal signs, support, decisions,
allowances and residuals. Work within a single map. “All” takes the
earliest of the ten results. It never compares a record on one map
with a record on another.

On either outline, center, left, right, down and up are numbered
0 through 4. Their signed coordinates along flight relative to the
corresponding original, in µm, are

    q = (0, −½, ½, −√3/2, √3/2).

For tracing t = 5f + b, save facing position q_f + u_f and far
position q_b + v_b. Reuse each error everywhere that coordinate
appears on its side and map, with |u_f|, |v_b| ≤ h/2. Add the
same reference shift aₜ to both saved positions, |aₜ| ≤ g, reused
at every occurrence of t. Both h and g are nonnegative in µm.
The recording errors leave the actual drawings, velocities,
circulations and estimated slowing fixed.

Each record i → j reports the two signed movements, end minus start.
The combined test appends both signed circulation changes. Keep the
[R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time) for
scoring only. The warning sees neither labels nor absolute errors.
One possible equality rules out perfect separation by those readings
over the whole uncertainty set. No distribution is assumed.

| Reference | First group | Second group | Outside | Relative sign s |
|---|---:|---:|---|---|
| Pairs | 146 incompatible | 1,023 with two passes | 1,831 other pairs | +1 or −1 |
| Known original | 100 misses | 138 moved passes | 10 references and 2 unresolved | +1 |

Compare i → j with k → l. With s = −1 reverse **all** signs of
the second record, including both circulation changes. Reversing
both records adds no new case. With the original known, i = k = 0,
u₀ = v₀ is free within its bound, and a₀ can also vary. The common
start cancels from the comparison.

[Input recovery](../../../physics_first/ring_frontier_inputs.py)
recreates every field of the nine R404 tables. This includes the
R400–R403 recovery, signed [R397 terms](../r397/REPLAY.md) and
[R398–R399 constructions and exclusions](../r399/REPLAY.md).
A signed link requires the same relative sign on both sections.
Keep the 16 numerical terms per section with four times the
recorded costs. Every eligible order has at least one pair of
R398 families supplying the two common circulation readings.
No coordinate or reference error can create a missing link.

## Three tests for a single order

[Construction](../../../physics_first/ring_frontier.py) · [Bounds](bounds.csv)

Collect coefficients cₜ by adding −1 at i, +1 at j, s at k and
−s at l, combining repeated indices first. Let T = Σ|cₜ|. Collect
these same coefficients by facing position into p and by far position
into q′. Set F = p·q and B = q′·q. Write X = Σ|p| and Y = Σ|q′|.
The two differences between records before reference shifts are

    F + p·u       and       B + q′·v.

To match, both must equal the **same** residual r. The remaining
shift term c·a must cancel r. Its range is [−Tg, Tg]. A repeated
tracing can cancel or double. A common offset always cancels because
Σcₜ = 0. Subtracting the midpoint of the largest and smallest shifts
minimizes the required g for their span, including in the original
problem. Thus 2g at a minimum is the least reference span needed.

Let d = h/2. In the absence of a shared active coordinate the
possible r form the intersection of the intervals

    [F − Xd, F + Xd]       and       [B − Yd, B + Yd].

If only one side uses the common center of a known original, copy
its error to the other side. When both use it, each coefficient
has magnitude one and the two signs oppose. Each moved end then
has one center and one other coordinate. Here X = Y = T = 2.
Write t for the center's signed contribution on the facing side.
For a proposed r we need

    |t| ≤ d,     |r − F − t| ≤ d,     |r − B + t| ≤ d.

Three closed intervals in t intersect exactly when each pair
intersects. This gives the two intervals above and one more,

    |2r − F − B| ≤ h.

For example 0 → 1 against 0 → 10 gives F = B = −½. At g = 0
each side alone needs h = ½, but the sum needs h = 1. This is a
control on the shared center. It need not occur among the groups.

In either geometry, intersect the r intervals with [−Tg, Tg].
Checking each pair gives precisely

    2|F − B| ≤ (X + Y) h
    2|F| ≤ X h + 2T g
    2|B| ≤ Y h + 2T g
    |F + B| ≤ h + 4g                 only with the shared active center.

In the shared case the additional r interval and either of the
first two already intersect whenever the spacing inequality holds.
Opposite center coefficients reinforce in the spacing contrast.
Zero weight on a side forces its gap to vanish. For every nonzero
side the ratio 2T/X or 2T/Y is either 2 or 4. Group the inequalities
by that ratio, taking the maximum right-hand requirement within a
group and zero for an absent group. With H the spacing bound and U
and V the requirements for 2 and 4 respectively, the answer is

    h ≥ H,       h + 2g ≥ U,       h + 4g ≥ V.

A violated inequality gives a separating direction and a positive
shortfall. Conversely choose r nearest zero in the indicated
intersection, then t nearest zero in its intersection if needed.
On each side divide the remaining correction by the sum of the
absolute private coefficients and give each private error that
value times its coefficient's sign. A zero sum requires zero
correction. Take aₜ = −sign(cₜ) r/T on the active tracings and zero
elsewhere. This also covers slack coordinates strictly inside their
bounds. If T vanishes the records already coincide and zero errors
suffice. Substitute in both original movements to verify equality.

## From one order to every first tie

For h below H the order is impossible at every g. Otherwise the
least g is max(0, (U − h)/2, (V − h)/4). In the reverse direction
the first h at any given g is max(H, U − 2g, V − 4g). Minimize over
the permitted orders **after** evaluating each maximum. Do this
separately for each map and across maps, with and without both signed
circulation changes. Tied orders have separate assignments. No
claim of simultaneous attainability is needed for a first match.

[Interval calculation](../../../physics_first/ring_frontier_sweep.py)
uses all intersections of h + n g = b, with n in {0,2,4} and b
the corresponding H, U or V, including intersections with g = 0.
Orders with H above the first zero-shift h cannot win on the
requested ranges. Between consecutive events no branch can enter,
leave or change rank. Use exact midpoints to identify the formula
and all ties there, and evaluate the event itself separately.
Merge adjacent intervals only if the formula and all winning orders
also agree at the join. At a downward jump the left limit can
exceed the actual value. Each interval assignment is obtained
throughout by linearly combining the two listed constructions
for **that same order**. The movements and the bounds are affine
and one circulation assignment works throughout. This interpolation
of witnesses follows the proof of the whole interval.

For given h report the full range from the first spacing bound
through the first zero-shift h. Beyond it the least g stays zero
and the ties are precisely the eligible orders with zero_h ≤ h.
For given g continue beyond the earliest flat portion until every
order with the least H joins it. All then remain tied forever.
A missing signed link stays absent for all h and g.

Use [exact projection arithmetic](../../../physics_first/ring_separation.py)
at scale 96, so (x,z) means (x + z√3)/192 µm internally. Compare signs
by squaring integers. H lies on the 1/24 lattice in 1 and √3. U and
V lie on the 1/4 lattice. Intersections have h on the 1/24 lattice
and g on the 1/96 lattice, including the extra query at P/2.
Divisions are checked for exactness. Round only for display.

## The switch between Wide and Narrow

In the rest of this note all lengths are numerical values in µm.
Write A = √3/2 and D₀ = (1 + √3)/2. For pairs with both circulation
changes, only six of the 377 signed links have H ≤ ½. These come
from just two ordered geometries.

| Geometry | Tracings in the order compared | Maps | H | U | V |
|---|---|---:|---:|---:|---:|
| 1581 | 17 → 21 against 0 → 23 | 3 Narrow | ⅓ | (2 − √3)/4 | A |
| 1216 | 13 → 17 against 23 → 12 | 3 Wide | ½ | ½ | 0 |

The next spacing threshold is √3/3 > ½. Since Wide can already
match at h = ½ and g = 0, no other order can win for any g.
For 1581 the U bound is weaker than spacing. Therefore

    first h(g) = min(½, max(⅓, A − 4g)).

Define C = (√3 − 1)/8 ≈ 0.091506351 and P = (3√3 − 2)/24
≈ 0.133173018. For 0 ≤ g < C only Wide wins. At C both placements
tie. For g > C only Narrow wins, with h decreasing to ⅓ at P
and constant thereafter. Each placement contributes all three
widths. In the opposite direction,

    h < ⅓            impossible
    ⅓ ≤ h < ½        least g = (A − h)/4      Narrow
    h = ½            least g = 0               Wide.

The left limit at ½ is C. It is a feasible shift there, but the
minimum is zero. [Pieces 98–106](pieces.csv) show why the two
directions have different ties at the switch.

## The half-shift example

At g = P/2 = (3√3 − 2)/48 ≈ 0.066586509 the spacing threshold
for Wide is ½. The point, 0.46875 and 0.500 mm widths use orders
22246, 25396 and 28336. Their [R398 links](../r398/links.csv) are
8, 8 and 6. On Wide point compare records 2338 and 2333. The
accurate pair is stored as 12 → 23, so the reported order 23 → 12
negates both movements and both circulation changes.

The true facing movements are −D₀ and (1 − √3)/2. The far movements
are both D₀ with identical endpoints on that side. Their difference
is just the shift term. Agreement requires this term to vanish.
The facing difference is then −1 + u₃ + u₄ − 2u₂. At h = ½ use
u₂ = −¼, u₃ = u₄ = ¼ and zero elsewhere. Both pairs give (−A,D₀).
[R398 families 2 and 1](../r398/readings.csv) on Wide point give
about −308.867739 and −704.674366 µm²/s. Multiply the stored
fractions in mm²/s by 10⁶. Check [witness 1216](witnesses.csv)
and the [point estimates](../r387/assignments.csv).

On Narrow the first h at that g is A − 4g = (2 + 3√3)/12,
about 0.599679369. Its half is 0.299839684 after rounding.
The point, 0.1875 and 0.500 mm widths use orders 13495, 16645 and
19585, links 82, 82 and 75. The true movement differences are
A and A − 1. The facing position at the ends of 17 → 21 and
0 → 23 is the same. Thus only u₀ − u₃ can reduce A. The four
shifts supply at most 4g, leaving h ≥ A − 4g. For this order on
the whole sloping part take

    u₀ = −h/2,  u₃ = h/2
    v₀ = v₁ = (1 − h)/4,  v₂ = v₃ = −(1 − h)/4
    a₁₇ = a₂₃ = g,  a₂₁ = a₀ = −g.

Other entries are zero. The far errors fit once h ≥ ⅓. The two
residuals before shifts are now both A − h. The common readings
are (3√3/4, −½ − √3/4) for **every** h on this branch, including
the half-shift example. On Narrow point, records 1476 and 1223
admit families 1 and 1, with circulation changes −636.770025 and
−210.223401 µm²/s. See [witness 1581](witnesses.csv).

At P/2 and h = ½ the Narrow facing gap after the most favorable
corrections is still A − ½ − 2P = (3√3 − 4)/12 ≈ 0.099679369.
This excludes the only three comparisons able to match spacing
below ½. Apart from these three and the three Wide links, all
371 others have H > ½.

## Each placement with circulation

All widths use the same formula within a placement. Lower and Upper
use point and 0.500 mm readings. Narrow and Wide use those two plus
0.1875 and 0.46875 mm respectively. All listed matches include
both signed circulation changes. For a known original, “i against j”
means 0 → i against 0 → j.

| Placement | First pair h at given g | First original h at given g |
|---|---:|---:|
| Lower | A | √3 |
| Upper | No signed link | No signed link |
| Narrow | min(A − ¼, max(⅓, A − 4g)) | min(A, max(¼, D₀ − 2g)) |
| Wide | ½ | A |
| Earliest on any map | min(½, max(⅓, A − 4g)) | min(A, max(¼, D₀ − 2g)) |

For a constant entry h₀, the first g at h₀ is zero and every smaller
h is impossible. On Lower the pair orders are 7 → 23 against 8 → 21
at both widths, plus 13 → 17 against 11 → 18 and 17 → 23 against
18 → 21 at 0.500 mm. The original ends are 4 against 3, 9 against 8,
14 against 13 and, only at 0.500 mm, 19 against 18. On Wide the pair
order is 13 → 17 against 23 → 12. The original ends are 2 against 22
and 4 against 24.

**Narrow pairs alone.** For ⅓ ≤ h < A − ¼ the first g is (A − h)/4
with geometry 1581. At h = A − ¼ it drops from a left limit of 1/16 to
zero, attained by 15 → 23 against 18 → 21 (geometry 2819). Thus 2819
wins for g below 1/16, both tie at 1/16 and 1581 wins above. The
only other candidate through this h is 4 → 23 against 18 → 20
(3141) on point and 0.1875 mm. It has H = √3/3 and the same V as
1581, but U = 3√3/4, which prevents even a tie over that range.

**Known original.** Only the three Narrow comparisons of 2 against
18 have H below A. Here H = ¼ and U = D₀. The start cancels, so
T = 2 and the limiting side needs h + 2g ≥ D₀. For ¼ ≤ h < A
the least g is (D₀ − h)/2. At A it drops from a left limit of
¼ to zero, with 16 against 1 on Narrow and the two Wide orders
listed above. Thus the nine orders tie for g below ¼, twelve at ¼,
then just the three with 2 against 18. The lower limit h = ¼ is
reached at Q = (1 + 2√3)/8 ≈ 0.558012702. Narrow alone has the
same formula, with one, two and one tie respectively per width.
No h below the smallest stated H can work in either problem.

## Movements alone

For pairs the first h is ¼ on every map at every g. The first g
there is zero. Compare 11 → 19 with 23 → 0. At g ≥ ⅛ also include
23 → 12 everywhere and 23 → 6 except on Lower point. This gives
ten first ties below ⅛ and 29 from ⅛ onward. These are individual
matches. See [R404](../r404/REPLAY.md#why-all-29-need-half-a-micrometre)
for the additional cost of imposing them together.

With a known original let a = (√3 − 1)/4, b = (2√3 − 1)/8,
c = (3 + √3)/8 and e = (1 + 3√3)/8. The same bounds apply to
every map. The first g has two downward jumps.

| Given h | Least g | Attaining ends after the common start |
|---|---:|---|
| a ≤ h < ¼ | (D₀ − h)/2 | 16 against 12 and 14 against 6† |
| ¼ ≤ h < 2a | (A − h)/2 | 2 against 24 and 5 against 18† |
| h = 2a | 0 | 14 against 12, 22, 24 and 16 against 8, 6†, 18† |

A dagger marks an order omitted on Lower point. Below a there is
no match. At h = ¼ the left limit is Q and the value is b.
At h = 2a the left limit is ¼ and the value is zero.

The inverse has extra ties even on a flat portion. Counts below
sum the individual ties over the ten maps. A row mentioning a
previous set retains that set only for the stated interval.

| Given g | First h | Orders | Attaining ends |
|---|---:|---:|---|
| 0 ≤ g < ¼ | 2a | 58 | The six choices at 2a, with the marked exceptions |
| g = ¼ | 2a | 77 | Those 58 plus 2 against 24 and 5 against 18† |
| ¼ < g < b | A − 2g | 19 | 2 against 24 and 5 against 18† |
| b ≤ g < ⅜ | ¼ | 19 | Same 19 |
| ⅜ ≤ g < Q | ¼ | 38 | Those 19 plus 5 against 12 and 2 against 6† |
| g = Q | ¼ | 76 | Those 38 plus 5 against 24, 2 against 18†, 16 against 12 and 14 against 6† |
| Q < g < c | D₀ − 2g | 19 | 16 against 12 and 14 against 6† |
| c ≤ g < e | a | 19 | Same 19 |
| g ≥ e | a | 38 | Those 19 plus 16 against 24 and 14 against 18† |

## Look up a bound

The [reader](../../../physics_first/ring_frontier_query.py) uses
the seven-table archive with the project numerical environment.
Supply a nonnegative decimal, a fraction or three integers x z d
representing (x + z√3)/d. The defaults are pairs, both movements
and both circulation changes, and all ten maps. Use the exact input
to preserve a tie. For example 0.0915063509 and 0.091506351 lie
on opposite sides of C. Run from the repository root.

    python -m physics_first.ring_frontier_query --g -2 3 48
    python -m physics_first.ring_frontier_query --g -1 1 8
    python -m physics_first.ring_frontier_query --h 0.4 --map narrow 0
    python -m physics_first.ring_frontier_query --g 1/4 --problem original --measurement position

The first command uses P/2, the second C. The third returns
(5√3 − 4)/40 ≈ 0.116506351 µm. The fourth gives 77 first ties.
The reader extends the integer scale for the supplied denominator
and recomputes the minimum directly from each order's three bounds.
It prints the second record in the order compared.

## Table guide

Each length with suffixes x, z, den is (x + z√3)/den µm. The um
column is rounded to nine decimals. A blank bound means no eligible
order. The first group uses the alert column. Accurate identifies
the second group. Record numbers start again in the original problem.
The order column says `same` for s = +1 and `both` for s = −1. Endpoint
numbers in the tables always use the saved order.

- [Orders](orders.csv) follows [R404](../r404/orders.csv) in order,
  with one-based row number. Geometry points to [bounds](bounds.csv)
  and to the earlier [witness](../r404/witnesses.csv). Circulation
  links index [R398](../r398/links.csv) within a map and reference.
  Products lists every admitted facing/far family pair for the
  order. The last four columns distinguish a first tie for given g,
  given h or both (gh), separately for that map and across all maps.
  `above` means never first on those ranges. `excluded` means there is
  no signed link in this order.
- [Bounds](bounds.csv) lists each distinct ordered geometry once.
  Weight is T, center is the signed facing coefficient when both
  equations use the shared center, and the other weights are X and Y.
  Spacing, two and four are H, U and V. First_g applies at H, zero_h
  at g = 0 and half_h at P/2. Each geometry includes a construction
  at P/2 even when it never wins.
- [Summary](summary.csv) includes ten maps and the overall minimum
  for each reference and test. Eligible counts orders. Bounds counts
  distinct triples (H,U,V). First_h and first_g are the smallest
  spacing bound and the least shift there. Half_orders counts every
  order tied at the first h for g = P/2.
- [Pieces](pieces.csv) gives the complete graph in both directions.
  Given is the horizontal variable x. The other bound is y. Lo and
  hi are x coordinates, left and right are the corresponding y values
  for a point or **one-sided limits** for an open interval. Use
  y = left + (x − lo) slope_times_four / 4 inside the interval.
  A tail is constant for all x strictly above lo. Always use the
  separate point row at equality. The last three columns count maps,
  distinct comparisons and orders attaining this minimum.
- [Ties](ties.csv) gives all attaining orders for each piece. The two
  witnesses give the limiting assignments at its ends. A point or
  tail uses a single witness. A limit on the high side of a jump is
  feasible at the jump but can require more shift than the new first
  match there.
- [Half](half.csv) lists every tie when g = P/2. Scope all takes the
  earliest across maps. Coordinate is h/2. Need is the least shift
  for that order at the indicated h, which can be less than P/2.
- [Witnesses](witnesses.csv) gives the errors in order u₀…u₄, v₀…v₄
  with a common errors_den. Tracings indexes the nonzero shifts, with
  shift_x, shift_z and shift_den in the same convention. Unlisted
  shifts are zero. Facing and far are the common movements in the
  alert order. Reusing a construction across maps imposes no relation
  between the unknown errors on different maps.

## Independent checks

[Method tests](../../../tests/test_ring_frontier.py) include reversal,
repeated endpoints, a freely moving known original, the shared-center
control, interior errors, constant offsets, a disappearing constraint,
jumps, flat portions, order changes, coincident endpoints, missing
orders and deliberately broken assignments and optimality certificates.

[Archive checks](../../../tests/test_ring_frontier_archive.py) use the
standard library and earlier independent readers. Start from the actual
horizontal and vertical offsets. Enumerate the projected coordinate
corners, retaining equal center signs for a known original, and the
reference signs on **distinct tracings**. Form the convex hull of all
their sums at h = 2, g = 1. Its sides give all necessary normals for
positive h and g. Changing the two positive scales preserves the edge
directions of this sum of segments. The limiting cases on the axes
follow by closure of the finite boxes, including a collapsed segment.

For each normal, maximize the projection over each corner set and
obtain an inequality a h + b g ≥ c directly. Compare the feasible
region with the three published bounds in both directions by testing
every vertex. Both regions have the nonnegative quadrant as their
unbounded directions. Check eligibility from the R395 groups and
recomputed signed numerical ranges, then evaluate the common readings
for every listed circulation product.

Independently clip every reported interval against every eligible
order. Substituting its proposed straight line gives inequalities
in x alone. A winner must be feasible throughout with a tight lower
bound on y. Any other order must be infeasible throughout. Intersect
its constraints exactly, rejecting even an isolated additional match
inside the interval. Check both endpoints independently and verify
that there are no holes in either axis. Check the final tail against
all orders, both earlier limits, every P/2 tie, every coordinate,
shift and signed reading, and invariance under a common translation.

Use D = 10¹⁹ and R = 17320508075688772935. Verify R² < 3D² < (R+1)².
Repeat at both R/D and (R+1)/D for √3. Corner directions are integers.
Check signs before taking absolute values and at all intersections of
the supporting lines. The same supporting or excluding rows must
work at both ends of the enclosure. With fixed slopes, the signed
differences, intersections, clipping inequalities and witness checks
are affine in the root. Matching certificates thus cover √3 exactly.
Verify the displayed rounding at both ends as well.

As a separate check, [direct linear programs](../../../physics_first/ring_frontier_lp.py)
retain one variable for each contributing coordinate and tracing.
Translate the boxes to [0,h] and [0,2g]. The translation constants
cancel. Use both signs of each original movement equality. For each
geometry at both bounding rationals minimize h at P/2. Then minimize
g at one third and two thirds of the way from H to the zero-shift h,
using a coincident pair of endpoints only once. These queries need
no lattice rounding. Check the returned primal inequalities, the
nonnegative dual multipliers, their inequalities and equality of the
two objectives. The full interval proof above is independent of
this additional sampling of the allowance plane.

## Clean replay

Run separately in order in a clean export. Use disk scratch, one
numerical thread, 1,536 MiB address space and 420 s per command.
The [driver](replay.sh) uses the [shared environment](../r387/phases.sh).
Override local paths with WATER_PYTHON, WATER_SCIPY_PATH and
WATER_PLOT_PYTHON if needed. The [optional observer](../../workflow/REPLAY_SIGNALS.md)
can wrap each ordinary command. Keep raw logs local.

    bash docs/physics-first/r405/replay.sh maps
    bash docs/physics-first/r405/replay.sh traces
    bash docs/physics-first/r405/replay.sh comparisons
    bash docs/physics-first/r405/replay.sh response

Each phase verifies 14,448 prior entries, 29 interruption hashes,
719 inputs and 22 result hashes before and after. Require 1,385
prerequisite tests, 1,420 targeted tests, 13 direct tables and
280 R379–R405 products byte for byte. These include 40,171 data
rows in seven R405 tables and the [figure](frontier.png). Response
also runs the separate exact linear programs. Preserve the [stops](PLAN.md).
[Next task](../../../SESSION_HANDOFF.md#next-task)
