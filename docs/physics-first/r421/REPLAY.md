# When the directions of the two offsets are reported

[Report](../RING_SIGNS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_signs_check.py) · [Verification](resources.txt)

## What a conflict means

On a single 9 mm map take two drawings of the facing and
far outlines. They give two estimates of the initial slowing
due to the partner. Can an incompatible pair of estimates
(a) leave the same record as an accurate pair (b)? The
[groups and strict 1% tests](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
score the comparisons. A warning sees only the retained readings
and calibration information. A separation result covers these
groups and this uncertainty model only.

The [input check](../../../physics_first/ring_signs_inputs.py)
rebuilds all seven R420 tables, 1,660 rows and their earlier
controls. Keep the ten maps and the [fixed choices](PLAN.md).
The 146 incompatible and 1,023 accurate pairs give 14,925
same-map comparisons. Try both relative orders, reversing **both**
movements on each side and both signed circulation changes together
when reversing a pair. With an identified original, the first
drawing stays at 0. The 100 misses and 138 moved passes give
another 1,380 comparisons with a single order each. This gives
31,230 orders. The 1,831 other pairs, two open readings and ten
unchanged references stay outside the selected groups.

First compare positions. Then also require both signed circulation
changes. Keep all 377 pair and 49 original [links](../r405/orders.csv),
including products, linked residuals and the
[common assignment of numerical terms](../r397/REPLAY.md). Changing
how a position is recorded leaves these quantities fixed.

## Reading the offsets

Use µm, g = 0, one stationary grid per explanation, reuse and nearest
marks with ties to the higher index. Write

    0 < δ ≤ 1,    h = δ/2,    0 ≤ ρ, ν ≤ h
    m(t,p) = floor((t − p)/δ + ½)
    λ = (q − p + h) modulo δ − h.

The horizontal phase is shared between sides. If known, require
it to agree between explanations. The vertical phases are p on
the facing side and q on the far side. The shorter signed difference
λ is **far minus facing**, in [−h,h). A half step has the single
answer negative. Shift both reference centers to **−s** relative
to their local zeros. Hence a positive s places both centers below
zero. The displacement itself has two distinct half-step choices.
Each explanation may choose its own p, q and s with |s| ≤ ρ and
|λ| ≤ ν.

Save the four signed movement counts and each starting height
m(t,p) − m(−s,p), or just facing minus far. Use q on the far
side. If gaps are saved, record the counts between −1−s, −s
and 1−s in increasing order, on each side separately. Keep
the references stationary. Reversing both drawings negates the
movements and adds them to the starts. Equal saved starts or
differences thus remain equal on reversal. Signs and gaps stay
fixed.

The two hypothetical calibration readings are the signs of s
and λ. For each use one of the following choices.

| Choice | Condition on the two explanations |
|---|---|
| `hidden` | No sign comparison |
| `reported` | Same sign, allowing any common answer |
| `negative`, `zero`, `positive` | Both give the specified answer |

A count with `reported` is the **union** over possible answers.
Count each matching comparison once. Adding counts for the
individual signs could count the same comparison more than once.

## Exact conditions

The [movement test](../r419/REPLAY.md#which-orders-can-match)
leaves [seven geometries](geometry.csv) and 66 orders. Every
surviving geometry needs a 2 µm movement to have the same step
count as a 1 µm movement on at least one side. This is impossible
for δ ≤ ⅔ and at δ = 1. The identified-original comparisons are
already separated. None of these exclusions needs sign information.

In the remaining range **⅔ < δ < 1** put **w = 1 − δ**. Require
**ρ > 0 and ν > 0**. A zero allowance or a reported zero removes
all matches. With s = 0 both references are exact. With λ = 0 a
shift changes both starting counts equally. These are the
[R419](../RING_LAG.md) and [R416](../RING_BASELINE.md) controls.

The table gives the conditions for a possible match with **all
four gaps** saved. Each row gives the number of comparisons to
include if the corresponding condition holds. “Either” means the
result is the same for the two ways of saving the start.

| Geometries | Count | Starts | Neither sign | s only | λ only | Both signs |
|---|---:|---|---|---|---|---|
| 177, 1425 | 16 | Either | Always | ρ > w | ν > w | ρ > w and ν > w |
| 481, 1577 | 20 | Difference | Always | ρ + ν > w | Always | ρ + ν > w |
| 481, 1577 | 20 | Both | Always | ρ > w | Always | ρ > w |
| 22, 1893, 2205 | 30 | Either | Both > 2w | Both > 2w | Both > 2w | Both > 2w |

Here “Both > 2w” refers to **both allowances**. The last row
is possible only for δ > ⅘. Known horizontal alignment removes
481 and 1577, which require different horizontal cells. Only
three orders of 1425 fit the two signed circulation changes.
Neither Upper map has a signed pair link even before checking
positions.

**Without the gaps**, both ways of keeping the starts give
the following counts for the four reporting choices.

| Geometries | Count | Neither sign | s only | λ only | Both signs |
|---|---:|---|---|---|---|
| 177, 481, 1425, 1577 | 36 | Always | Always | Always | Always |
| 2205 | 10 | ρ > w | ρ > w | ρ > w | ρ > w |
| 22, 1893 | 20 | ρ > w | ρ > w | ρ > w and ν > w | ρ > w and ν > w |

At fixed spacing these bounds are strict. Contact fails the
individual test, though another alternative may still work.
They include arbitrarily small positive excess, as well as
allowances exactly h. The hidden columns reproduce all
[344 R420 regions](../r420/results.csv) and the 264 associated
counts and certificates.

### If the actual answers are known

[Rules](rules.csv) includes all 700 selections of geometry,
starts, gaps and the two sign choices. After the spacing and
positive-allowance checks above, read adjacent letters as “and”
and a vertical bar as “or”. `always` needs no further condition.
`never` has no match.

| Letter | Strict condition | Letter | Strict condition |
|---|---|---|---|
| R | ρ > w | L | ν > w |
| S | ρ + ν > w | T | ρ + ν > δ − w |
| U | ρ > 2w | V | ν > 2w |

For instance with gaps, both starts and both answers positive,
geometry 22 needs UV and 1893 has no match. Reverse just the
answer for s and the two roles exchange. Geometry 2205 needs
negative λ if its sign is reported. Without gaps, geometry 177
with the starting difference, s negative and λ positive has rule
`T|RL`. At δ = 0.7, ρ = 0.2 and ν = 0.2 the sum equals δ − w.
At ν = 0.201 the sum crosses that boundary and a match is
possible. The [examples](examples.csv) also test the second
diagonal at δ = 0.9.

### Why save both heights?

Take the facing and far start counts of the two explanations
in [order 481](examples.csv). Set δ = 0.8, ρ = 0.100 and
ν = 0.101. Both values of s are positive and both values of λ negative.
All phases and offsets below are in µm.

| Drawings | Horizontal phase | Facing phase | Far phase | s | λ | Starts |
|---|---:|---:|---:|---:|---:|---|
| 9 → 13 | 0 | 0.300625 | 0.199875 | 0.0995 | −0.10075 | 1, 1 |
| 0 → 13 | 0.5 | 0.41275 | 0.33725 | 0.0500 | −0.0755 | 0, 0 |

Both give steps (2, 0, 0, −2), starting difference zero and
gaps (1, 2, 2, 1). The two proposed starts differ by a common
step, which subtraction hides. Both proposals also fit ρ = ν =
0.15 in the [figure](signs.png). With the individual starts kept,
**no** matching explanation exists at these bounds. With just
the difference, reducing the sum to 0.200 rules out the match.

### Narrow example

At δ = 0.8 with both starts and all gaps, consider
[order 13285](../r420/orders.csv) on Narrow. The
[earlier example](../r420/REPLAY.md#narrow-example) used
opposite signs. At ρ = ν = 0.201 we can match **both signs**
as well. The horizontal phase is zero in both explanations.

| Drawings | Facing phase | Far phase | s | λ | Starts |
|---|---:|---:|---:|---:|---|
| 15 → 23 | 0.1005 | 0 | −0.1005 | −0.1005 | −1, 0 |
| 0 → 23 | 0.40025 | 0.19975 | −0.2005 | −0.2005 | −1, 0 |

All four reference gaps give one step. In both records the
movements are (0, 2, 0, −1) and the final heights (1, −1).
The second explanation starts at the two local zeros. Only
its facing reference changes mark, so its relative heights
agree with the first. Orders 13285, 16435 and 19375 at
widths 0, 0.1875 and 0.5 mm retain their signed circulation
links. Equality at 0.200 on either allowance excludes all
three, for every common pair of answers.

**Omit the four gaps** and even ρ = ν = 0.001 admits a
different match. Use phases (0.79975, 0.00025) against
(0.40025, 0.40075). Both use s = −0.0005 and λ = +0.0005.
These give the same starts and movements as above. The gap
counts would be (1, 1, 1, 1) against (2, 1, 1, 2).

## Deriving the conditions

### Enumerate the possible marks

Set c = h − w. Represent each phase in (−h,h] and use the
[three cells](../r420/REPLAY.md#necessary-bounds) below.
The left endpoint of each cell is excluded and the right
endpoint included by the tie convention.

| Cell | Phase | Steps below, above |
|---|---|---|
| B | (−h,−c] | 1, 2 |
| A | (−c,c] | 1, 1 |
| C | (c,h] | 2, 1 |

Enumerate the two cells on each explanation and retain movement
matches. The 39 vertical combinations give 207 matches with
horizontal choices. If the reference displaces the effective
phase by s, its new cell contains p + s − nδ, where
n = m(0,p) − m(−s,p) is the change to add to the starting
and ending counts. With a common s the two n values lie in
{0,1} for positive s and {−1,0} for negative s. Match the
specified starts after adding these changes, keeping the
ordered pair of new cells equal between explanations if
gaps are saved. Otherwise use (−h,h] for each new cell.

### Eliminate the phases in one explanation

The [construction](../../../physics_first/ring_signs.py) treats
the two signs of λ by exchanging the roles of p and q for
the negative sign. In this order take K = 0 or −δ and require

    K < q − p < K + ν.

Interior witnesses suffice. To see why, fix s and the old
and new cells. The allowed intervals of p and q are each
open on the left, closed on the right. If nonempty they
have positive width. Their difference is **open at both
ends**. A permitted nonzero lag at its bound can be moved
slightly inward. This also covers λ = −h. An unreported
zero lag can be perturbed if ν is positive. An unreported
zero shift can likewise be perturbed because all the
nonempty intersection tests in s below are strict. A
*reported* zero instead invokes the earlier separation
control. The independent check keeps all exact endpoints.

Write the facing and far source intervals as (a,b] and
(e,f], in the order just chosen. Lift each target cell by
adding its own nδ to get (u,v] and (g,l]. The allowed
intervals are

    max(a,u−s) < p ≤ min(b,v−s)
    max(e,g−s) < q ≤ min(f,l−s).

Require both intervals to be nonempty and their difference
to meet (K,K+ν). Expanding these four comparisons gives

    max(a−f,u−l) + K < 0
    max(e−b,g−v) − K < ν
    max(A,B−ν) < s < min(C,D+ν)

    A = max(u−b,g−f,u−f+K)       B = g−b−K
    C = min(v−a,l−e,l−a−K)       D = v−e+K.

For negative s replace (A,B,C,D) by (−C,−D,−A,−B) so the
interval is for |s|. For either sign replace A by max(A,0).
The last interval meets (0,ρ] precisely when

    A < C
    ρ > A
    ν > max(B−C,A−D,(B−D)/2)
    ρ + ν > B.

These inequalities and the first two shift-independent tests
are necessary and sufficient. For each compatible pair of
explanations take the larger lower bound on each of ρ, ν
and their sum, then take the union over discrete choices.
For a witness take the midpoint of the clipped shift interval,
then a midpoint of the allowed q − p interval and finally a
midpoint for p. Undo any exchange of the two phases. Check
the saved readings in both directions.

### Reduce the result to the six tests

For a selected δ, the two axes of the allowance square have
levels 0, w, 2w and h clipped to the square. Two diagonal
lines give ρ + ν = w and ρ + ν = δ − w. The [partition](../../../physics_first/ring_signs_regions.py)
splits ρ wherever either diagonal crosses a level of ν,
then splits ν at the levels and the diagonals. Keep each
contact separately. In units of h, set x = w/h. The ρ
cuts that can enter the square are

    0, 1, x, 2x, 1−x, 2−2x, 2−3x.

The order can change in the square only at x = ⅓, ⅖, ½,
⅔. With δ = 2/(2+x) these are **6/7, 5/6, 4/5 and 3/4 µm**.
The outer spacing endpoints are ⅔ and 1. This partition
includes extra cuts for reporting individual answers. The
four reporting choices in the main tables need fewer.

[Profiles](profiles.csv) records each spacing interval and each
singleton by its endpoints. Different endpoints mean an open
interval. Each profile lists the letters of all true tests.
`base` means positive allowances with no additional test true.
`off` means an excluded spacing or a zero allowance. There are
17 positive profiles plus `off`. For each, the row with
representative 1 supplies the point used for [results](results.csv)
and [witnesses](witnesses.csv). The driver checks all 101
profile rows and chooses short expressions for the resulting
truth sets. Fitting these expressions at the selected points
is only a proposal. The next calculation proves them over
the whole domain.

### Independent proof over all three parameters

The [cycle check](../../../tests/ring_signs_cycles.py) starts
from absolute drawing coordinates. It uses neither the preceding
phase elimination nor its witness formulas. Include all four
reference jumps in {−1,0,1}, checking the selected starts on
both orientations. Try all nine pairs of target cells when
saving gaps. This gives 7,540 assignments across both choices
of starts and gaps. An assignment may still be infeasible.

Use units of h and parameters (x,y,z) = (w,ρ,ν)/h. In one
explanation the four variables are 0, −s, p and q in those
units. Bound p and q by their source cells, p+s and q+s by
the lifted targets. Constrain the shift by its bound and
by its sign when reported. For each wrap
k in {−1,0,1} constrain q−p−2k to [−z,z] and require it
to be strictly below 1. Intersect with the reported lag sign.
Keep the zero answer as an equality. Both explanations use the
same answers and different variables. For an unreported sign
the graph allows zero and either direction without restriction.

Each upper bound on a difference gives a directed edge.
A simple cycle needs nonnegative sum, strictly positive if
one of its edges is strict. These tests suffice. Finitely
many simple cycles allow every strict edge to be tightened
by a common positive amount while keeping all cycle sums
nonnegative. Shortest paths from an extra source then give
feasible potentials. Subtract the first potential to anchor
zero. This construction handles open as well as closed bounds.

Sum all 20 simple cycles on four vertices, including both
choices on any parallel edge. Across 660 local combinations
of cells and jumps, all wraps and all signs, discarding
constant truths and impossible branches leaves **22 distinct
affine tests** on 0 < x < 1, 0 ≤ y,z ≤ 1. They include
the six proposed cuts and both zero tests.

1. Express the z boundaries as planes over (x,y). Include
   both box faces. Project pairwise crossings and every
   z-independent test to lines in y or points in x.
2. Project crossings of the y lines, including the two
   remaining box faces, to x. On every resulting open
   interval all line orders are fixed. Treat each exact
   contact as a separate case.
3. At every such x, repeat the procedure in y and then z,
   testing every boundary and midpoint between consecutive
   boundaries. This represents every possible ordering and
   equality of the affine tests. It gives 2,289 points
   with 176 distinct truth sets.
4. Intersect cycle tests for each wrap and take the union
   over wraps. Intersect the two explanations, then take
   unions over allowed cells, jumps and common answers.
   Compare all 700 rules to those sets, including reported
   zero, the half steps and the unreported controls.

The [archive tests](../../../tests/test_ring_signs_archive.py)
also read each of the 4,394 stored witnesses by absolute
nearest marks with ties up. They recheck gaps, jumps,
movements, starts, reversal, answers and horizontal cells.
The [additional check](../../../tests/check_ring_signs.py)
compares the constructive solver to the independent proof
at all 1,602,300 combinations of points and rules. It checks
397,572 constructions in both directions.

## Counting distinct comparisons

[Groups](groups.csv) gives 1,408 rows for the 16 distinct
sets of matching geometries. Use the `geometries` field in
[results](results.csv) to look up the appropriate group by
map or overall, pairs or original, position or combined,
horizontal phase hidden or known. A blank set has no matches.
`no link` means circulation already excluded every order.
`separated` means positions separated the eligible orders.
Each surviving comparison has only one matching order.

For each set take a matching of incompatible and accurate
records sharing no record on either side. Any cover by records
that touches every comparison bounds this size from above.
The file supplies both a matching and an equal-size cover.
The independent tests check them and enumerate subsets on
each map. Counts below give comparisons followed by this
disjoint maximum.

| Example set | Position, x hidden | Position, x known | With circulation, either x |
|---|---:|---:|---:|
| None | 0 / 0 | 0 / 0 | 0 / 0 |
| 481, 1577 | 20 / 20 | 0 / 0 | 0 / 0 |
| 177, 481, 1425, 1577 | 36 / 30 | 16 / 10 | 3 / 3 |
| All seven | 66 / 30 | 46 / 10 | 3 / 3 |

Disjoint records do not imply that all proposed alignments
can occur together. These are existence checks per comparison.

## Reader

From the repository root, the [standard-library reader](../../../physics_first/ring_signs_query.py)
takes decimal or fractional lengths in µm. Supply neither bound
to list the exact rules at that spacing, one bound to slice the
other into open intervals and singletons, or both to construct
matching records. Default to hidden signs, starting difference
and no gaps. The construction prints the offsets separately
from what is actually recorded.

    python -BS -m physics_first.ring_signs_query --increment .8
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --shift-sign reported --lag-sign reported
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --keep both --shift-sign reported --radius .2
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --lag-sign reported --lag-bound .15 --horizontal known
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --radius .15 --lag-bound .15 --limit 0
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --radius .15 --lag-bound .15 --shift-sign reported --lag-sign reported --limit 0
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --radius .15 --lag-bound .15 --shift-sign reported --lag-sign reported --keep both
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --radius .1 --lag-bound .101 --shift-sign reported --lag-sign reported --order 481
    python -BS -m physics_first.ring_signs_query --increment .8 --gaps --radius .201 --lag-bound .201 --keep both --shift-sign reported --lag-sign reported --measurement combined --order 13285
    python -BS -m physics_first.ring_signs_query --increment .8 --radius .001 --lag-bound .001 --keep both --shift-sign negative --lag-sign positive --measurement combined --order 13285
    python -BS -m physics_first.ring_signs_query --increment .9 --gaps --keep both --shift-sign positive --lag-sign positive --radius .45 --lag-bound .45 --limit 0
    python -BS -m physics_first.ring_signs_query --increment .9 --gaps --keep both --shift-sign zero --lag-sign positive
    python -BS -m physics_first.ring_signs_query --increment .7 --shift-sign negative --lag-sign positive --order 177
    python -BS -m physics_first.ring_signs_query --increment 2/3 --shift-sign reported
    python -BS -m physics_first.ring_signs_query --increment .9 --problem original
    python -BS -m physics_first.ring_signs_query --increment .9 --measurement combined --map upper .5

## Clean replay

Use a fresh disk export and run each phase separately from
the repository root. Set WATER_PYTHON, WATER_SCIPY_PATH and
WATER_PLOT_PYTHON as needed in the [shared setup](../r387/phases.sh).
The [driver](replay.sh) uses one numerical thread and 1,536 MiB
address space. Limit each command and each phase to 420 s.
On daisy the [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r421/replay.sh maps
    timeout 420 bash docs/physics-first/r421/replay.sh traces
    timeout 420 bash docs/physics-first/r421/replay.sh comparisons
    timeout 420 bash docs/physics-first/r421/replay.sh response
    timeout 420 bash docs/physics-first/r421/replay.sh rounding
    timeout 420 bash docs/physics-first/r421/replay.sh recording
    timeout 420 bash docs/physics-first/r421/replay.sh starts
    timeout 420 bash docs/physics-first/r421/replay.sh signs

Before and after each phase verify 28,792 previous entries,
29 R374 interruption hashes, 1,054 bound inputs and 23 result
hashes. Require 1,886 prerequisite and 1,922 targeted tests.
Reproduce the 13 R375 and R376 direct tables, R405 optimization
checks and 397 earlier products. The separate signs phase adds
seven tables with 8,458 data rows and [one figure](signs.png),
for 405 products in total.

The two optional [detailed checks](../../../tests/check_ring_signs.py) use the same resource settings.
Run them separately in addition to the targeted suite to compare
every point and every reader selection as described above.

    timeout 420 python -BS -m tests.check_ring_signs points
    timeout 420 python -BS -m tests.check_ring_signs reader

[Recorded checks](resources.txt) · [Water interpretation](../RING_SIGNS.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
