# Where the vertical movements start

[Report](../RING_BASELINE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_baseline_check.py) · [Checks](resources.txt)

## What is added to the record?

[Rebuild](../../../physics_first/ring_baseline_inputs.py) all six R415
tables, including the order membership, cases at exact shifts
and controls with no reference. Keep [these groups and assignments](../r415/REPLAY.md#one-record-with-a-fixed-reference)
on the same ten maps. An isolated record gives the map,
spacing δ in µm and four signed movements in steps, facing
x and z then far x and z. The starting positions are from
the **first drawing**. Assume a fixed grid, g = 0, nearest
marks with ties up, one reuse of each stored value wherever
needed and no known vertical alignment. Compare a hidden
horizontal alignment with a known common one. There are
no new error terms.

Measure vertical displacements in the two existing local
coordinate systems. Write φ for the common outline phase in
those coordinates. On each side suppose the center reference
is at displacement −s from that side's zero level. The
observer can record the following integer for an initial
vertical displacement z.

    m(z) = floor((z − φ)/δ + ½)
    Starting count = m(z) − m(−s).

The reference gaps, when kept, are the step counts between
−1 − s, −s and 1 − s, in that order. Compare retaining
neither starting count, facing, far, both or facing minus
far. Supply no true position, group, error or hidden offset
to the warning.

The real number s is **unwrapped**, from −δ/2 to δ/2
inclusive. Endpoints one step apart give the same gap pattern
but different center indices. Use the same s on both sides
throughout one explanation. Compare a fixed known s, a
common unknown s with |s| ≤ ρ and separately possible s
values with the same bound. Use the same interval conventions
as [R415](../r415/REPLAY.md#a-bounded-unknown-difference)
for the bound 0 ≤ ρ ≤ δ/2.

Use 146 incompatible and 1,023 accurate pairs, compared on
each map in 14,925 comparisons and 29,850 orders. For each
accurate pair allow reversal of all signed quantities together.
Use only the forward order from a known original in the 1,380
comparisons between 100 misses and 138 moved passes. Keep 1,831
other pairs, two open readings and ten unchanged originals
outside the groups. “Combined” also requires both signed
circulation changes to agree under the [same numerical terms](../r397/REPLAY.md)
for that comparison, with 377 eligible links for pairs and 49
against an original. A rule expected to handle different numerical
assignments may encounter further conflicts. Assess each
individual conflict separately.

## Why the difference suffices

With no starting information and no reference, [R413](../r413/REPLAY.md#the-open-interval)
already excludes all conflicts for 0 < δ ≤ ⅔ and δ = 1, and
all known-original conflicts throughout. For **⅔ < δ < 1**
write h = δ/2, t = 3δ/2 − 1, w = 1 − δ, L = 2t = δ − 2w.
Use the representative of φ in (−h, h]. Then m(0) = 0.
The three cells A, B and C are (−t, t], (−h, −t] and (t, h].
They give gap pairs (1,1), (1,2) and (2,1). Effective
reference phase is φ + s modulo δ.

All four movement counts agree only on [six geometries](geometry.csv).
In AB the incompatible explanation uses outline cell A and
the accurate one B. Likewise for AC. Write F and B₀ for
the two initial heights in steps **from the marked local
zero**, for the proof only. Let ΔF and ΔB₀ be their differences
between the incompatible and accurate explanations.

| Geometry | Incompatible | Accurate in compared order | Cells | ΔF | ΔB₀ | ΔF − ΔB₀ | Conflicts |
|---|---|---|---|---:|---:|---:|---:|
| 22 | 3 → 19 | 23 → 0 | AC | −1 | 1 | −2 | 10 |
| 177 | 4 → 23 | 0 → 23 | AC | 0 | 1 | −1 | 6 |
| 481 | 9 → 13 | 0 → 13 | AC | 0 | 1 | −1 | 10 |
| 1425 | 15 → 23 | 0 → 23 | AB | −1 | 0 | −1 | 10 |
| 1577 | 17 → 21 | 0 → 21 | AB | −1 | 0 | −1 | 10 |
| 1893 | 19 → 20 | 0 → 23 | AB | −1 | 1 | −2 | 10 |

In **one explanation** both retained starting heights equal
the corresponding zero-based counts plus the same integer

    n = m(0) − m(−s).

Subtracting the far count from the facing count removes n.
Consequently the two explanations differ by ΔF − ΔB₀. No
entry in that column vanishes. This holds even if s differs
between explanations. It requires the same within-explanation
offset and phase on the two sides. A height difference read
from an uncalibrated image could also include a difference of
origins that has not been subtracted.

Reversing both drawings changes each start to the old end.
Each new starting count equals the old one plus its movement.
These movements already agree in both explanations. Thus
equality of the retained counts or their difference is invariant
under this reversal. The gap readings stay unchanged.

## One starting position and exact shifts

For each source cell (l, u] and target reference cell (a, b]
the allowed phases at a signed shift s are exactly

    (l, u] ∩ (a + nδ − s, b + nδ − s],   n = −1, 0, 1.

Indeed φ + s − nδ must lie in (−h, h]. That wrapping integer
n equals the center difference above, including when φ + s
lands on a boundary. The three copies suffice because
−δ < φ + s ≤ δ. The intersection is nonempty exactly when
the larger lower endpoint is strictly below the smaller
upper one.

For each family pair all admissible choices for the two
explanations, requiring the same target cell if both gaps
are kept. Let N be the first n minus the second. The two
reported starting differences are **ΔF + N** and **ΔB₀ + N**.
Test zero on the retained sides or take their difference.
With no starting height this reduces to [the R415 test](../r415/REPLAY.md#exact-intersections).
The [solver](../../../physics_first/ring_baseline.py) gives
witnesses from interval midpoints, reducing φ modulo δ only
after computing n.

### Coverage and thresholds

Each interval above changes availability only at a difference
of two endpoints plus an integer number of spacings. Include
both signed half-step endpoints. The complete set of cuts in
[−h, h] is 0, ±w, ±u and ±h with **u = min(L, 2w)**. This is
the signed form of the [R415 event set](../r415/REPLAY.md#exact-shifts-with-both-gap-counts).
Each interval is open at its two endpoints as a condition on
s. Test the cuts themselves separately. For bounding |s| use
0, w, u and h. Include both ends of [−ρ, ρ] and every interior
cut and intervening cell. Under a common bound first compare
both explanations at each one shift, then take the union.
With separate values take all admissible placements under
the bound before pairing them.

The following spacing regions cover every possible ordering
of the absolute cuts. Within each, the same endpoint comparisons
identify the allowed intersections for each n. A symbol at a
coincidence may be replaced by its equal partner.

| Region | Spacing | Cut order | Example |
|---|---|---|---:|
| low | (⅔, ¾) | 0 < u < w < h | 0.7 |
| thirds | ¾ | 0 < u = w < h | 0.75 |
| middle | (¾, ⅘) | 0 < w < u < h | 0.78 |
| half | ⅘ | 0 < w < u = h | 0.8 |
| high | (⅘, 1) | 0 < w < u < h | 0.9 |

Here u = L in the first three rows and u = 2w in the last.
They agree in the half row. At a coincidence of endpoints,
identified cuts are tested just once. The fine and unit controls
use δ = ⅔ and 1. The R413 exclusion applies directly at arbitrarily
fine positive spacing.

[Onsets](onsets.csv) holds the first admissible radius per
geometry in the two bounded cases. Availability can only
increase with the radius. Take the lower end of the first
matching interval, including it only if the endpoint itself
matches. Blanks denote no conflict. For any map or measurement,
discard unavailable geometries first. Take the smallest remaining
bound with equality if any tied bound includes it.

### Narrow with the facing count

Only geometry 1425 has signed links, orders 13285, 16435
and 19375. Use [the same joint circulation products](../r411/REPLAY.md#the-narrow-record).
Here ΔF = −1 and ΔB₀ = 0. To match the facing start requires
N = 1. With a common shift and no reference gaps, take a
small negative s, an A phase near zero and a B phase just
above −h. Only the second crosses the lower end, so its
n is −1. This works at any positive radius and fails at zero.
For the far start, zero shift already works.

With **both gaps and the facing start** we additionally need
the two reference phases in the same target cell. The A
phase exceeds the B phase by a distance strictly between
zero and h + t = δ − w. After removing the extra step for
N = 1, their distance exceeds w. Thus their common target
can only be A, and L must exceed w. This requires δ > ¾.

For a negative common s, the first phase must stay in A
while the second reaches A one step below. The first needs
|s| < L and the second |s| > w, by the exact intersections.
For positive s the first must reach A one step above and the
second enter A. These require s > 2w and 0 < s < δ − w
respectively. Intersect each case with [−h, h]. It follows
that the first common bound is **ρ > w** for δ > ¾. No
common shift works at or below ¾. For separately possible
shifts, any positive bound allows a small positive shift
carrying A to C with n = 0 and a small negative one carrying
B to C with n = −1. At zero shift the two gap pairs differ.

At δ = 0.8 and s = −0.3, [the figure](baseline.png) uses
φ = 0.15 and 0.45 modulo δ. The two saved starts are (−1,0)
and (−1,−1), with the same movements (0,2,0,−1) and reference
gaps (1,1). The ends are (1,−1) and (1,−2). See [Narrow](narrow.csv)
for zero, both half steps, the 0.2 threshold and nearby cases.

## How many comparisons survive?

[Results](results.csv) uses the sample spacing for each
region. Substitute the symbolic left and right limits for
other spacings in the region. Each singleton denotes an
exact endpoint. Other rows cover open intervals. The field
gaps = 1 keeps both ordered gap counts. A blank geometry
list means separation. [Witnesses](witnesses.csv) gives one
pair of possible alignments for each surviving geometry per
row at the displayed sample. Use the geometry's [earlier
orders](../r414/orders.csv) for map, record, signed assignments
and the eligible x cells. A known horizontal offset excludes
481 and 1577. All other surviving geometries admit any known
horizontal offset.

Eight subsets occur. Each entry below gives comparisons then
maximum disjoint comparisons. Each comparison admits a single
order. Individual possibilities need not be simultaneously
realizable. Disjoint means no record is used twice.

| Geometries | Position, x hidden | Position, x known | With circulation, either x |
|---|---:|---:|---:|
| None | 0 / 0 | 0 / 0 | 0 / 0 |
| 22 177 481 | 26 / 20 | 16 / 10 | 0 / 0 |
| 22 177 481 1425 1577 | 46 / 30 | 26 / 10 | 3 / 3 |
| 22 177 481 1425 1577 1893 | 56 / 30 | 36 / 10 | 3 / 3 |
| 177 481 | 16 / 16 | 6 / 6 | 0 / 0 |
| 177 481 1425 1577 1893 | 46 / 30 | 26 / 10 | 3 / 3 |
| 1425 1577 | 20 / 20 | 10 / 10 | 3 / 3 |
| 1425 1577 1893 | 30 / 20 | 20 / 10 | 3 / 3 |

[Groups](groups.csv) supplies per-map and overall counts
for each subset by problem, measurement and horizontal
condition. Both Upper maps lack signed links, distinguished
from separation on the retained fields. Matching lists
disjoint order IDs. Cover_alert and cover_accurate list
records touching every comparison. The two sizes agree,
certifying each maximum.

## Reader and independent controls

From the repository root run the [standard-library reader](../../../physics_first/ring_baseline_query.py)
with decimals or fractions in µm. It uses the R405 orders.
The default keeps the difference, omits reference gaps and
requires signed circulation. In fixed mode give a **signed**
amount. In common and separate modes give a nonnegative
radius. Omit the amount for all intervals and endpoints.
An example prints both starting counts and both gaps even
when the observation retains less.

    python -BS -m physics_first.ring_baseline_query --increment .8 --keep difference --measurement position
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep facing --gaps
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep facing --gaps --mode fixed --amount -.3 --order 13285 --horizontal known
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep facing --gaps --mode separate --amount .001
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep facing --amount .001
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep far --mode fixed --amount 0
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep both --measurement position --mode separate
    python -BS -m physics_first.ring_baseline_query --increment .75 --keep facing --gaps
    python -BS -m physics_first.ring_baseline_query --increment .9 --keep far --gaps --measurement position --horizontal known --mode fixed
    python -BS -m physics_first.ring_baseline_query --increment .8 --keep none --gaps --mode fixed --measurement position
    python -BS -m physics_first.ring_baseline_query --increment 2/3 --keep none --mode separate
    python -BS -m physics_first.ring_baseline_query --increment .8 --problem original --keep none

The [archive tests](../../../tests/test_ring_baseline_archive.py)
start with raw displacement coordinates. Minimize the distance
to each mark for all three outline levels and all three shifted
reference levels. Partition at the ties for both sets and at
the closed shift bounds. Compare the signed height changes
and selected starting positions directly, reversing both
records as a separate control. Test every interval and endpoint,
each first uncertainty, every witness, all membership lists,
matching and cover certificates, including a subset search
on each map. [Method tests](../../../tests/test_ring_baseline.py)
check the signed half steps, arbitrarily small shifts,
spacing coincidences, reduction to R415 and reader behavior.

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r416/replay.sh maps
    timeout 420 bash docs/physics-first/r416/replay.sh traces
    timeout 420 bash docs/physics-first/r416/replay.sh comparisons
    timeout 420 bash docs/physics-first/r416/replay.sh response
    timeout 420 bash docs/physics-first/r416/replay.sh rounding
    timeout 420 bash docs/physics-first/r416/replay.sh recording
    timeout 420 bash docs/physics-first/r416/replay.sh starts

Before and after each phase verify 23,738 earlier entries, 29 R374
interruption hashes, 950 bound inputs and 19 result hashes. Require
1,738 prerequisite and 1,768 targeted tests. Recover seven R375
and six R376 direct tables. Compare 365 generated files byte for
byte from R379 through R416. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411–R415. To keep room within the existing 420 s limit,
starts now runs the new six tables with 6,156 data rows, the
[figure](baseline.png) and the expanded tests in a separate
phase. Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
