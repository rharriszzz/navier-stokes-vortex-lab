# Checking the signed change in outline separation

[Report](../RING_SEPARATION.md) · [Plan](PLAN.md) · [Input hashes](inputs.sha256) · [Driver](../../../physics_first/ring_separation_check.py) · [Checks](resources.txt)

## What a tracing supplies

One tracing gives one position on each section. In the [R387
coordinates](../r387/assignments.csv), position numbers 0 through 4 mean
unchanged, left, right, down and up. Each move from 0 has length 1 µm.
A tracing with facing position f and far position b has number 5f + b.
Positive x points right and positive z points up. A record uses two
tracings on a single map, with the second minus the first throughout.
Record ids are [R395 ids](../r395/readings.csv) within each problem.

| Problem | Alert | Accurate | Outside these two groups | Allowed order |
|---|---:|---:|---:|---|
| pairs | 146 incompatible | 1,023 with two passes | 1,831 | either tracing first |
| original | 100 misses | 138 passes | 10 unchanged and 2 unresolved | original first |

Incompatible means that no common slowing can put both estimates within
1%. Accuracy uses the known modeled effect. See the [two separate
classifications](../r395/REPLAY.md#two-disjoint-groups-at-a-time).
We use these labels to **test** the measurements. A reader need not
know either estimate's true error or the location of the correct
outlines to compute how far each outline moved between the two
tracings. The flight direction and a common length scale are assumed
known. The grid placement and width identify the map. We compare
records only within it.

For facing and far movements u and v in the same laboratory frame, take

    (x, z) = u − v = (facing₂ − far₂) − (facing₁ − far₁)
    P = (x + √3 z)/2 µm.

The symbols x and z in P denote numerical values in µm. Translate
both outlines of either tracing by the same amount and P is unchanged.
Reversing the two tracings changes its sign. A common translation need
not preserve the flow across the two outlines on a fixed velocity map.

[Inputs](../../../physics_first/ring_separation_inputs.py) verify each
tracing against the paired and separate R387 positions. Check the
[R390 basis](../r390/geometry.csv) and both coefficients of its
circular prediction for the change in net outward flow on the far
section minus that on the facing section. The prediction in mm²/s
is 0.060 times the numerical value of P in µm. This is a check of
geometry and units. No accuracy decision uses that approximation.
The [3,250 records](readings.csv) retain both movements in µm and
the signed projection, including every excluded record.

## Exact order and gaps

[Arithmetic](../../../physics_first/ring_separation.py) stores P as
the two integers (x, z). Equality is exact because √3 is irrational.
For a difference, the sign is the sign of whichever contribution has
larger magnitude. Compare x² with 3z² using integers. At equality
both must vanish. Integer square root supplies the displayed decimal
only. The archive checks independently bracket √3 between consecutive
multiples of 10⁻¹⁹. They check that the resulting intervals are
disjoint and give the same rounded values at both endpoints for all
289 integer pairs from −8 to 8 on each axis. Each movement has
components of at most 2 µm in magnitude, each relative movement at
most 4 and each gap at most 8.

Keep the alert record in its saved order. The accurate record gets a
single relative sign s. For pairs use +1 or −1, for original use +1
only. For the position measurement alone minimize

    |P_alert − s P_accurate|.

For pairs this equals the distance between magnitudes. In case of an
order tie choose +1 for reporting. For the combined measurement use
only a sign that also makes the two signed circulation changes agree.
R397 gives a unique such sign on every feasible circulation link in
this archive. Its label “same” means +1 and “both” means −1, reversing
both circulation changes **and** P. A separate choice of sign for P
could create a false match.

- [Levels](levels.csv) gives the sorted position readings after
  accounting for the allowed order. Each row lists the ids on both
  sides. With a alert and b accurate records at a level, there are
  ab exact links and min(a,b) disjoint links. Different levels share
  no record.
- [Gaps](gaps.csv) counts each opposite-group comparison once in the
  position pool. The circulation pool keeps only the individually
  feasible signed circulation links and uses their sign. Each row
  gives one example. Sort by exact gap within a pool and a map.
  A missing circulation pool means there are no such links on that
  map. A zero gap is a tie and is excluded from the positive minimum.
- [Links](links.csv) keeps the [R398 local numbers](../r398/links.csv)
  for the circulation links and appends any extra position ties.
  Position fields use the nearest allowed order. The unprefixed gap
  and orientation fields require circulation agreement. Each gap
  uses the coefficients of the **nonnegative** difference, so its
  value is (dx + √3 dz)/2 µm even when a coefficient is negative.

## From individual to simultaneous matches

Retain all [R397 terms](../r397/terms.csv), with one common value
per term on each section of one map. Each value lies within four
times the recorded cost of its center. The two slopes, four position
remainders and ten signed edge residuals all remain available. The
ten maps are distinct, including the repeated point checks. Each
problem and each maximum is evaluated separately.

First reconstruct the R395 records and all five R397 and nine R398
tables. Verify the R399 thresholds, the empty signed intersection at
the centers, and the full endpoints for both objectives on every
map. The [R398 proof](../r398/REPLAY.md#why-both-counts-are-exact)
supplies the full-range assignments and strict pair and triple
exclusions. On each section every feasible equation set lies in a
verified maximal family. Pair a facing family with a far family and
substitute their values in the original readings. Each such product
realizes all its links. Every simultaneous set is contained in at
least one product.

The position constraint is fixed once the link and sign are known.
If a set A lies in a product B, then A restricted to position ties
lies in B restricted to those ties. The latter set is still realized
by the assignment for B. Restriction therefore preserves the upper
bound and its construction for both total count and disjoint count.
There is no need to solve for new numerical values or discard any
residual. Check that the union recovers the individually possible
links, including after restriction.

[Bounds](bounds.csv) gives one fixed graph for position, and for each
other measurement one individual graph and every joint product of
[R398 family ids](../r398/families.csv). The links and matching columns
use local link numbers. The cover columns use R395 record ids. Every
matching uses distinct records and the cover touches every link.
Equal sizes prove optimality since each disjoint link needs a different
cover member. On the individual graph these certificates need not come
from one set of numerical values. Joint graphs each have an assignment.

[Summary](summary.csv) separates individual link count, maximum
disjoint count among those links (separate), and maxima under joint
assignments. The last two fields for each measurement give the best
other count subject to each maximum. The all rows sum map results.
There is no optimization shared between maps or between problems.

## Checking the examples

Use [record ids and movements](readings.csv) together with [the
R398 common readings](../r398/readings.csv). The latter are in mm²/s.
Multiply by 10⁶ for µm²/s. All examples below keep the recorded order
unless indicated.

- **Two tracings, Narrow, point, link 18.** The incompatible record
  1285 compares 3 to 19. Tracing 3 puts the facing outline at 0 and
  the far outline down. Tracing 19 puts the facing outline down and
  the far outline up. The movements give (0,−3). Accurate record
  1500 compares 23 to 24 with the facing outline up throughout and
  the same far movement, giving (0,−2). Facing family 1 and far
  family 1 give both records changes of 0 and −210.223400674 µm²/s
  after rounding. The signed P values differ by −√3/2 µm.
- **Two tracings, Narrow, width 0.500 mm, link 29.** Records 1984
  and 1936 give (2,2) and (1,1) respectively. The difference between
  their projections is (1+√3)/2 µm. [R399 families 2 and 277](../r399/REPLAY.md#reading-the-examples)
  give the first contact of their signed circulation readings.
- **Known original, Narrow, point, link 2.** Record 103 compares
  0 to 2, giving (−1,0). Record 119 compares 0 to 18, giving (0,0).
  Family 1 on each section gives common changes of 0 and −240.178569997
  µm²/s after rounding. P differs by −1/2 µm.
- **Order check, Lower, point, link 4.** Records 109 and 90 have
  opposite signs of P. Position alone allows reversal, giving a gap
  √3 µm. Circulation can match only without reversal, giving a gap
  2√3 µm. In total 109 links have a strictly larger gap after order
  is fixed by circulation. Of all 377 links, 77 require reversal.

Use the two groups in [levels](levels.csv) for the figure. The same
11 accurate and four incompatible magnitudes occur on every map.
The same seven signed pass levels and six signed miss levels occur
with an original. The counts in the chart sum the record counts
across maps. In the 3,000 pair records, the 180 instances with
P = 0 split into 133 pairs with two passes, 40 with two misses and
seven involving an unresolved estimate. For tracing 4 to 23 with
width 0.500 mm on each of the four placements, P = 3√3/2 µm and the
R395 common-value test remains open. With an original, records 7
and 19 remain open on Lower point. No record moves into a test group.

## Independent checks

[Method tests](../../../tests/test_ring_separation.py) cover all
625 ordered tracing changes, both order choices throughout the
finite range, integer comparisons arbitrarily close to cancellation,
and synthetic joint products with surviving and excluded ties.

[Archive tests](../../../tests/test_ring_separation_archive.py) use
only the standard library. Starting from the R394 terms, put each
section on one integer scale and accumulate the two extreme values
of the difference of the signed readings. This checks both order
choices for all 14,925 same-map pair comparisons and the fixed order
for all 1,380 known-original comparisons. No preliminary list of
possible links is needed.

For the 37 full-range products substitute the common values into
every original reading. For arbitrary tracings group a tuple and
its negative together, using the entire tuple as a key. With the
original known use the ordered tuple. Regroup for both circulation
and the three measurements together. Check all 134 matchings and
covers against these groups or the individual bounds. Also regroup
all 824 products from R399, including assignments with nonzero edge
residuals. The inherited tests independently verify 98,594 admissible
equation subsets and all exclusions. The six CSVs contain 4,577 rows.

## Clean replay

Run the four commands separately in order from the root of a clean
export. Use disk scratch, one numerical thread, 1,536 MiB address
space and 420 seconds per command. The [driver](replay.sh) uses the
[shared definitions](../r387/phases.sh). Override interpreter and
library locations with WATER_PYTHON, WATER_PLOT_PYTHON and
WATER_SCIPY_PATH if needed. The [resource record](resources.txt)
identifies the stack used for byte comparisons.

    bash docs/physics-first/r400/replay.sh maps
    bash docs/physics-first/r400/replay.sh traces
    bash docs/physics-first/r400/replay.sh comparisons
    bash docs/physics-first/r400/replay.sh response

Require 11,079 earlier entries, 29 R374 interruption hashes, 615
inputs and 18 result hashes before and after every phase. Check
1,238 prerequisite and 1,266 targeted tests. Reproduce 13 direct
tables, 230 R379–R399 products and all six new tables and the figure
byte for byte. Preserve every [stop](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
