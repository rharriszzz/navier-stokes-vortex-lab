# First matches under nearest-mark rounding

[Report](../RING_ROUNDING.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_rounding_check.py) · [Checks](resources.txt)

## What can match

Keep the [ten maps](../r387/assignments.csv) of the same 9 mm
release, both origins, point repeats, placements, widths, 0.500 mm
pitch and correction, traversal signs, support, decisions, allowances
and residuals. A tracing t = 5f + b specifies one position on the
facing side and one on the far side. The five choices in order are
center, left, right, down and up. Along flight their displacements
from the corresponding original are, in µm,

    q = (0, −½, ½, −A, A)       A = √3/2.

The signs are determined by the original horizontal and vertical
offsets. Keep the [R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time).

| Reference | Alert | Accurate | Outside the test |
|---|---:|---:|---|
| Pairs of drawings | 146 incompatible | 1,023 with two passes | 1,831 other pairs |
| Known original | 100 misses | 138 moved passes | 10 references and 2 unresolved |

Take the difference between the second and first tracing on **each**
side. Compare one alert record i → j with one accurate record k → l
on the same map. For pairs, test both that order and l → k, negating
both movements and both circulation changes together. With the
original known i = k = 0 and only the stored direction is allowed.
The common start cancels from the comparison. The readings still
subtract the saved original. “All” takes the earliest result on any
one map. No record changes map.

The position test uses the two signed movements. The combined test
also requires equality of the two signed circulation changes. Neither
test observes the group or the actual error. [Recovery](../../../physics_first/ring_rounding_inputs.py)
rebuilds all seven R405 tables including the earlier movement, spacing
and shift bounds. A [signed link](../r397/REPLAY.md#equality-under-the-common-terms)
uses the same 16 terms on each section with four times the recorded
costs. The [R398 families](../r398/readings.csv) supply common readings,
independent of how coordinates are recorded. Keep the R399 exclusions.
Each comparison stands alone. We need one admissible choice of the
numerical terms for it. Different links can require different choices.

## Recording on one ruler

For δ > 0, 0 ≤ φ < δ, use the same rule on both sides and all tracings
on the map. Save displacement q as

    φ + m δ,       m = floor((q − φ)/δ + ½).

Round a tie to the higher mark, including at a negative displacement.
This rule acts on displacements after projection. The real outlines,
velocities, slowing and circulation stay fixed. The reference shift
g is zero. There is no probability distribution.

Write y for the saved zero and nᵢ = mᵢ − m₀ for the mark numbers
relative to it. Thus n₀ = 0. To record qᵢ at y + nᵢδ, we need

    y + (nᵢ − ½)δ ≤ qᵢ < y + (nᵢ + ½)δ.

Put rᵢ = qᵢ − nᵢδ. Every displacement rounds as intended exactly when

    L < y ≤ U,       L = max rᵢ − δ/2,       U = min rᵢ + δ/2.

The zero position ensures −δ/2 ≤ L < U ≤ δ/2 whenever feasible.
To recover φ use y for y ≥ 0 and y + δ otherwise. The possible phases
in the original convention are

| Condition | φ |
|---|---|
| L ≥ 0 | (L, U] |
| U < 0 | (δ + L, δ + U] |
| L < 0 ≤ U | [0, U] ∪ (δ + L, δ) |

When U = 0 the first piece in the last row consists of zero alone.
The endpoints also say what happens if two positions tie at once.
It would be wrong to close the lower end or to wrap δ to zero
without checking which side includes it.

## Why no positive first increment is attained

The [calculation](../../../physics_first/ring_rounding.py) eliminates
y by testing each lower bound against every upper bound. A mark
pattern is possible exactly when

    qᵢ − qⱼ < (1 + nᵢ − nⱼ) δ       for all i,j.

A positive multiplier gives a strict lower bound on δ and a negative
one gives a strict upper bound. A zero multiplier requires qᵢ < qⱼ.
Intersect with δ > 0. A surviving pattern has an **open** interval
of increments, possibly unbounded. Equality of the two movements
depends only on the integer differences n, since a common positive
δ multiplies them all. The signed circulation test is fixed as well.
Thus any feasible match at positive δ remains possible at some
slightly smaller increment with a suitable phase. This statement
allows the phase to change. An endpoint can still work for a
different pattern and an individual match can disappear.

Each rounding error is in (−δ/2, δ/2]. Therefore every match obeys
the [R405 zero-shift bound](../r405/bounds.csv) for that order with
h = δ. In particular nothing below ¼ µm can work. At δ = 2 µm and
φ = 0 the entire span √3 µm lies strictly inside a single cell.
Both movements are then zero for every drawing. This supplies an
upper bound for each eligible order. An absent signed link stays
absent at every increment, however large.

For δ ≥ ¼ µm, |nᵢ − qᵢ/δ| < 1 by subtracting two errors. Rounding is
nondecreasing. The left and right differences therefore have known
signs and magnitude at most 2, down and up at most 4. Try all
3 × 3 × 5 × 5 = 225 choices including zero. Keep every pattern whose
open interval meets [¼, 2], preserving its actual endpoints. Matching
a geometry amounts to subtracting the marks on the two sides in the
required order. Use the smallest lower endpoint of its matching
patterns. Check that endpoint against the order's R405 bound. Then
filter by signed links as required and minimize over the permitted
orders. Retain every pattern contributing to the same infimum.

All decisions use reduced triples (x,z,d) for (x + z√3)/d µm. For
opposite signs compare x² with 3z². To evaluate the floor, rationalize
the denominator and use integer square root. A negative nonzero
irrational contribution has floor one less than the negative of the
positive floor. Round only for display.

## Why the Wide comparison fails at half a micrometre

Consider 13 → 17 against 23 → 12. The second record reverses 12 → 23,
including its circulation signs. Both far sides go from down to right.
On the facing side the first goes from right to down and the second
from up to right. In steps, equality requires

    n₃ − n₂ = n₂ − n₄,       or       n₃ + n₄ = 2n₂.

The displacements down and up sum to zero. A floor and its opposite
about the common origin give −1 ≤ n₃ + n₄ ≤ 1. To see this, write
t = ½ − y/δ in [0,1). Add floor(t − A/δ) and floor(t + A/δ).
Their sum is an integer strictly greater than 2t − 2 and at most 2t.
Hence we need n₂ = 0 and n₃ = −n₄. At δ = ½ the right position is
**exactly one step above the original** for every phase. Even the
most favorable case leaves a full step of disagreement.

Let a = A − ¾ ≈ 0.116025404 µm. At δ = ½ we have n₁ = −1 and n₂ = 1.
[All three widths](wide.csv) give the same results below, in steps.

| Saved zero y in µm | n₃, n₄ | Facing 13 → 17 | Facing 23 → 12 | Far, both |
|---|---|---:|---:|---:|
| (−¼, −a] | −1, 2 | −2 | −1 | 2 |
| (−a, a] | −2, 2 | −3 | −1 | 3 |
| (a, ¼] | −2, 1 | −3 | 0 | 3 |

## The first phase interval on Wide

For ½ ≤ δ ≤ 1, saving right at the same mark as the original
requires y > ½ − δ/2 ≥ 0. Saving down and up at −k and k steps
relative to that mark requires y ≤ δ/2 − |A − kδ|. Hence

    δ > ½ + |A − kδ|.

For k = 0 this would require δ > ½ + A. For k ≥ 2 we would need
(k − 1)δ < A − ½ < ½. Only k = 1 can work. In that case the lower
limit on y from right dominates the lower limits from down and up.
The remaining position, left, rounds to the mark one step below
the saved original. We obtain exactly

    (1 + √3)/4 < δ ≤ 1
    ½ − δ/2 < φ ≤ δ/2 − |A − δ|.

Here y = φ. At the lower limit the endpoints coincide at
(3 − √3)/8 ≈ 0.158493649 µm. Right is exactly midway and rounds
up one step. The down coordinate also ties and uses the higher
mark as required. The two desired movements cannot agree there.

For example take δ = ¾ and φ = ⅕ µm. The full interval is
(⅛, 9/8 − A] ≈ (0.125000000, 0.258974596] µm. The five saved
values are (0.20, −0.55, 0.20, −0.55, 0.95) µm. Subtracting gives
(−0.75, +0.75) µm for both records. The same numerical assignments
as in [R405](../r405/REPLAY.md#the-half-shift-example) give compatible
signed changes in circulation on Wide, with point readings near
−308.868 and −704.674 µm²/s. No sampled velocity has changed.

## All first orders and phase intervals

Write B = A − ½, C = (A + ½)/2 and D₀ = A + ½. These are exact
lengths in µm. Of 225 candidate mark patterns, [30 occur](bands.csv)
in the search range. The first 22 cannot match **any** of the
29,850 pair orders. The first 13 cannot match any of the 1,380
original orders. These numbering statements refer to the archive,
sorted by lower endpoint and then by the five marks. The check
uses every pattern, including those with overlapping intervals.

The table gives each pattern that contributes a first order on
some map. For each, the increment range shown is the **first**
part of its open band, sufficient to approach the limit. Further
pieces and the values at internal transitions are in [phases](phases.csv).
Read each phase interval modulo δ, open on the left and closed on
the right. The point approached as the interval closes gives no
match of that pattern.

| Band | Relative marks in center, left, right, down, up order | Increment range in µm | Phase interval in µm | Example (δ, φ) in µm |
|---|---|---|---|---|
| 14 | 0 −2 1 −2 2 | B < δ ≤ A/2 | (3δ/2 − ½, 5δ/2 − A] | (0.4, 0.12) |
| 15 | 0 −1 2 −2 2 | B < δ ≤ A/2 | (A − 3δ/2, ½ − δ/2] | (0.4, 0.28) |
| 23 | 0 −1 0 −1 1 | C < δ ≤ A | (½ − δ/2, 3δ/2 − A] | (0.75, 0.20) |
| 24 | 0 0 1 −1 1 | C < δ ≤ A | (A − δ/2, 3δ/2 − ½] | (0.75, 0.55) |
| 25 | 0 −1 0 −1 0 | A < δ ≤ D₀ | (A − δ/2, δ/2] | (0.9, 0.43) |
| 26 | 0 0 1 0 1 | A < δ ≤ D₀ | (δ/2, 3δ/2 − A] | (0.9, 0.47) |
| 29 | 0 0 0 0 1 | D₀ < δ ≤ 2A | (½ + δ/2, 3δ/2 − A] | (1.5, 1.30) |
| 30 | 0 0 0 0 0 | 2A < δ ≤ 2 | [0, δ/2 − A] ∪ (δ/2 + A, δ) | (2, 0) |

Band 30 wraps through zero. Its one open left boundary and one
included right boundary are easiest to read as (A − δ/2, δ/2 − A]
modulo δ. Bands 25 and 26 approach the same phase A/2 from
different sides. Exactly at δ = A, zero and either vertical move
always differ by a whole mark.

### Pairs

**Movements alone.** All ten maps have the same first limit C.
Band 23 gives 60 comparisons with steps (−1, 1). Compare 13 → 17
with any of 21 or 23 going to 0, 10 or 12. Band 24 gives another
58 comparisons with steps (1, −1). Compare 9 → 21 with any of 0,
1 or 6 going to 13 or 23, omitting both starts at 6 on Lower point.
Every second pair is written in the direction compared.

Why does the [earlier movement-only winner](../r405/REPLAY.md#movements-alone)
at h = ¼ µm disappear? For 11 → 19 against 23 → 0 we need
n₃ + n₄ = n₂ on the facing side and n₃ + n₄ = n₁ on the far
side. Thus left and right must round to one mark despite a full
micrometre between them. This needs δ > 1 µm. A zero offset just
above 1 µm works. See [geometry 958](geometry.csv).

**Also require circulation.** Neither Upper map has a link.
Here are all first orders on the other eight maps. Each row applies
to all widths on that placement except where marked. The sign
choice is already applied to the second pair.

| Placement | Limit | Band | Alert | Accurate | Common steps |
|---|---:|---:|---|---|---|
| Wide | C | 23 | 13 → 17 | 23 → 12 | −1, 1 |
| Narrow | A | 26 | 3 → 19 | 10 → 12, 20 → 22, 23 → 24 | 0, 1 |
| Narrow | A | 26 | 15 → 23 | 0 → 23, 3 → 21, 18 → 21 | 1, 0 |
| Lower | D₀ | 29 | 7 → 23 | 8 → 21 | 1, 0 |
| Lower, 0.500 mm only | D₀ | 29 | 13 → 17 | 11 → 18 | 0, 0 |
| Lower, 0.500 mm only | D₀ | 29 | 17 → 23 | 18 → 21 | 1, 0 |

The three Wide orders are 22246, 25396 and 28336, using the same
geometry 1216 and [circulation links](../r398/links.csv) 8, 8
and 6 as in R405. Their eligible bands are 23, 27 and 30. They
cover (C, D₀), (1, 2A) and (2A, ∞) respectively. The first two
overlap. At δ = 2A the two vertical positions are one step apart.
The sum of their relative marks is odd and cannot be twice the
right mark. This is an explicit failure of monotonicity **for this
order**, even though other orders work at that increment.

### Known original

**Movements alone.** The infimum is B on every map. With band 14
compare end 16 against 8, 6 or 18, omitting 6 and 18 on Lower
point. All 28 give steps (−2, −2). With band 15 compare end
14 against 12, 22 or 24. All 30 give (2, 2). At δ = ½ the same
28 comparisons work in band 19 with steps (−1, −1) and the same
30 in band 18 with (1, 1). Band 13 gives none. No match at
δ = ½ on any map also satisfies the circulation test.

**Also require circulation.** There are no signed links on Upper.
Here all first orders have (0, 0) steps. Band 25 gives the two
Wide comparisons and band 26 gives one on Narrow at every width.
The phase intervals are disjoint even though the limits coincide.
On Lower, down and up have to share a mark, requiring an increment
strictly larger than the full span.

| Placement | Limit | Band | Ends of the two drawings from 0 |
|---|---:|---:|---|
| Wide | A | 25 | 2 against 22, 4 against 24 |
| Narrow | A | 26 | 16 against 1 |
| Lower | 2A | 30 | 4 against 3, 9 against 8, 14 against 13 |
| Lower, 0.500 mm only | 2A | 30 | 19 against 18 |

## Reading the archive

- [Bands](bands.csv) lists the five relative mark numbers in center,
  left, right, down, up order. Lo and hi are **excluded** increments.
  A blank hi means no upper bound. The listed limit phase is the point
  approached modulo δ as the increment decreases to lo. It fails for
  that pattern at lo itself. The example uses a strictly interior δ.
  The last four columns count orders compatible with this pattern,
  separately for each reference and test across all ten maps.
  A zero excludes that pattern for that reference and test. Counts
  sum individual matches without imposing a common assignment.
- [Phases](phases.csv) gives the entire phase interval for each band
  over the search range. Use a point row at equality and an open row
  strictly between lo and hi. The indices in lower_by and upper_by
  give all the extremizers in the formulas for L and U. For example,
  if the lower index is i, then L = qᵢ − (nᵢ + ½)δ throughout that
  row. For upper index j, U = qⱼ − (nⱼ − ½)δ. The wrap values
  direct, add and split correspond to the three cases in the phase
  table above. Split at every crossing of two lines in either
  family and at every crossing with zero. Within a piece, the
  ordering of the lines and the rule for wrapping stay fixed.
  Delta, lower, upper, phase and raw show a concrete example on the
  row, using the midpoint for an open interval. Raw gives the five
  mark numbers before subtracting m₀.
- [Geometry](geometry.csv) names every ordered geometry in [R405](../r405/bounds.csv).
  The four endpoints remain in stored order. For order `both`,
  swap first_b and second_b when reading the movements. Zero_h
  is the earlier lower bound at g = 0. Inf is the new lower limit
  for that geometry. Bands names **all** matching patterns, including
  any later ones. First_bands gives those whose lower endpoint is
  the infimum. Half_bands gives those working at δ = ½. Join on
  geometry in [the 31,230 orders](../r405/orders.csv) for map,
  problem, alert and accurate record IDs and eligibility. Blank
  circulation_link excludes that order from the combined test.
- [Summary](summary.csv) gives ten maps plus all for each reference
  and test. Counts of orders include both directions when both match.
  A comparison counts the two directions once. A blank inf with
  no link means no possible match at any increment.
- [Ties](ties.csv) lists each first order and band in the map and
  all scopes. The two steps columns are the common signed changes
  in units of δ. A product f/b points to one facing and one far
  [family](../r398/readings.csv) on that map for that problem.
  Use the problem with the record numbers, which start again with
  the known original.
- [Half](half.csv) gives every order and pattern for which the
  two movements agree at ½ µm. [Wide](wide.csv) gives every phase
  case at the same increment for the specific R405 example, including
  its failures. Both tables report movements in steps.

## Look up a phase

Run from the repository root with Python 3.12. The [reader](../../../physics_first/ring_rounding_query.py)
uses only the standard library and the R405 records. Give lengths
in µm as a decimal, a fraction or the integers x z d for (x + z√3)/d.
Omit the phase to see every possibility, or give one value in [0,δ).
The second record prints in the order compared. The default shows
up to six examples per interval. Use `--limit 0` for counts only.

    python -BS -m physics_first.ring_rounding_query --increment 1/2 --map wide 0
    python -BS -m physics_first.ring_rounding_query --increment 1 1 4
    python -BS -m physics_first.ring_rounding_query --increment .75 --phase .20 --map wide 0
    python -BS -m physics_first.ring_rounding_query --increment 1/2 --problem original --measurement position --limit 0

The second command uses the exact Wide limit. The decimal 0.683013
lies just above it and changes the answer. The reader checks
0 < δ ≤ 2 µm, the range needed for the first-match question.

## Independent checks

[Method tests](../../../tests/test_ring_rounding.py) exercise floors of
both signs, integer and irrational increments, coincident ties, a
phase cut through zero, reversed pairs, the shared original, invalid
inputs, the Wide limit, the unbounded band with every mark equal
and the reader. For each increment tested, sorted intervals for the
saved zero must join exactly from −δ/2 to δ/2, open at the bottom
and closed at the top.

[Archive tests](../../../tests/test_ring_rounding_archive.py) use only
the standard library and earlier independent readers. Derive the
five positions from the horizontal and vertical shifts of the
actual tracings in R387. Independently sweep the **raw** mark
boundaries

    φ = qᵢ + (½ − m)δ

in the strip ¼ ≤ δ ≤ 2, 0 ≤ φ ≤ δ. Use m from −4 through 4, since
the floor argument lies strictly between −4 and 4. Include φ = 0
and φ = δ as boundary lines. Intersect every nonparallel pair, keep
all crossings in the strip, add both ends and ½, then check each
event and each intervening open interval. On each such vertical
slice test every phase boundary except the excluded φ = δ and
every open gap between them. Evaluate the actual floor and check
that the chosen mark is closer than its higher neighbor and at
least as close as its lower neighbor.

An open gap has a constant tuple of marks. These gaps can change
order or disappear only at crossings. The direct sweep must find
exactly one archived pattern at every tested phase. Check that
the whole set of phases has length δ. Separately check every stated
affine lower and upper line against all five positions at both
ends of its interval and in the interior. The differences are
affine, so these checks also exclude a missed switch between
samples. Check the phase cut, upper inclusion and lower exclusion,
collapsed endpoints, witnesses and all marks on the two sides of
each boundary.

Repeat with √3 replaced by R/D and (R+1)/D, for D = 10¹⁹ and
R = 17320508075688772935. Check R² < 3D² < (R+1)². All line slopes
are fixed rationals. Their intersections, positions relative to
the four edges, and differences of ordered events are affine in
the root. Verify the same signs even for rejected intersections,
the same crossing groups in order, the same ordering of phase
boundaries and the same mark choices at both rational bounds.
This covers the exact root. Check every displayed decimal against
both bounds.

Reconstruct the signed circulation ranges from the R394 terms and
the original directions in R395. Evaluate both changes at every
admitted family pair. Independently group the accurate readings by
their two signed integer movements, also using their negatives in
the pairs problem. Look up each alert reading and compare **all**
matching patterns with the geometry table. Rebuild the minima, ties
and half-step matches on each map and across maps, applying the
circulation sign to both movements together. Check that every
positive limit fails at equality and every eligible order has a
witness at δ = 2.

The independent sweep has 991 pairs of nonparallel lines and 57
pairwise intersections in the closed strip. Coincident events
count only once when splitting the increment axis. The 17 increment
values and 16 open gaps give 33 slices. At each bound on √3 the
sweep checks 332 phase samples, including 22 with coincident
rounding boundaries. There are 80 open rows and 58 point rows in
the phase table because each row follows one pattern separately.

## Clean replay

Run the five commands separately in order from a clean export of
the repository root. Use disk scratch, one numerical thread,
1,536 MiB of address space and 420 s per command, including the
outer limit on each phase. The [driver](replay.sh) sources [the
shared setup](../r387/phases.sh). Use WATER_PYTHON, WATER_SCIPY_PATH
and WATER_PLOT_PYTHON to override the local paths if needed.
On daisy the [optional signal observer](../../workflow/REPLAY_SIGNALS.md)
can surround each ordinary command. Keep raw diagnostics local.

    timeout 420 bash docs/physics-first/r406/replay.sh maps
    timeout 420 bash docs/physics-first/r406/replay.sh traces
    timeout 420 bash docs/physics-first/r406/replay.sh comparisons
    timeout 420 bash docs/physics-first/r406/replay.sh response
    timeout 420 bash docs/physics-first/r406/replay.sh rounding

Check 15,189 earlier entries, 29 interruption hashes, 742 inputs
and 20 result hashes before and after every phase. Require 1,420
prerequisite and 1,458 targeted tests. Recover the seven R375 and
six R376 direct tables. Compare 288 generated R379–R406 files byte
for byte. The last eight are seven tables with 3,974 data rows
and the [figure](rounding.png). Response includes the R405 exact
optimization check. Rounding has its own time and output directory.
Preserve the [stops](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
