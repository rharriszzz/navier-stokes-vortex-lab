# Which reference gaps do we need?

[Report](../RING_GAPS.md) · [Figure](gaps.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Recorded checks](resources.txt)

## Hold the experiment fixed

Two drawings of a ring pair on the same 9 mm map give two estimates
of the initial slowing due to the partner. Can an incompatible pair
of estimates (a) leave the same record as an accurate pair (b)?
Use the [two groups and 1% tests](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
and the [fixed placements, traversals and allowances](PLAN.md).
The [input check](../../../physics_first/ring_gaps_inputs.py) rebuilds
all seven R421 tables, 8,458 rows and the earlier controls.

- The 146 incompatible pairs and 1,023 accurate pairs give 14,925
  same-map comparisons. Try both relative orders. Reverse the four
  signed movements and both signed changes in circulation together.
  The end becomes the start. Keep all references fixed.
- In the identified-original test drawing 0 stays first. The 100
  misses and 138 moved passes give 1,380 comparisons in one order.
- This gives 31,230 [orders](../r405/orders.csv). Keep 1,831 other
  pairs, two open readings and ten unchanged originals outside these
  groups. For the combined test keep the 377 pair and 49 original
  signed links, including the [common numerical assignments](../r397/REPLAY.md),
  [products and residuals](../r398/REPLAY.md).

## What is recorded

Work in µm, with g = 0, reuse, one stationary grid per explanation
and ties to the higher mark. Write

    0 < δ ≤ 1,    h = δ/2,    0 ≤ ρ, ν ≤ h
    m(t,p) = floor((t − p)/δ + ½)
    λ = (q − p + h) modulo δ − h.

The horizontal phase is common to both sides. When known it must
also agree across explanations. The vertical phases are p facing
and q far. Hide both the sign and magnitude of the far minus facing
difference λ in [−h,h), with |λ| ≤ ν. A half step has one representative,
−h. Place the two reference centers at −s from their local zeros,
|s| ≤ ρ. The displacements ±h are distinct. Each explanation can
have its own offsets and phases within the same bounds.

Save the four signed movements (horizontal and vertical facing,
then horizontal and vertical far) and **both** starting heights
relative to the centers. The facing height at t is m(t,p) − m(−s,p).
Use q for the far height. Also save the sign of s. A negative answer
places both centers above their zeros. A positive answer places them
below. Zero is a separate answer. Require agreement on the reported
sign. In the tables `reported` takes the union over the three
possible common answers, counting a comparison just once. A named
sign requires that particular answer in both explanations.

On each side take successive differences of the mark indices at
−1−s, −s and 1−s to obtain the lower and upper counts. Before
observing anything, choose one of five records on each side.

| Choice | What the warning sees | Answers saved |
|---|---|---:|
| `none` | Nothing about the gaps | 0 |
| `lower` | Lower count | 1 |
| `upper` | Upper count | 1 |
| `equal` | Whether the two counts agree | 1 |
| `both` | Lower and upper counts in order | 2 |

Obtaining the equality answer still uses both intervals. Hidden
marks, phases and offsets in a construction are for verification.
The [record comparison](../../../physics_first/ring_gaps.py)
uses only the selected answers, starts, movements and sign, with
the separate horizontal and circulation requirements when applicable.

## Exact conditions

The [movement test](../r419/REPLAY.md#which-orders-can-match) leaves
[seven geometries](geometry.csv), 66 pair orders and no identified
originals. Each needs a 1 µm movement to have the same step count
as a 2 µm movement on at least one side. For δ ≤ ⅔ the former gives
at most ceil(1/δ) steps and the latter at least floor(2/δ), which
is strictly larger. At δ = 1 the counts are exactly 1 and 2.

Require **⅔ < δ < 1**, **ρ > 0** and **ν > 0**. With s = 0, both
starts use the exact references and [R419](../RING_LAG.md) excludes
every match. With λ = 0 a common shift changes both starts equally
in each explanation and [R416](../RING_BASELINE.md) excludes every
match. Thus a zero allowance or a reported zero gives no conflict.

Now put **w = 1 − δ**. The [700 rules](rules.csv) cover every
geometry, pair of gap choices and sign selection. Read adjacent
letters as “and” and a vertical bar as “or”. `always` requires
only the preceding conditions. `never` rules out a match. Every
test below is strict, including at the allowed half steps.

| Letter | Test | Letter | Test |
|---|---|---|---|
| R | ρ > w | L | ν > w |
| U | ρ > 2w | V | ν > 2w |
| P | ρ > δ − 2w | Q | δ > 3w, or equivalently δ > ¾ |
| T | ρ + ν > δ − w | | |

Here is the full table for **any common reported direction**.
For each true column add its number of comparisons. When horizontal
alignment is known, remove 481 and 1577. That reduces the middle
two columns from 16 and 20 to 6 and 10. When both signed changes
in circulation must agree, keep only **three** comparisons from
1425, for either horizontal case.

| Facing | Far | 22 (10) | 177, 481 (16) | 1425, 1577 (20) | 1893 (10) | 2205 (10) |
|---|---|---|---|---|---|---|
| none | none | R | always | always | R | R |
| none | lower | RLQ | always | always | RLQ | R |
| none | upper | RL | R | always | RL | R |
| none | equal | R | always | always | R | R |
| none | both | RLQ | R | always | LU | R |
| lower | none | RL | always | R | RL | R |
| lower | lower | RLQ | always | R | RLQ | RLQ |
| lower | upper | RLQ | R | R | RLQ | R |
| lower | equal | RL | always | R | RL | R |
| lower | both | RLQ | R | R | LU | RLQ |
| upper | none | RLQ | always | always | RLQ | R |
| upper | lower | UV | always | always | UV | RLQ |
| upper | upper | RLQ | R | always | RLQ | RLQ |
| upper | equal | LU or LPQ | always | always | RLQ | R |
| upper | both | UV | R | always | UV | RLQ |
| equal | none | R | always | always | R | R |
| equal | lower | RLQ | always | always | LU or LPQ | R |
| equal | upper | RL | R | always | RL | R |
| equal | equal | R | always | always | R | R |
| equal | both | RLQ | R | always | LU | R |
| both | none | LU | always | R | RLQ | R |
| both | lower | UV | always | R | UV | RLQ |
| both | upper | LU | R | R | RLQ | RLQ |
| both | equal | LU | always | R | RLQ | R |
| both | both | UV | R | R | UV | UV |

For example, with hidden horizontal phase and positive allowances,
saving no gaps gives 36 comparisons plus 30 if R holds. Saving all
four gives 36 if R holds plus 30 if UV holds. These recover the
[R421 controls](../r421/REPLAY.md#exact-conditions) with only the
center direction reported. Saving **lower facing and upper far**
gives 46 if R holds plus 20 if RLQ holds. At δ = 0.8, ρ = 0.201
and ν = 0.200 the last 20 are absent. They enter at ν = 0.201.

A specific sign can change a rule. For order 22 with s negative,
upper facing and equality far give `UV|LPQ`. At δ = 31/40 and
ν = 1/4 the match requires ρ > 13/40. With nothing facing and
equality far the rule is `LU|RTP`. At δ = 7/10 and ρ = 1/3
the match requires ν > 1/15. The [examples](examples.csv)
include the contacts and values 0.001 on either side.

## Why the minimum is two counts

For **0 < ρ ≤ w**, **0 < ν ≤ h** and the spacing range above,
write c = h − w. Represent each unshifted phase in (−h,h].
The tie convention fixes which cell includes each endpoint.

| Cell | Phase | Lower, upper counts |
|---|---|---|
| B | (−h,−c] | 1, 2 |
| A | (−c,c] | 1, 1 |
| C | (c,h] | 2, 1 |

A lower count distinguishes C, an upper count distinguishes B,
and equality distinguishes A. The new reference cell contains
p + s − nδ, where n = m(0,p) − m(−s,p) is the jump to add to
the starting and ending heights. Use q on the far side. For
positive s the jumps belong to {0,1}, for negative s to {−1,0}.
At |s| ≤ w, A cannot jump. A positive jump sends C to B
and a negative jump sends B to C.

The [39 movement matches](../r419/patterns.csv) specify the
unshifted starts. The difference a minus b in each start must
equal the jump of b minus the jump of a. A two-step difference
is impossible for a common sign. The remaining cases are short.

1. In 177 and 481 the far difference is +1, with sources A
   and C respectively. Only positive s works. In b the far
   reference jumps to B while in a it stays in A or moves
   to C. **Upper far** distinguishes B.
2. In 1425 and 1577 the facing difference is −1, with sources
   A and B. Only negative s works. In b the facing reference
   jumps to C while in a it stays in A or moves to B.
   **Lower facing** distinguishes C.
3. In 22, 1893 and 2205 the differences must be (−1,+1).
   Positive s would need a facing jump in a from A or B.
   Negative s would need a far jump in a from A or C.
   Both are impossible.

To see necessity even at arbitrarily small positive bounds, take
8ε ≤ min(w,c,ρ,ν), ε > 0. Use horizontal phase zero. For 1425
use the following triples (p,q,s).

    a = (−c + tε, −c + ε, −2ε)
    b = (−h + ε, −h + 3ε, −2ε)

Both far cells end in B. On the facing side t = 3 gives A
against C, so the upper counts agree. Taking t = 3/2 gives
B against C, so the equality answers agree. Even keeping both
far counts cannot repair either loss. For 177 reflect and
exchange the two sides, replacing each triple by (−q,−p,−s).
This defeats either a lower count or equality on the far side
with both facing counts kept. These constructions work with
known horizontal phase. The first also works for the three
signed orders.

Thus **four** fixed choices work for positions. Include lower
facing and upper far, optionally keeping the other count on
either side. For positions plus circulation **ten** choices
work. Include lower facing and make any choice on the far side.
The two minima are unique. These conclusions hold across all
three possible sign answers with one fixed policy. For a
specified negative answer, lower facing alone suffices. For
a specified positive answer, upper far alone suffices with
positions and no gap is needed with circulation. A specified
zero requires no gap.

### Immediately above the limit

For ρ > w and any ν > 0 take 0 < 8ε ≤ min(w,c,ρ−w,ν).
On 1425 use

    a = (c − ε, c + ε, −2ε)
    b = (−h + ε, h − ε, −w − 2ε).

In b only the facing reference jumps. All four gaps read one
step in both explanations. Even with both signed circulation
changes the center limit cannot be increased.

### Why the spacing ¾ appears

Consider geometry 22, retaining lower facing and upper far. A
two-step difference already excludes the last of its five
[patterns](../r419/patterns.csv). In a the facing source is A or
B, the far source A. In b the facing source is A or C, the far
source C. The needed differences (−1,+1) give the jumps below
for all shifts up to h.

| Sign | Jumps in a | Jumps in b |
|---|---|---|
| Positive | 1, 0 | 0, 1 |
| Negative | 0, −1 | −1, 0 |

The facing target in a cannot be C. A positive jump lands at
or below zero, and a negative shift without a jump cannot move
A or B to C. Likewise the far target in a cannot be B. Thus b
must avoid C facing and B far.

- For positive s in b, the facing phase stays in A, so s < 2c.
  The far jump must end in A. Even from h this requires s > w.
  Hence ρ > w and 2c > w, equivalent to δ > 3w.
- For negative s in b, only A can jump on the facing side. The
  target has to be A. The jump requires |s| > δ − 2c = 2w.
  Since |s| ≤ h this implies ρ > w and δ > 3w. The far phase
  started in C and has moved down by more than its width.
  Its target is A too.

In both cases b goes from A,C to A,A. Its two target phases
differ by q − p − δ and lie less than 2c apart. The sources
give q − p < h + c. Together **2w < q − p < δ − w**, so even
the shorter distance exceeds w and ν > w. Conversely if RLQ
holds, take 0 < 8ε ≤ min(w,c,2c−w,ρ−w,ν−w) and use

    a = (c − ε, c − 3ε, w + 2ε)
    b = (−c + ε, h − ε, w + 3ε).

Both recorded counts are one. This proves the strict condition
RLQ for this column. The [construction tests](../../../tests/test_ring_gaps_archive.py)
check these three families of examples against absolute mark
indices, including excesses as small as 10⁻³⁰ µm.

## Narrow example

Use [order 13285](examples.csv), δ = 0.8 and horizontal phase
zero. With ρ = ν = 0.001, save equality facing and both counts
far. All phases and offsets are in µm.

| Drawings | p | q | s | λ | Facing gaps | Far gaps |
|---|---:|---:|---:|---:|---|---|
| 15 → 23 | 4803/8000 | 4801/8000 | −1/2000 | −1/4000 | 1, 2 | 1, 2 |
| 0 → 23 | 1601/4000 | 1603/4000 | −1/2000 | 1/2000 | 2, 1 | 1, 2 |

Both starts read (−1,0), the steps are (0,2,0,−1) and the
ends (1,−1). The facing gaps are unequal in both records.
Their lower counts differ. The two explanations even have
the same s. The different signs of λ are hidden.

Now use **all four counts** with ρ = 0.201 and ν = 0.001.
Both records below give starts (−1,0), steps (0,2,0,−2) and
ends (1,−2).

| Drawings | p | q | s | λ | Facing gaps | Far gaps |
|---|---:|---:|---:|---:|---|---|
| 15 → 23 | 799/4000 | 801/4000 | −201/2000 | 1/2000 | 1, 1 | 1, 1 |
| 0 → 23 | 1601/4000 | 1599/4000 | −401/2000 | −1/2000 | 1, 1 | 1, 1 |

For both examples, [link 76, family product 1/1](circulation.csv)
gives signed changes of about −0.000636770025 and −0.000210223401
mm²/s facing and far respectively. The exact rational values and
product 1/2 are recorded for all three Narrow widths. In order
of increasing width (0, 0.1875, 0.5 mm), the order numbers are
13285, 16435 and 19375 and the links 76, 76 and 69. The archive
tests substitute each common assignment into both readings on
each side, including the shared residuals, and check the numerical
allowances.

## Derivation for all 25 choices

For each of the 39 vertical movement matches, enumerate the
target cells **independently** for the two explanations. In each
explanation apply [R421 phase elimination](../r421/REPLAY.md#eliminate-the-phases-in-one-explanation)
to its source and target intervals, sign of s, pair of jumps and
each possible wrap and direction of λ. For fixed s the phase
intervals are open on the left and closed on the right. Their
difference is open at both ends. Thus even a feasible half-step
lag can be moved inward when its sign is hidden and ν > 0.

Each feasible branch yields strict lower bounds on ρ, ν and
ρ + ν. Join branches with equal center signs and jumps satisfying
both start equations. Compare the **selected** answers in the
target cells on each side. Intersect by taking the larger bound
on each expression. Take the union over admissible branches.
For a construction choose interior values of s, q − p and p
as in R421, then check the saved marks in both directions.

The [partition](../../../physics_first/ring_gaps_regions.py)
uses 0, w, 2w, δ − 2w and h for ρ, and 0, w, 2w and h for ν,
clipped to the square. Split also at ρ + ν = δ − w. In units
of h, let (x,y,z) = (w,ρ,ν)/h. Projecting the diagonal against
the z levels gives the complete list of y levels

    0, 1, x, 2x, 1 − x, 2 − 2x, 2 − 3x.

Their in-range order can change at x = ⅓, ⅖, ½ and ⅔, giving
δ = 6/7, 5/6, 4/5 and 3/4. Include contacts and open intervals
separately. [Profiles](profiles.csv) records 96 representative
points across spacing ranges with 27 distinct combinations of
tests, including `off`. For each geometry and selection, find a
short union of joint tests reproducing the constructed answers.
This gives 11 distinct formulas. The next check proves that the
formulas are sufficient over the entire domain.

## Independent proof over all three parameters

The [independent calculation](../../../tests/ring_gaps_cycles.py)
starts from absolute coordinates and nearest marks. The 39
vertical combinations give 207 matches including horizontal
cells. Try all four jumps in {−1,0,1} and independently check
the two starts and the two ends. This leaves 208 assignments.
Try 9 target pairs in each explanation, giving 16,848 joint
assignments before testing feasibility and 50,544 with the three
common sign answers. No gap answer has been compared yet.

For each of the 504 local combinations of sources, jumps and
targets, construct a [graph of differences](../../../tests/ring_signs_cycles.py)
on 0, −s, p and q in units of h. Bound p and q by the source
cells. Bound p + s and q + s by the targets lifted by twice
the respective jumps. Constrain −s by its sign and bound,
including a separate equality for zero. For k in {−1,0,1},
require −z ≤ q − p − 2k ≤ z and q − p − 2k < 1. This includes
the half-step convention exactly.

Every directed cycle must sum to a nonnegative bound, strictly
positive if any edge is strict. These tests suffice. With finitely
many simple cycles, tighten all strict edges by a sufficiently
small common positive amount. Every cycle sum stays nonnegative.
Shortest paths from a new source then supply feasible potentials.
Subtract the potential at zero to fix the origin.

1. Enumerate all 20 simple cycles, including all choices of
   parallel edges. Removing constants and infeasible branches
   leaves 22 affine tests in x,y,z. These include all seven
   proposed comparisons and the two zero tests.
2. Project the z boundaries and box faces into (x,y) by taking
   crossings. Include all tests independent of z. Project the
   resulting y boundaries and box faces onto x in the same way.
   Between successive contacts the order of the boundaries is
   fixed. Lift back through x, y and z, keeping every contact and
   every open interval separately. This gives 2,289 points with
   176 distinct truth sets.
3. Intersect the cycle conditions per wrap, take the union over
   wraps and intersect the two explanations. Of the 50,544
   candidates, 1,124 have a nonempty feasible region. Compare
   only the selected gap answers. Take unions over assignments
   and, for `reported`, over signs. The [archive tests](../../../tests/test_ring_gaps_archive.py)
   check all 700 formulas against these sets.

This proves necessity and sufficiency including the box faces.
The separate [detailed checks](../../../tests/check_ring_gaps.py)
compare 1,602,300 calls of the constructive method to this proof,
checking 472,454 constructions in both directions. They also check
the reader across 880 group selections, 55 examples, 432 matrices,
1,000 slices and 21,516 printed conditions.

## Counts and certificates

[Results](results.csv) gives the 27 profiles for each of 25
choices and four sign selections. In each of the 2,700 rows,
read the witness numbers in the same order as the geometry
numbers. The 7,981 references use 745 [constructions](witnesses.csv)
checked independently by absolute marks, including reversal.
[Choices](choices.csv) gives all 100 minima tests across the
whole range 0 < ρ ≤ w and 0 < ν ≤ h. The nine tables have
5,289 data rows.

Use the geometry list as a key in [groups](groups.csv), including
the empty list. Its ten possible values each have 88 rows covering
the ten maps and the total, pair and original, positions and
combined, horizontal phase known and hidden. A `no link` row
has no eligible signed order, as on both Upper maps. A `separated`
row has eligible orders and no matching positions. Each matching
comparison has just one matching order. The two R421 controls
reproduce 144 results, seven geometry lists and 616 group rows
including their certificates.

Each entry below gives the comparison count followed by the
largest number with no record reused on either side. A matching
of that size and a cover of the same size prove the maximum.
The tests also enumerate subsets by map. Disjoint records need
not share any one realization of the hidden quantities.

| Saved facing, far | Position, hidden | Position, known | Combined, either |
|---|---:|---:|---:|
| None, none | 36 / 30 | 16 / 10 | 3 / 3 |
| Equality, equality | 36 / 30 | 16 / 10 | 3 / 3 |
| Lower, none | 16 / 16 | 6 / 6 | 0 / 0 |
| None, upper | 20 / 20 | 10 / 10 | 3 / 3 |
| Lower, upper | 0 / 0 | 0 / 0 | 0 / 0 |

This table uses the same positive bounds through w as the
minimum test, with any common reported sign. Counts describe
possibilities on the retained maps. They give no probabilities.

## Reader

From the repository root use exact fractions or decimals in µm.
Give neither bound for the rule at a spacing, one for intervals
of the other, or both for counts and constructions. Use `--matrix`
with both bounds to compare all choices and show every minimum
for the current selection. Use `--limit 0` to omit constructions.

    python -BS -m physics_first.ring_gaps_query --increment .8 --radius .2 --lag-bound .4 --matrix
    python -BS -m physics_first.ring_gaps_query --increment 4/5 --radius .2 --lag-bound .4 --matrix --measurement combined
    python -BS -m physics_first.ring_gaps_query --increment .8 --facing lower --far upper
    python -BS -m physics_first.ring_gaps_query --increment .8 --facing lower --far upper --lag-bound .201 --horizontal known
    python -BS -m physics_first.ring_gaps_query --increment .8 --radius .201 --facing lower --far upper
    python -BS -m physics_first.ring_gaps_query --increment .8 --radius .001 --lag-bound .001 --facing equal --far both --shift-sign negative --measurement combined --order 13285
    python -BS -m physics_first.ring_gaps_query --increment .8 --radius .201 --lag-bound .001 --facing both --far both --measurement combined --map narrow 0 --order 13285
    python -BS -m physics_first.ring_gaps_query --increment .8 --radius .201 --lag-bound .001 --measurement combined --map narrow .1875 --order 16435 --limit 0
    python -BS -m physics_first.ring_gaps_query --increment .8 --measurement combined --map upper .5
    python -BS -m physics_first.ring_gaps_query --increment .8 --problem original

## Clean replay

Use a fresh disk export. From the root, run the phases separately
in the order below. Set WATER_PYTHON, WATER_SCIPY_PATH and
WATER_PLOT_PYTHON as needed in the [shared setup](../r387/phases.sh).
The [driver](replay.sh) uses one numerical thread and 1,536 MiB
address space. Limit each command and phase to 420 s. The
[signal observer](../../workflow/REPLAY_SIGNALS.md) is optional
on daisy. Keep raw logs local.

    timeout 420 bash docs/physics-first/r422/replay.sh maps
    timeout 420 bash docs/physics-first/r422/replay.sh traces
    timeout 420 bash docs/physics-first/r422/replay.sh comparisons
    timeout 420 bash docs/physics-first/r422/replay.sh response
    timeout 420 bash docs/physics-first/r422/replay.sh rounding
    timeout 420 bash docs/physics-first/r422/replay.sh recording
    timeout 420 bash docs/physics-first/r422/replay.sh starts
    timeout 420 bash docs/physics-first/r422/replay.sh gaps

Check 29,869 prior entries, 29 R374 interruption hashes, 1,078
bound inputs and 25 result hashes before and after each phase.
Require 1,922 prerequisite and 1,964 targeted tests. Reproduce
13 R375 and R376 direct tables, the R405 optimization checks
and 405 earlier products. The last phase reconstructs R421
then adds nine R422 tables and [one figure](gaps.png), giving
415 products in all.

Run these two additional checks separately under the same
thread, address space and time limits.

    timeout 420 python -BS -m tests.check_ring_gaps points
    timeout 420 python -BS -m tests.check_ring_gaps reader

[Recorded checks](resources.txt) · [Water interpretation](../RING_GAPS.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
