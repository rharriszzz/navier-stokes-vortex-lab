# When two local phases and a common shift are unknown

[Report](../RING_COUPLING.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_coupling_check.py) · [Checks](resources.txt)

## Comparison and conventions

[Recover](../../../physics_first/ring_coupling_inputs.py) all eight
R419 tables, 5,479 rows and their earlier controls. Use the same
ten 9 mm maps. An incompatible pair of estimates (a) and an
accurate pair (b) must come from the same map. The 146 incompatible
and 1,023 accurate pairs give 14,925 comparisons and 29,850 orders,
including reversal of both signed readings in b together. Against
a known original the first drawing stays at 0. The 100 misses
and 138 moved passes give 1,380 orders. Keep 1,831 other pairs,
two open readings and ten unchanged references outside the groups.

Check positions alone and then also require the signed circulation
changes. Preserve the 377 pair links, 49 known-original links,
products, allowances and [common numerical assignments](../r397/REPLAY.md).
Each explanation uses one fixed grid through both drawings, g = 0,
reuse and nearest marks with ties going to the larger index. The
horizontal phase is common to both sides. If known, it must agree
across explanations too.

Work in µm. For known spacing 0 < δ ≤ 1 write

    m(t, p) = floor((t − p)/δ + ½)
    h = δ/2,    0 ≤ ρ, ν ≤ h.

Take facing and far vertical phases p and q in (−h, h]. Their
difference is λ = q − p modulo δ, with |λ| ≤ ν on the shorter
arc. The two signs at half a step are equivalent
for the lag constraint. Within one explanation shift both
reference centers to −s from their respective zeros, |s| ≤ ρ.
The reference positions stay fixed through redrawing. Phases,
signed lag and signed shift can differ between explanations.
These are unknown offsets in the record of positions. The
velocity and the actual drawing coordinates stay fixed.

Keep all four signed movements, facing x and z then far x and z.
At starting height t save m(t, p) − m(−s, p) on the facing
side, and likewise with q on the far side. Keep both counts
or just their difference facing minus far. Optionally save
the lower and upper gaps, in that order on each side, between
the marks at −1−s, −s, 1−s. No hidden phase, true position,
error or label enters the record. If movements and starts
agree, reversing both drawings adds the same changes to the
two records, including for the difference alone.

## Necessary bounds

By the [movement check](../r419/REPLAY.md#which-orders-can-match)
only seven geometries can survive. For δ ≤ ⅔ the least number
of steps for 2 µm exceeds the largest for 1 µm. At δ = 1 they
give two and one. Each surviving geometry needs those two
distances to agree on at least one side, so take **⅔ < δ < 1**.
Let w = 1 − δ and c = h − w. Both are positive. The three
phase cells give the lower and upper step counts for the
levels −1, 0, 1.

| Cell | Phase | Gaps |
|---|---|---|
| B | (−h, −c] | 1, 2 |
| A | (−c, c] | 1, 1 |
| C | (c, h] | 2, 1 |

A shifted reference has phase p′ = p + s − nδ in (−h, h],
where n = m(0, p) − m(−s, p) belongs to {−1, 0, 1}.
Add n to the starting count at exact center. For the far
phase q use the same shift and its own crossing number.
Saving both ordered gaps specifies the cell of each new phase.

At exact centers let f and b be the facing and far starting
counts in the incompatible pair minus those in the accurate
pair. Denote the crossing difference facing minus far by J in
the incompatible pair and K in the accurate pair. A match of
the starting differences requires

    J − K = b − f.

A common shift of at most half a step allows at most one
direction of crossing in each explanation, so |J| and |K|
are at most one. At zero shift or zero lag each difference
vanishes, recovering [R419](../RING_LAG.md) and [R416](../RING_BASELINE.md).

The [39 matching patterns](patterns.csv) from the 207 movement
matches with horizontal choices fall into four cases. Letters
give facing and far in the incompatible pair, then facing and
far in the accurate pair. The order of the cells is B, A, C.

| Patterns | b − f | Test |
|---:|---:|---|
| 28 | 1 | A single crossing difference is enough |
| 2 | 3 | Two differences cannot supply three steps |
| 4 | 2 | First two cells BA or AC exclude J = 1 |
| 5 | 2 | First two cells AA allow further testing |

The 28 patterns belong to geometries 177, 481, 1425 and 1577.
Every positive pair of allowances suffices for **each geometry**,
using one of the constructions below. The other geometries
are 22, 1893 and 2205. For them we need J = 1 and K = −1.

### Two steps without gap counts

In the first explanation, J = 1 requires p > q, since the
crossing number increases monotonically with phase. Thus BA
and AC cannot work. With both phases in A at least one must
cross the end of (−h, h]. That needs |s| > h − c = w.
A shift of exactly w from c lands at h, which still belongs
to this interval. The lower endpoint −c is excluded. Hence
**ρ > w and ν > 0** are necessary.

### Two steps with gap counts

In the first explanation let D = p − q. The two starting
phases are in A, so 0 < D < 2c. Their shifted difference is
D − δ < 0. In the second explanation K = −1 requires the
opposite ordering, with a strictly positive shifted difference.
To have the same two shifted cells in both explanations the
facing and far shifted phases must therefore **all lie in
one cell**. Two distinct cells would fix their ordering.

That cell must be A. For a positive shift, the crossing
phase after wrapping is at most zero, and the other is
greater than −c. They cannot both be in C or both in B.
For a negative shift the wrapped phase is positive and the
other is at most c, with the same conclusion.

Going from A across the wrap and back into A takes |s| > δ − 2c.
Also δ − D < 2c from the shifted phases. Together with D < 2c
this gives

    2w < D < δ − 2w,   min(D, δ − D) > 2w.

We need **ρ > 2w and ν > 2w**. This is possible only at
δ > ⅘. The proof uses only the difference in starting
heights. The examples below agree on both counts separately.

## Constructions reaching the open regions

Each triple below gives (p, q, s) for one explanation. Reduce
phases modulo δ when computing mark indices. Choose the same
horizontal cell A in both explanations except for 481 and 1577,
which require A against B and A against C respectively. Knowing
the horizontal phase eliminates those two. For the others all
matching horizontal choices include every equal-cell pair.

### One step even with the gap counts

Set e = min(w/4, c/4, ρ/2, ν/2) > 0. Both lags have magnitude
2e. In the first row crossing numbers are (0, 0) and (0, 1).
In the second row they are (0, 0) and (−1, 0).

| Geometries | Cells | Incompatible | Accurate | Shifted cells on each pair |
|---|---|---|---|---|
| 177, 481 | BABC | (−c−e, −c+e, −2e) | (−h+e, h−e, 2e) | BB |
| 1425, 1577 | ACBC | (c−e, c+e, 2e) | (−h+e, h−e, −2e) | CC |

In both rows the proposed shifts have opposite signs and
the proposed lags have opposite signs. Both remain unknown
within the same respective bounds. This construction also
covers records that omit the gap counts.

### Two steps with gaps omitted

Set e = min(w/4, c/4, (ρ−w)/2, ν/2) > 0. Both lags again
have magnitude 2e. In the middle row crossings are (0, −1)
and (−1, 0). In the other two they are (1, 0) and (0, 1).

| Geometry | Cells | Incompatible | Accurate |
|---|---|---|---|
| 22 | AACC | (c−e, c−3e, w+2e) | (h−3e, h−e, 2e) |
| 1893 | AABB | (−c+3e, −c+e, −w−2e) | (−h+e, −h+3e, −2e) |
| 2205 | AABC | (c−e, c−3e, w+2e) | (−h+e, h−e, 2e) |

### Two steps with both gaps saved

Set e = min(w/4, c/4, (δ−4w)/4, (ρ−2w)/2, (ν−2w)/4) > 0.
Use the same s = 2w + 2e in both explanations. In the
incompatible pair set (p, q) = (c−e, c−2w−3e). The accurate
pair uses the following phases.

| Geometry | Cells | p | q |
|---|---|---|---|
| 22 | AAAC | c−2w−3e | c+e |
| 1893 | AABA | −c−e | c−e |
| 2205 | AABC | −c−e | c+e |

Indeed 3e < δ−4w keeps c−2w−3e above −c. All lags have
magnitude at most 2w+4e. The crossings are (1, 0) in the
first explanation and (0, 1) in the second. All four shifted
phases are in A. Substitution in the starting counts now
gives equality on both sides separately. Thus the necessary
bounds are sufficient throughout the open regions, with no
attainment at either lower threshold.

## Narrow example

At δ = 0.8 take ρ = ν = 0.001. With zero horizontal phase,
the [example for 1425](examples.csv) gives the same two
starting heights relative to the saved references, the
same four signed movements (0, 2, 0, −2) and the same
lower and upper gaps (2, 1) on each side.

| Pair | Facing phase | Far phase | s | λ | Start in steps |
|---|---:|---:|---:|---:|---|
| 15 → 23 | 0.1995 | 0.2005 | 0.001 | 0.001 | −1, 0 |
| 0 → 23 | 0.4005 | 0.3995 | −0.001 | −0.001 | −1, 0 |

In the accurate pair the starting positions are both local
zeros. Its displaced facing reference changes mark, while
the far reference stays on its original mark. The record
therefore shows the same start as the incompatible pair.
The three [linked orders](orders.csv) 13285, 16435 and
19375 occur at Narrow widths 0, 0.1875 and 0.5 mm. Each
retains the earlier signed circulation match. Neither
Upper map has a signed link even before position checks.

## Counts and verification

The [orders](orders.csv) retain the 66 direction matches,
their templates and the number of steps to recover. The
template identifies the geometry's construction with gaps
saved. [Limits](limits.csv) lists 196 joint infima, blank
when no conflict is possible. Ranges in [results](results.csv)
are singletons if the endpoints agree and open otherwise.
The 344 choices cover both ways of retaining the start,
both gap choices, thresholds and half steps. The seven
spacings retain the earlier controls. Only ⅔, ⅘ and 1
change the existence conditions here.

[Witnesses](witnesses.csv) gives 720 constructions with
actual phases in [0, δ), signed shifts, lags, jumps,
shifted cells, steps, starts, ends and gaps. It includes
values omitted from the chosen record to permit checking.
[Examples](examples.csv) contains 31 tests at 0.8 and
0.9 µm, including exact contact.

[Groups](groups.csv) gives 264 counts by map, known original
or pair, measurement and horizontal information. Each entry
below gives comparisons followed by the maximum using mutually
disjoint records. Each comparison has only one matching order.
The totals are possibilities for individual records. They
need not coexist. The matching and the equal-size cover on
the two sets of records certify each maximum.

| Geometries | Position, x hidden | Position, x known | With circulation, either x |
|---|---:|---:|---:|
| None | 0 / 0 | 0 / 0 | 0 / 0 |
| 177 481 1425 1577 | 36 / 30 | 16 / 10 | 3 / 3 |
| 22 177 481 1425 1577 1893 2205 | 66 / 30 | 46 / 10 | 3 / 3 |

### Independent continuous check

The [archive tests](../../../tests/test_ring_coupling_archive.py)
reconstruct movement matches from absolute coordinates and
audit the whole range of spacings. They do not use the
[constructive code](../../../physics_first/ring_coupling.py).
Enumerate all four crossing numbers in {−1, 0, 1}, comparing
starts in both directions. If gaps are saved use all nine
possible pairs of target cells, otherwise the full (−h, h]
on each side. There are 7,540 assignments after matching
the retained starts across all four observation choices.

For each explanation use variables 0, −s, p, q. The two
source cells constrain p and q. The lifted target cells
constrain p + s and q + s. Bound −s on both sides and
q − p within ν of kδ for k in {−1, 0, 1}. Include all
three choices separately in each explanation.

Each condition bounds a difference of two variables from
above. Draw the directed edge from the subtracted variable
to the other. Feasibility requires every directed cycle to
have nonnegative total, strictly positive if any one edge
excludes equality. This is also sufficient. With finitely
many simple cycles, all strict edges can then be tightened
by a sufficiently small common amount. Shortest path distances
give feasible variables for the tightened system. Translate
to put the first vertex at zero.

Sum the 20 simple cycles on four vertices. In units of h,
each sum is affine in w/h, ρ/h and ν/h with nonnegative
coefficients on the last two. Intersect the following tests
in 0 < w/h < 1 for the two explanations.

1. Put one allowance at its proposed lower bound capped at
   h and the other at h. For a minimum of two upper bounds,
   test each separately. Neither choice of allowance admits
   any solution, including contact.
2. Put both at the proposed lower bounds strictly below h.
   Permit zero on a strict cycle only when increasing the
   allowances increases that sum. This tests arbitrary
   simultaneous positive excess. The union covers all
   0 < w/h < 1 for the first 36 and for the next 30 without
   gaps. With gaps the next 30 cover precisely 0 < w/h < ½.

The same tests compare every saved witness to direct nearest
marks at absolute coordinates, breaking ties toward the higher
index. They check reversal, group membership, missing links,
covers and disjoint maxima by subset enumeration.

## Reader

From the repository root use the [standard-library reader](../../../physics_first/ring_coupling_query.py)
with exact decimals or fractions in µm. It reads R405 orders
and defaults to the starting height difference without gap
counts. Give one allowance to list the other, both to see
a witness, or neither for the complete partition. A missing
signed link is reported separately.

    python -BS -m physics_first.ring_coupling_query --increment .8
    python -BS -m physics_first.ring_coupling_query --increment .8 --radius .001 --lag-bound .001 --gaps --keep both --measurement combined --order 13285
    python -BS -m physics_first.ring_coupling_query --increment .8 --radius .001 --lag-bound .001 --gaps --horizontal known --limit 0
    python -BS -m physics_first.ring_coupling_query --increment .8 --radius .2 --lag-bound .001 --order 22
    python -BS -m physics_first.ring_coupling_query --increment .8 --radius .201 --lag-bound .001 --order 22
    python -BS -m physics_first.ring_coupling_query --increment .8 --radius .4 --lag-bound .4 --order 2205 --gaps
    python -BS -m physics_first.ring_coupling_query --increment .9 --lag-bound .2 --gaps
    python -BS -m physics_first.ring_coupling_query --increment .9 --gaps --radius .201 --lag-bound .201 --keep both --order 2205
    python -BS -m physics_first.ring_coupling_query --increment .9 --gaps --radius .201 --lag-bound .201 --limit 0
    python -BS -m physics_first.ring_coupling_query --increment .9 --gaps --radius 0 --lag-bound .45
    python -BS -m physics_first.ring_coupling_query --increment .9 --radius .45 --lag-bound 0
    python -BS -m physics_first.ring_coupling_query --increment 2/3
    python -BS -m physics_first.ring_coupling_query --increment .9 --problem original
    python -BS -m physics_first.ring_coupling_query --increment .9 --measurement combined --map upper .5

## Clean replay

In a fresh disk export run each command separately from
the repository root. Set WATER_PYTHON, WATER_SCIPY_PATH
and WATER_PLOT_PYTHON if needed. The [driver](replay.sh)
uses [the shared setup](../r387/phases.sh), one numerical
thread, 1,536 MiB address space and 420 s per command and
phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r420/replay.sh maps
    timeout 420 bash docs/physics-first/r420/replay.sh traces
    timeout 420 bash docs/physics-first/r420/replay.sh comparisons
    timeout 420 bash docs/physics-first/r420/replay.sh response
    timeout 420 bash docs/physics-first/r420/replay.sh rounding
    timeout 420 bash docs/physics-first/r420/replay.sh recording
    timeout 420 bash docs/physics-first/r420/replay.sh starts

Before and after each phase verify 27,739 earlier entries,
29 R374 interruption hashes, 1,033 bound inputs and 20 result
hashes. Require 1,855 prerequisite and 1,886 targeted tests,
seven R375 and six R376 direct tables. Reproduce 397 files
from R379 through R420 byte for byte. Response includes the
R405 exact optimization checks. Rounding covers R406–R410.
Recording covers R411–R415. Starts covers R416–R420 including
the seven new tables with 1,660 data rows, the [figure](coupling.png)
and expanded tests. Preserve [the stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
