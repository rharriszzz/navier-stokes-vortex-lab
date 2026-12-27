# Local vertical phases on a stationary grid

[Report](../RING_LAG.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_lag_check.py) · [Checks](resources.txt)

## One observed record

[Rebuild](../../../physics_first/ring_lag_inputs.py) the six
R418 tables with 3,304 data rows and earlier controls.
On each map compare an incompatible pair of estimates (a)
with an accurate pair (b). The 146 incompatible and 1,023
accurate pairs give 14,925 same-map comparisons. Compare
both orders of b, reversing its signed readings together,
for 29,850 orders. Against an identified original take
only the order starting at 0. The 100 misses and 138 moved
passes give 1,380 comparisons. Exclude 1,831 other pairs,
two open readings and ten unchanged originals. For combined
measurements require both signed circulation changes to
agree with a [common numerical assignment](../r397/REPLAY.md)
per comparison. Retain all 377 pair links and 49 against
originals, their products and the previous allowances.

Use g = 0, nearest marks with ties up, reuse and one
known increment 0 < δ ≤ 1 µm. Keep one fixed grid in
each explanation, including a single horizontal phase.
If the horizontal phase is known, require the same one
in both explanations. The local vertical mark indices are

    m(z, φ) = floor((z − φ)/δ + ½)
    facing phase φ,    far phase (φ + λ) modulo δ.

The sign convention is far phase minus facing phase.
Both local reference centers are exact. Each starting height
is m(z, φⱼ) − m(0, φⱼ), where φⱼ is the phase on that side.
This differs from [shifting the local reference centers](../RING_MISMATCH.md)
relative to those zeros. The overall vertical phase stays
unreported. Compare three cases.

- **Fixed** uses a specified λ in [−δ/2, δ/2] in both
  explanations. The two half-step choices coincide.
- **Common** allows one shared λ with |λ| ≤ ν.
- **Separate** allows a different λ per explanation under
  the same closed bound 0 ≤ ν ≤ δ/2.

Keep the four signed movements, facing x and z then far
x and z. Optionally include both signed starting counts,
or their difference facing minus far. An additional answer
on each selected side indicates whether the two 1 µm gaps
below and above zero have equal step counts. Test all
12 combinations. Neither true positions, hidden alignments
nor classification labels are supplied to the warning.

## Which orders can match?

For every positive spacing through 1 µm the marks preserve
the order of −1, 0 and 1. Recheck the directions in each
of the [31,230 orders](../r405/orders.csv) against the 3,290
[earlier geometries](../r411/geometry.csv). The 66 survivors
fall into seven geometries, all between pairs. Each has a
vertical movement of magnitude 2 µm against 1 µm on at
least one side. No matches are possible for δ ≤ ⅔, since
floor(2/δ) > ceil(1/δ) there. At δ = 1 the distances are
two steps and one respectively.

For the remaining **⅔ < δ < 1**, put w = 1 − δ and
L = 3δ − 2. Take phase representatives in (−δ/2, δ/2].
The [three cells](../r414/REPLAY.md#three-cells-are-sufficient)
are obtained by marking −1, 0 and 1. Their widths sum to δ.

| Cell | Phase in µm | Width | Lower then upper steps |
|---|---|---|---|
| A | (−L/2, L/2] | L | 1, 1 |
| B | (−δ/2, −L/2] | w | 1, 2 |
| C | (L/2, δ/2] | w | 2, 1 |

For each geometry compare all 27 choices of a horizontal
cell and two local vertical cells in each explanation.
The horizontal matches factor from the vertical ones.
[Orders](orders.csv) gives the record numbers and eligible
cells. A known horizontal phase eliminates 481 and 1577.
For the others any horizontal phase works.

[Patterns](patterns.csv) contains all 39 matching vertical
quadruples, or 207 products including the horizontal choices.
The four letters give facing and far in a, then facing
and far in b. The last columns record whether the two
answers about equal gaps agree on each side. In each row
the height differences disagree and at least one side
gives different gap answers. This proves both separations,
even without restricting the relative phases. Reversing
both drawings adds the same signed movements in both
explanations, preserving the height comparison.

## Exact phase conditions

For cells with facing interval (a, b] and far interval
(c, e], a lag is possible exactly when

    c − b < λ + nδ < e − a

for an integer n. Both ends are open because a lower
endpoint of one of the two cells is required at contact.
Intersect the first cell with the translated second and
choose an interior point to construct the phases.
The [implementation](../../../physics_first/ring_lag.py)
uses the half-open intersections from [R416](../r416/REPLAY.md)
with the two cells now describing different sides.
Only the phase fields are used.

For p = λ modulo δ in [0, δ), this gives the following
complete list. Each two-letter entry is facing then far
in **one** explanation.

| Cell pairs | Condition |
|---|---|
| AA | p < L or p > 2w |
| BB, CC | p < w or p > δ − w |
| AB, CA | w < p < δ |
| AC, BA | 0 < p < δ − w |
| BC | L < p < δ |
| CB | 0 < p < 2w |

A fixed lag must work for both halves of the quadruple.
For a common bounded lag take the union of those joint
solutions within the radius. With separate possible lags
take the two unions first, then their product.

Every event lies among 0, w, L, δ/2, 2w, δ − w, δ. Their
ordering can change only at δ = ¾ or δ = ⅘ in this open
range. Indeed in units of δ these expressions become
0, x, 1 − 2x, ½, 2x, 1 − x, 1 for x = w/δ in (0, ½).
All comparisons are affine. Test the five resulting spacing
regions including the two singletons. For signed lags shift
values above half by −δ and include both half-step signs.
For a radius take the absolute event values. Test every
endpoint and open interval. Boundary tests include
exact coincidences such as w = L at δ = ¾.

### Fixed lag without starting counts

The cell conditions give the following compact rule. For
movements alone start with the six earlier geometries.
Remove 177 and 1425 if p = δ − w, or if p = L with
δ ≤ ¾. Add 2205 if p > max(L, 2w). Apply both operations
when both conditions hold.

With a single gap answer, take the appropriate subset of
that result, 22, 177, 481 for the facing answer or 1425,
1577, 1893 for the far answer. Then apply the additional
exclusions below.

- Remove everything at p = 0 or when p = L with ¾ ≤ δ ≤ ⅘.
- If p = w with δ < ¾ remove 22 and 1893 where present.

These rules follow by testing the two halves of each
vertical pattern in the table and retaining the specified
gap answer. [Method tests](../../../tests/test_ring_lag.py)
check the rules at and between events, including spacings
10⁻¹⁸ µm from the four changes of regime.

### The extra ten

Geometry 2205 compares 19 → 23 with 0 → 23. It occurs
once per map. Both sides need two saved vertical steps.
The incompatible pair moves down to up on the facing
side and up to down on the far side. It needs AA. The
accurate pair goes from center to up and center to down.
It needs BC. The table above requires p > max(L, 2w).
Equivalently the signed lag satisfies

    −min(L, 2w) < λ < 0.

At δ = 0.8 the two phase choices below both give a lag
of −0.001 µm modulo δ and movements (0, 2, 0, −2).
Take horizontal phase zero. These are exact in µm.

| Drawing pair | Facing phase | Far phase | Start in steps |
|---|---:|---:|---|
| 19 → 23 | 0.0005 | 0.7995 | −1, 1 |
| 0 → 23 | 0.4005 | 0.3995 | 0, 0 |

No circulation link is available for this geometry. For
the other six, the count can change at exact lags.
For example at δ = 0.8, λ = −0.2 the ten extra comparisons
are still present but 16 others vanish, leaving 50.

### A positive bound on lag

For 0 < ν ≤ δ/2, an arbitrarily small **negative** lag
can reach all seven geometries, with no starting counts
or reference answers retained. The same proof gives all
three facing-answer geometries and all three far-answer
geometries with their respective observations. Choose a
negative lag strictly inside the bound and closer to zero
than the first nonzero event. The full inventory excludes
any additions even with separate lags.

At ν = 0 the two local alignments coincide. Without extra
observations this gives the [56 R413 comparisons](../RING_HIDDEN.md).
Either answer then rules out every conflict. The lower
bound is therefore zero for every feasible geometry,
attained only if it already works at common alignment.
Both starting heights or their difference recover the
[exact center control](../r418/REPLAY.md#first-bounds).

## Counts, examples and independent checks

The [141 phase entries](phases.csv) include sign endpoints,
open intervals and the two outside regimes. Lower, upper and
sample are signed λ or nonnegative ν in µm. Left and right
name the edges modulo δ, with h for half a step and d for δ.
Available lists the possible vertical quadruples before
testing movements in the interior spacing range.
[Results](results.csv) gives 1,692 selections by phase,
retained starts and gap answers. [Onsets](onsets.csv) has
1,176 first-bound decisions with blank for absence of any
solution. [Witnesses](witnesses.csv) gives 1,349 phase
choices for the surviving geometries. Equal lists the
retained answers, 1 for yes and 0 for no.

[Groups](groups.csv) gives 968 per-map and overall selections
for the eleven surviving subsets. Each entry below gives
comparisons followed by the maximum number using disjoint
records. Each comparison admits one order. These are individual
possibilities and need not coexist. Both Upper maps lack
signed links. The matching column lists disjoint orders.
The two cover columns list records touching every comparison,
of total size equal to the matching.

| Geometries | Position, x hidden | Position, x known | With circulation, either x |
|---|---:|---:|---:|
| None | 0 / 0 | 0 / 0 | 0 / 0 |
| 22 177 481 | 26 / 20 | 16 / 10 | 0 / 0 |
| 22 177 481 1425 1577 1893 | 56 / 30 | 36 / 10 | 3 / 3 |
| 22 177 481 1425 1577 1893 2205 | 66 / 30 | 46 / 10 | 3 / 3 |
| 22 481 | 20 / 20 | 10 / 10 | 0 / 0 |
| 22 481 1577 1893 | 40 / 30 | 20 / 10 | 0 / 0 |
| 22 481 1577 1893 2205 | 50 / 30 | 30 / 10 | 0 / 0 |
| 177 481 | 16 / 16 | 6 / 6 | 0 / 0 |
| 1425 1577 | 20 / 20 | 10 / 10 | 3 / 3 |
| 1425 1577 1893 | 30 / 20 | 20 / 10 | 3 / 3 |
| 1577 1893 | 20 / 20 | 10 / 10 | 0 / 0 |

### Narrow with one answer

Only geometry 1425 retains signed links, in orders 13285,
16435 and 19375. At δ = 0.8 and λ = −0.001, take phases
0.6005, 0.5995 in a and 0.5005, 0.4995 in b. These give
AB against BB. Both records can show movements (0, 2, 0, −1)
with **unequal** reference gaps on the far side. On the
facing side they differ. The incompatible pair 15 → 23
shows equal gaps, the accurate pair 0 → 23 unequal.
[Examples](examples.csv) includes 48 checks on 1425 and
2205, including both half-step signs.

The [independent checks](../../../tests/test_ring_lag_archive.py)
start from absolute drawing coordinates. Choose a nearest
mark at each local level, breaking ties toward the larger
index. Group movements on all 27 grid choices and compare
sets. For a given lag, sweep the facing phase through all
ties for its own marks and through the far ties translated
back by the lag. For a bounded lag use all pairwise tie
differences inside the bound, both endpoints and intervening
midpoints. Check the 141 phase entries including at ⅛, ½
and ⅞ of each interval, every retained observation, reversal,
all witnesses, order membership, maxima by subset enumeration
and both covers.

## Reader

From the repository root run the [standard-library reader](../../../physics_first/ring_lag_query.py).
It uses R405 orders. The default keeps only movements and
reports all fixed lag ranges. Give decimals or fractions in
µm. Supply a signed amount between −δ/2 and δ/2 for fixed,
a bound from 0 through δ/2 for common or separate. Omit the
amount to list intervals and endpoints. Printed examples
include the initial counts even when omitted from the record.

    python -BS -m physics_first.ring_lag_query --increment .8
    python -BS -m physics_first.ring_lag_query --increment .8 --amount -.001 --order 2205 --horizontal known
    python -BS -m physics_first.ring_lag_query --increment .8 --amount .001 --order 2205
    python -BS -m physics_first.ring_lag_query --increment .8 --amount -.001 --measurement combined --reference far --order 13285
    python -BS -m physics_first.ring_lag_query --increment .8 --amount -.001 --reference facing --limit 0
    python -BS -m physics_first.ring_lag_query --increment .8 --reference far --measurement combined
    python -BS -m physics_first.ring_lag_query --increment .8 --mode common --reference facing --measurement combined
    python -BS -m physics_first.ring_lag_query --increment .8 --mode common --reference far
    python -BS -m physics_first.ring_lag_query --increment .75 --mode separate --horizontal known
    python -BS -m physics_first.ring_lag_query --increment .9 --keep difference --mode separate --amount .45
    python -BS -m physics_first.ring_lag_query --increment .7 --amount .1
    python -BS -m physics_first.ring_lag_query --increment 2/3 --mode common
    python -BS -m physics_first.ring_lag_query --increment .8 --problem original --measurement combined --mode separate

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r419/replay.sh maps
    timeout 420 bash docs/physics-first/r419/replay.sh traces
    timeout 420 bash docs/physics-first/r419/replay.sh comparisons
    timeout 420 bash docs/physics-first/r419/replay.sh response
    timeout 420 bash docs/physics-first/r419/replay.sh rounding
    timeout 420 bash docs/physics-first/r419/replay.sh recording
    timeout 420 bash docs/physics-first/r419/replay.sh starts

Before and after each phase verify 26,707 earlier entries, 29 R374
interruption hashes, 1,011 bound inputs and 21 result hashes. Require
1,825 prerequisite and 1,855 targeted tests. Recover seven R375
and six R376 direct tables. Compare 389 generated files byte for
byte from R379 through R419. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411–R415. Starts covers R416–R419 with the eight new
tables, 5,479 data rows, [figure](lag.png) and expanded tests.
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
