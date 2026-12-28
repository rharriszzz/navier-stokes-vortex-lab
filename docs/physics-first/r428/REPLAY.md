# Checking the direction and reading on the same pair of offsets

[Report](../RING_LAG_JOINT.md) · [Figure](lag_joint.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Checks](resources.txt)

## Fixed comparison

Scientific R428 asks which record to choose **before** observing
the offset. A guarantee must work for every report. To defeat a
choice, one comparison needs just one common sign and one common
reading. Both must work on the same pair of true offsets and the
same saved marks. Another comparison can use a different report.

The [input check](../../../physics_first/ring_lag_joint_inputs.py)
verifies 1,254 entries and reconstructs [R427](../r427/REPLAY.md),
checking every field of 13 tables with 25,039 rows. Keep all ten
modeled 9 mm maps, placements, averaging widths, point repeats,
five positions per outline, both origins, 0.500 mm pitch and
correction, traversals, support, decisions and numerical allowances.

Keep the [two same-map problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate.

- **Pairs** compare 146 incompatible pairs of drawings with
  1,023 accurate pairs. Another 1,831 are outside both groups.
  Both estimates of initial slowing of spreading in an accurate
  pair lie within 1% of the modeled value. No one slowing can
  put both estimates of an incompatible pair within 1%, even
  with the retained numerical allowances. Compare two relative
  orders for each of 14,925 comparisons. Reverse a drawing pair
  on both sides together. Exchange starts and ends and negate
  all four movements and both signed circulation changes. Keep
  the reference counts in their original order.
- **Identified originals** compare 100 misses with 138 moved
  passes, yielding 1,380 comparisons. Keep drawing 0 first.
  Exclude two open readings and ten unchanged originals.

Positions alone give 31,230 [order identities](../r405/orders.csv).
For the combined measurement require the same two signed changes
in circulation with [one numerical assignment per section](../r397/REPLAY.md).
Keep the [joint products and residuals](../r398/REPLAY.md).
There are 377 signed links for pairs and 49 for originals. A
selection without a signed link has a distinct result even if
the movements would otherwise separate it.

## What the record contains

Lengths are in µm. The [R427 recording convention](../r427/REPLAY.md#what-the-record-contains)
keeps g = 0 and one stationary grid per explanation. Reuse marks.
Round ties toward the higher grid index. Write u and v for the
facing and far vertical phases. Define

    δ = 0.8,      h = δ/2 = 0.4,      w = 1−δ = 0.2
    m(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u),       d(x,y) = |wrap(x−y)|
    −h ≤ a ≤ s ≤ b ≤ h,      0 ≤ ν, η ≤ h,      −h ≤ ℓ < h.

Both reference centers are at −s relative to their respective
zeros. Each explanation chooses its own s in the same closed
interval [a,b]. A fixed shift is allowed. The two shifts ±h are
distinct. Both raw offsets ±h give λ = −h.
Each explanation has one horizontal phase for both sides. Known
alignment requires that phase to be shared between explanations.

Always save the two starting heights, m(y,u)−m(−s,u) on the
facing side and its counterpart with v on the far side. Save
the signed horizontal and vertical movements in that order,
facing then far. On each side count steps between the three
references at −1−s, −s and 1−s.

| Choice | Cost | Additional fields |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower then upper facing, lower then upper far |

In every mode require **|λ₁|, |λ₂| ≤ ν**. The sets below contain
matching orders for one count choice. Each comparison is counted
once even if several phases, shifts or readings work.

| Set | Mode | Additional observation |
|---|---|---|
| E | `value` | One exact offset, λ₁ = λ₂ |
| R | `reading` | One ℓ with d(λ₁,ℓ) and d(λ₂,ℓ) both at most η |
| S | `sign` | Same true sign, with zero a third sign |
| J | `joint` | Same true sign **and** one ℓ on that pair of offsets |
| H | `hidden` | No further observation |

The reader also displays R ∩ S. The intersection checks membership
of the same **order** in two lists. Different pairs of offsets may
supply the two memberships. In J a reading can have a different
sign from the two true offsets or lie outside [−ν,ν]. The bound
applies only to the true offsets.

## Reader

Run the [reader](../../../physics_first/ring_lag_joint_query.py)
at the repository root with Python 3.12 or later and the standard
library. Give exact decimals or fractions, using `=` for negative
fractions. Use µm for all lengths except map widths in mm.
`--exact` fixes s. Otherwise supply both closed endpoints
`--a` and `--b`. The bound ν and error radius η use `--bound`
and `--radius`. The defaults are pairs, positions, hidden
horizontal alignment, two counts, both observations and one
example.

`--compare` gives matching comparisons / maximum disjoint for
each choice, and the least number of counts. A `fail` means a
match remains with all four. Try the limit, just beyond it, the
crossing, and the two horizontal cases.

    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --radius .025 --measurement combined --compare
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --radius .0255 --measurement combined --compare
    python -BS -m physics_first.ring_lag_joint_query --a=-.001 --b .001 --bound .2 --radius .4 --measurement combined --compare
    python -BS -m physics_first.ring_lag_joint_query --a=-.001 --b .001 --bound .2 --radius .001 --horizontal known --compare
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --radius .025 --compare
    python -BS -m physics_first.ring_lag_joint_query --a .25 --b .35 --bound .25 --radius .025 --compare

`--onsets` shows when each geometry and the selection first admit
a joint match. `≥0` includes an exact reading, `>0` excludes it,
`>0.025` requires strict excess over 0.025, and `never` excludes
all radii. Vary η with `--radii` or ν with `--bounds`, omitting
the quantity varied. Each positive piece includes its right end.
Merge adjacent pieces only when the selected geometry lists agree
in every column. Preserve zero separately.

    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --measurement combined --onsets
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --measurement combined --radii
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --radius .025 --measurement combined --bounds
    python -BS -m physics_first.ring_lag_joint_query --exact=-3/10 --bound .3 --order 13285 --radii
    python -BS -m physics_first.ring_lag_joint_query --exact=-.3 --bound .301 --order 13285 --onsets
    python -BS -m physics_first.ring_lag_joint_query --exact .35 --bound .2 --order 22 --radii

Inspect constructions and individual maps. Supply η for `joint`
and `reading`. Omit it for `sign`, `value` and `hidden`. Signed
changes are rounded on screen. The [table](circulation.csv) gives
the underlying fractions. The last two examples distinguish no
link and a comparison already excluded by movements.

    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --radius .0255 --counts all --measurement combined --limit 3
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --radius .001 --counts all --measurement combined --mode reading
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --counts all --measurement combined --mode sign
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --counts two --measurement combined --mode value
    python -BS -m physics_first.ring_lag_joint_query --a=-.001 --b .001 --bound .2 --radius 0 --counts lower --measurement combined --map narrow 3/16
    python -BS -m physics_first.ring_lag_joint_query --a=-.001 --b .001 --bound .2 --counts all --mode hidden --limit 0
    python -BS -m physics_first.ring_lag_joint_query --a=-.35 --b=-.25 --bound .25 --radius .025 --counts all --measurement combined --order 19375
    python -BS -m physics_first.ring_lag_joint_query --exact 0 --bound .4 --radius .4 --measurement combined --map upper .5 --compare
    python -BS -m physics_first.ring_lag_joint_query --a=-.4 --b .4 --bound .4 --radius .4 --problem original --measurement combined --compare

## Exact conditions

After matching movements there are 66 pair orders with seven
[geometries](geometry.csv) and no original orders. The entries
below are multiplicities before testing the starting heights,
counts and offsets. A geometry ID stands for four drawing IDs.
The three signed orders use geometry 1425.

| Selection | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, hidden horizontal | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, known horizontal | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either case | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

### A test from the actual marks

The [direct calculation](../../../physics_first/ring_lag_joint.py)
uses the [open offset intervals](../r427/REPLAY.md#from-grid-marks-to-two-intervals)
for each assignment of cells and jumps. In (−h,h] the source
cells (−w,w], (−h,−w], (w,h] give lower and upper counts (1,1),
(1,2), (2,1). Shift a phase by s to determine its reference
cell, retaining the jump to the correct translated copy. Add
the jump m(0,u)−m(−s,u) to the start measured from zero and
likewise for v.

For source intervals (i,j], (k,l] and translated reference
intervals (f,g], (m,n], fix z = v−u. Then u must lie in
(i,j] ∩ (k−z,l−z], and u+s in (f,g] ∩ (m−z,n−z]. Both
intersections must have positive length. Their difference
(second minus first) must meet [a,b]. Its endpoints are open
because each requires one excluded left end. These strict
linear tests give an open interval of z even for a fixed
shift. Translate by whole grid steps for λ. Join on **both
starts, all four movements and the chosen counts** before
dropping the assignment. Each surviving join gives a rectangle
of true offsets. A pair drawn from unrelated marginal unions
might have incompatible marks.

For every such rectangle, intersect each axis with [−ν,ν]
and [−h,h). Try each of the three sign pieces separately on
**both** axes.

    [−h,0)             {0}             (0,h)

A new bound end belongs to the result only when strictly
inside the old interval and allowed by the sign piece.
Discard a pair if either clip is empty. A common zero would
give an exact match. Here none of the joined rectangles
contains (0,0). Every nonempty nonzero clip has positive length.

Two same-sign offsets x,y are less than h apart. The shorter
circular distance equals |x−y|. A common reading exists iff

    |x−y| ≤ 2η.

Necessity follows from the circular triangle inequality, even
for a reading across the wrap. Sufficiency follows by choosing
ℓ = (x+y)/2. One such choice suffices although other readings
may also work.

Order the two clipped intervals by lower end. Let e be the upper
end of the first and f the lower end of the second. Then

    first radius r = max(0,f−e)/2
    equality works iff f < e or both e and f are included.

An overlap supplies a common interior offset. A permitted
contact supplies the two endpoints. With positive slack at a
gap, move each endpoint inward by at most half its interval
length and at most (2η−(f−e))/4. Restore the original order
and [reconstruct](../../../physics_first/ring_lag_arc.py)
the phases and shifts. This yields a full witness for every
admitted radius. Minimize first over signs and assignments,
then over selected orders. Prefer an attained tie. No surviving
pair means no radius works.

### Limits and individual tests

Always E ⊆ J ⊆ R ∩ S ⊆ H. At η = 0, J = R = E.
At η ≥ ν/2, J = S because two offsets of one sign within the
bound differ by at most ν. In particular, a full-circle reading
leaves exactly the sign test. Dropping the sign, η ≥ min(ν,h/2)
already gives R = H. A full bound ν = h permits every true
wrapped offset. At ν = 0 all five sets are empty.

Use the following [R427 tests](../r427/REPLAY.md#a-short-test-for-every-geometry)
for ν > 0. A star means evaluate the entire expression on
[−b,−a]. First find the hidden matches H.

    L = a < −w                 P = b > w
    O = L or P                 Z = a < 0 < b
    V = ν > w                  M = L or b > 0
    Q = P and a < h            F = Q or Z or (L and b > −w)
    G = (O and V) or (P and a < w+ν) or (L and ν > 3w+a)

| Geometry | None | Lower facing | Two | All |
|---|---|---|---|---|
| 177, 481 | M | M | O or Z | F |
| 1425, 1577 | M* | O or Z | O or Z | F* |
| 22 | G | Q and V | Q and V | Never |
| 1893 | G* | O and V | Q* and V | Never |
| 2205 | O | O | O | Never |

**At 0 < ν ≤ w**, E = S = J. Start with H and omit exactly
the following matches. R also omits them until the indicated
strict inequality holds. In all other cases R agrees with H.

| Geometry | Choice | Omit when | R restores when |
|---|---|---|---|
| 22 | None | Always | η > max(0,a−w)/2 |
| 1893 | None | Always | η > max(0,−b−w)/2 |
| 177, 1425 | Two | −w ≤ a < 0 < b ≤ w | η > 0 |
| 177, 1425 | All | Always | η > 0 |

**At w < ν ≤ h**, S = H. For an exact reading R = E, and
at any positive radius R = H. Here E can differ from S only
for **all four counts** on 1425 or 177. The next test resolves
these last cases.

### The joint rule

For 1425 take (p,q) = (−a,−b). For 177 take (p,q) = (b,a).
These are lengths from the endpoints of the center interval.
Define c = min(q,3w−p). A match belongs to S and is absent from E
precisely for all four counts on the indicated geometry when

    ν > w,       w < q ≤ p < h,       and       (p = q or ν ≤ c).

Outside this difference, J = E = S. Inside it the infimum for
a joint match is

    r = (c−w)/2     if ν ≤ c
    r = 0           if ν > c    (necessarily a fixed shift).

**Equality is excluded in both cases.** The order matches in J
exactly when η > r. Together with the preceding tests, this also
specifies every joint onset. An E match has included zero.
An order absent from S never matches.

To see why, consider the gaps that remain after discarding
any gap containing another one for this same geometry and
choice. The [absolute-mark proof](#independent-proof-over-the-continuum)
below verifies the following entire list by rank. Each row gives
the upper limit on the lower offset and the lower limit on the
upper offset, approached from opposite sides.

| Direction | Limits | When present in S outside E |
|---|---|---|
| Negative | −w, q−h | Always |
| Positive | p−w, w | Always |
| Negative | p−3w, p−3w | p = q and ν > 3w−p |
| Positive | p, p | p = q and ν > p |

The first two widths are q−w and 2w−p. Their minimum is c−w.
The last two, when present, permit arbitrarily small differences
while excluding equality. For a fixed shift the extra contact
first appears strictly beyond c. The largest positive first
radius is **0.05 µm**, reached only at p = q = 0.3 with
0.2 < ν ≤ 0.3, since q ≤ p implies c ≤ 1.5w.

### When intersecting the lists is safe

At zero radius R ∩ S = E. At positive radius S ⊆ R, so R ∩ S = S.
The [compact rule](../../../physics_first/ring_lag_joint_regions.py)
therefore has exactly one way, plus its reflection, to disagree
with the intersection. An extra match from intersecting lists
occurs for all four counts on 1425 or 177 precisely when

    w < ν ≤ c        and        0 < η ≤ (c−w)/2.

For 1425 these conditions say

    ν > w,    η > 0,
    a ≥ max(ν−3w, 2η−h),       b ≤ min(−ν, −w−2η).

Reflect [a,b] for 177. At most one direction of the center shift
can qualify. At a given report the entire joint set therefore
equals either the exact set or the sign set. The intersection
can still give a wrong minimum. It is safe for a selected list
iff the list includes no order of the affected geometry or the
test above is false.

For slices over η use zero, h and the positive first radii of
R and J. For slices over ν use 0,w,h and the values of
u−w, 3w+u, −v in (0,h) for (u,v) = (a,b) or (−b,−a).
The joint radius inside ν ≤ c is independent of ν. No new cut
in ν is needed. Each positive contact belongs to its left piece.

## The least number of counts

For a selection first check that there are eligible orders.
If the signed comparison has no link, return that answer.
Otherwise intersect the selection with the matching geometries
for costs 0, 1, 2 and 4 in turn. The first empty result gives
the minimum. If all four choices admit a match, report failure.
Each choice contains all counts in the preceding choice. This
test applies on individual maps and orders too. The identified
originals need zero counts whenever the selection exists.

### All ten maps

For pairs at ν = 0 use zero counts. At ν > 0 the following
table gives the starting rule for H, and for R at positive η
by the [same-map replacement argument](../r427/REPLAY.md#the-least-number-of-counts).
Read down the relevant column. Require the **whole** shift
interval [a,b] to lie in one listed interval or singleton,
including endpoints. Test adjacent entries separately. An interval
that fits nowhere leaves a match even with all counts.

| Counts | Positions, either horizontal case | Combined, either horizontal case |
|---:|---|---|
| 0 | {0} | [0,w] |
| 1 | [−w,0] | [−w,0] |
| 2 | [0,w] | No addition |
| 4 | {−h} or {h} | {−h} or [w,h] |

For example, no positions match at cost zero only if M and
its reflection both fail. One count also has to eliminate O
and Z, leaving [−w,0]. Two remove O and Z on both sides of
the comparison, adding [0,w]. Four must remove F and its
reflection. The two singleton end shifts are the only
additions. Combined uses geometry 1425 alone.

Use the following adjustments for S, J and E. For R at zero
radius use E. For R ∩ S use E at zero and S otherwise.

1. **Positions with hidden horizontal alignment** keep the table
   throughout. Whenever removing matches on 177 or 1425 could
   matter, 481 or 1577 respectively are still available. The
   no-count omissions on 22 and 1893 leave 2205 whenever O holds.
2. **Positions with known horizontal alignment or combined, at
   0 < ν ≤ w**, use the first two rows unchanged. Two counts
   now work for any [a,b] inside [−w,w]. Four work on every
   remaining interval. This follows by removing the specified
   two- and four-count matches. All of S, J and E agree.
3. **The same selections at ν > w** use the original table for
   S. For J also allow cost 4 if [a,b] passes the following
   extra test. In the positions case try [−b,−a] as well.
   For E evaluate the extra test at η = 0.

       (η = 0 and −h < a = b < −w)
       or
       (a ≥ ν−3w and b ≤ −ν and a ≥ 2η−h and b ≤ −w−2η).

The third adjustment removes the only possible extra four-count
match on 1425, or its reflection on 177 for known alignment.
For positions with hidden alignment, the **number** of matches
can still drop. At the first example's boundary, the four-count
intersection has 20 disjoint matches on 1425 and 1577. J leaves
10 on 1577. Reflect the interval and the totals go from 16 to
10 because 177 occurs on only six maps. With signed circulation
the reflected geometry has no surviving order.

## Worked Narrow records

The three [signed orders](circulation.csv) compare drawings
15 → 23 and 0 → 23 at widths 0, 0.1875 and 0.5 mm. Their
IDs are 13285, 16435 and 19375, with links 76, 76 and 69.
Each permits products 1/1 and 1/2. The [numerical values](../r427/REPLAY.md#worked-narrow-records)
are unchanged. In the [worked table](worked.csv) `lag` gives
ν and `lag_a`, `lag_b` give the two true offsets. A row with
`joint` zero documents a valid common reading on differing
signs. Another row can still pass both observations.

### Negative center interval

Take a = −0.35, b = −0.25, ν = 0.25. Then p = 0.35,
q = c = 0.25. At four counts the [two gaps](gaps.csv)
have endpoints −0.20 and −0.15, or 0.15 and 0.20.
For the negative pair one join gives the actual intervals
[−0.25,−0.20) for the second explanation and (−0.15,0) for
the first. For the positive pair the intervals are (0,0.15)
for the second and (0.20,0.25] for the first. The interior
edges of both gaps are excluded. One common reading needs
**η > 0.025**.

| Mode | Least at η = 0 | Least at 0 < η ≤ 0.025 | Least at 0.025 < η ≤ 0.4 |
|---|---:|---:|---:|
| E | 4 | 4 | 4 |
| R | 4 | Fail | Fail |
| S | Fail | Fail | Fail |
| R ∩ S | 4 | Fail | Fail |
| J | 4 | 4 | Fail |
| H | Fail | Fail | Fail |

The following examples use horizontal phase zero and the two
triples (u,v,s) in µm. Except for the first row all counts are
saved. Both explanations in each row agree on every saved
position. The same changes in circulation can accompany them.

| Record | First triple | Second triple | λ₁, λ₂ | ℓ | η |
|---|---|---|---|---:|---:|
| Two counts | (0.75, 0.65, −0.30) | (0.5125, 0.4125, −0.325) | −0.10, −0.10 | −0.10 | 0 |
| Opposite signs | (0.19975, 0.20025, −0.30) | (0.40025, 0.39975, −0.30) | 0.0005, −0.0005 | 0 | 0.001 |
| Negative | (0.199875, 0.050375, −0.25025) | (0.40025, 0.19975, −0.30) | −0.1495, −0.2005 | −0.175 | 0.0255 |
| Positive | (0.19975, 0.40025, −0.30) | (0.400125, 0.549625, −0.34975) | 0.2005, 0.1495 | 0.175 | 0.0255 |

With two counts, the complete lists (1,2,2,1) and (1,1,1,1)
agree at entries one and four. The [opposite-sign construction](../r427/REPLAY.md#worked-narrow-records)
extends to every η > 0 and fails the sign test. The negative
example has starts (−1,0), ends (1,−1), movements (0,2,0,−1)
and counts (1,1,1,1). It also permits ℓ = 0.399 with η = 0.26.
That reading is positive and outside the bound. The two
circular errors are 0.2515 and 0.2005.

Extending either center end or increasing ν loses the exact
advantage. At fixed s = −0.30 and ν = 0.30, the two gaps
have width 0.10 and η = 0.05 still separates. Increase ν
past 0.30 and both zero-width contacts enter. At ν = 0.301
the offsets −0.2995 and −0.3005 can both report −0.30
with η = 0.001. Now every η > 0 permits a match and η = 0
still separates.

### Small crossing and half steps

Take a = −0.001, b = 0.001, ν = 0.20. One count still
matches at the common true offset 0.0005. Use phases
(0.199375,0.199875), (0.40025,0.40075) and shifts 0.00075,
−0.0005. Both give starts (−1,0) and movements (0,2,0,−1).
The counts (2,1,2,1) and (2,1,1,2) agree on lower facing
and disagree on upper far. For this interval and bound, two
counts with sign exclude **every** match for every η. A
reading alone requires two counts at η = 0 and fails at any
positive radius. The bound alone fails. Above ν = 0.20
an exact offset can still match with all four counts.

At ν = 0.4, the `half` and `seam` rows use raw differences
+0.4 and −0.4. Both are recorded as negative with λ = −0.4.
They can share ℓ = −0.4 exactly or ℓ = 0.3995 at closed
radius 0.0005. Zero is a separate point throughout.

## Independent proof over the continuum

The [independent calculation](../../../tests/ring_lag_joint_cycles.py)
imports [R427 absolute cells](../../../tests/ring_lag_plan_cycles.py)
and [R426 directed cycles](../../../tests/ring_lag_arc_cycles.py).
It uses no production intervals, gap formulas or query results.
The [archive tests](../../../tests/test_ring_lag_joint_archive.py)
verify the reduction. The length-only [cases](cases.tsv) contain
no expected answers.

### From grid indices to strict tests

Recover absolute nearest marks including ties, reference jumps
and both directions of the drawing orders. There are 39 vertical
patterns and 207 choices including horizontal cells. Testing
starts and ends for the four jumps gives 208 surviving sources.
Nine target pairs on either explanation give 16,848 joint
candidates. Use units of w. Write A = a/w, B = b/w, V = ν/w
and T = λ/w in this proof.

Constrain the four potentials 0, −s, u and v by their source
and translated target cells, the common center interval on each
explanation, and v−u = T+4k, k in {−1,0,1}. Each constraint
bounds a potential difference. Require nonnegative weight around
every directed simple cycle, strictly positive if any edge is
strict. There are twenty cycles. For sufficiency tighten strict
edges by one sufficiently small positive amount. Finitely many
simple cycles remain nonnegative. Shortest paths from a new
source produce feasible potentials, then translate the first
potential to zero.

The [earlier pruning](../r426/REPLAY.md#absolute-observations-and-cycles)
retains 766 joint candidates with 114 distinct local conjunctions.
Closed tests reduce to identities and A ≤ B. The 72 other tests
have the form

    c + i A + j B + k T > 0,      ij = 0,      i,j,k ∈ {−1,0,1}.

Thus an allowed assignment at an offset contact extends to
adjacent open cells. Keep a separate bit for **each joint
assignment**. Evaluating the tests at a true offset gives two
bit sets, one for each explanation.

### All center and bound orders

The [R427 partition](../r427/REPLAY.md#why-finitely-many-center-and-bound-reports-suffice)
keeps every affine lag cut, its negative and the integer cuts
meeting [−2,2] somewhere on −2 ≤ A ≤ B ≤ 2. These 41 levels
include zero and both half steps. Adjacent distinct levels
give open cells. Keep singleton contacts as well. The order can
change only on the 32 normalized equality lines that meet the
triangle, including the tests independent of T.

Project vertical lines and all intersections onto A. At each
of nine cuts and in each open strip take every B boundary and
intervening interval. Their order is constant in an open strip.
This gives 217 distinct center orders. Insert ±V. Every new
contact comes from the absolute value of a level. Keeping all
contacts and intervening intervals gives **3,221 [triples](../r427/bounds.tsv)**.
The endpoints for the short tests, including p, q, 3w−p
and the fixed-shift test, are among these ranks. The lines
A+B = ±3 are included. They will decide which of the two
nonzero widths is smaller.

### Joint assignments and distances

For each triple, use integers after clearing denominators.
Double the coordinates to evaluate open-cell midpoints exactly.
At V = 2 verify identical assignment sets at ±2 and retain
only −2 as a point. Keep zero as its own cell. For each
unordered pair of offset cells X,Y with repetition, use

    (first(X) ∩ second(Y)) ∪ (first(Y) ∩ second(X)).

The two orientations matter. Impose the same sign on both
cells for J. Only then project surviving assignments onto the
28 geometry and count choices. A common cell attains zero by
taking the same offset twice. For distinct X before Y compare
both distances around the circle in units of w,

    inf Y − sup X                 4 − sup Y + inf X.

The first is always at most the second within one sign. The
gap between distinct cells is attained only for two singletons.
Take half the smaller gap and rescale to µm. Keep attained
ties first. Of 701,296 cell pairs, 339,141 have one common
sign and 333,386 of these retain an assignment. Independently
recover E from the attained zero bits and S from the union
over all radii.

### Why the gap list suffices between representatives

Ranks alone need not order two lengths. Establish the following
on each weak order before using a representative's distances.

1. A common cell or an absent sign match is decided by membership.
   For the remaining assignments each nonzero point extends
   toward zero into its neighboring open cell of the same sign.
   The tests are strict and the bound allows this direction.
   At the seam approach −h from above. The archive check verifies
   both assignment inclusions for every such point. Any record
   at zero would require a common zero, already handled.
2. Hence open-cell pairs suffice for infima. For distinct true
   offsets of one sign a positive minimum cannot be attained.
   The larger magnitude can move a little toward the smaller,
   preserving the true bound, the assignment and the sign.
   A zero minimum would require E.
3. Form every gap [sup X, inf Y] between admissible open cells.
   Remove a gap only if it properly contains another available
   gap on the same geometry and count choice. Containment uses
   only weak order. The remaining gaps are exactly those in
   the [joint rule](#the-joint-rule). Check every endpoint
   against an affine level and every extra contact against
   the ranks of V and the fixed-shift condition. The 60
   affected triples give 120 positive gaps and 32 contacts.
4. With a contact the smallest width is zero. Otherwise the
   difference of the two widths is p+q−3w. Its sign cannot
   change within an order because A+B = ±3 is a partition
   line. This proves the stated affine infimum and exclusion
   over the whole region. The direct distance comparison
   agrees independently at each representative.

At most one joint onset is positive on a given triple. Positive
reading-only onsets occur only at ν ≤ w, so the two instruments
never introduce competing positive cuts. Take zero, h, any
positive first radius and every intervening open interval.
The 9,967 quadruples cover all 35 distinct sets of decisions
for the five modes on the 28 choices, including their endpoints.
Counts below describe checks, with no probability interpretation.

| First joint radius across 3,221 × 28 choices | Number |
|---|---:|
| Zero, included | 50,208 |
| Zero, excluded | 20 |
| Positive, excluded | 40 |
| Positive, included | 0 |
| No radius | 39,920 |

Across 279,076 decisions the reading alone permits 8,008
matches excluded by J, the sign alone 140, and their intersection
80. J permits 120 excluded by E. All choices nest as counts are
added. The exact and full-radius controls agree throughout.

## Controls and certificates

The [builder](../../../physics_first/ring_lag_joint_check.py)
writes 13 tables containing 19,711 data rows.

| Table | Rows | Contents |
|---|---:|---|
| [geometry](geometry.csv) | 7 | Drawings, horizontal access, multiplicities and links |
| [circulation](circulation.csv) | 6 | Exact common signed changes per link and product |
| [controls](controls.csv) | 1,344 | Every R427 result and example compared with J |
| [onsets](onsets.csv) | 12,884 | Four choices per triple, with equality, E, S and H |
| [gaps](gaps.csv) | 152 | Minimal gaps by inclusion, direction and shortest flag |
| [worked](worked.csv) | 16 | Explicit records including seams and opposite signs |
| [results](results.csv) | 700 | Five modes and four choices per profile |
| [examples](examples.csv) | 1,460 | Same fields for 73 further reports |
| [minimum](minimum.csv) | 324 | Six minima for three overall selections on 108 reports |
| [witnesses](witnesses.csv) | 1,493 | Phases, shifts, jumps, marks and readings |
| [groups](groups.csv) | 968 | Eligible orders, matches, maximum disjoint families and covers |
| [differences](differences.csv) | 28 | First profile per distinction, blank if absent |
| [transitions](transitions.csv) | 329 | First profile per five-mode cost vector and selection |

In [onsets](onsets.csv) read `g22` through `g2205` as conditions
on η. In results and examples the IDs in `witnesses` correspond
to the geometries in the same order. For each witness `lag`
is ν. Check each of 9,523 uses against its count and observation
mode. Recalculate absolute marks and reverse the drawings.
Of 1,493 witnesses, 469 have different true offsets. Fifteen
uses of different offsets are joint matches. Check all 16
values per section of each common numerical assignment against
the allowances. Substitute into both drawings' formulas and
verify negation on reversal for both products.

The earlier controls give 1,187 unchanged geometry lists,
151 strict subsets and six strict supersets when moving to J.
Only E can give a strict superset for J. R427 already tests the
earlier [fixed-reading controls](../r427/REPLAY.md#controls-and-certificates).

The 35 profiles use eleven geometry lists. Check all eleven
on every map and overall for two problems, two measurements
and both horizontal cases. The 88 selections give 231 groups
with a match, 649 separated and 88 without a signed link.
Check each identity, a matching with no reused endpoints,
and a vertex cover of the same size. Each edge of a disjoint
family needs its own cover vertex, proving maximality. Here
no comparison has two surviving orders. For every selection
check the five minima and their first profiles. Check the
all-map table and its adjustments over the entire partition.

The [method tests](../../../tests/test_ring_lag_joint.py)
include exact lengths, perturbations down to 10⁻⁶⁰ µm, fixed
shifts, sign changes, half steps, both examples and invalid
inputs. The [extended checks](../../../tests/check_ring_lag_joint.py)
compare all 90,188 first radii and 279,076 decisions from
intervals, the short tests and independent cycles. Rebuild
the first admissible record for 50,268 choices. Verify all
60 excluded infima and 39,920 full-radius absences. Read back
the marks in both directions. Verify the reader on 968 groups,
8,640 tables, 864 further missing-link answers and 103,072
onset labels. Check 6,594 radius pieces for 3,221 reports
and 2,286 bound pieces for 719 reports, including merged pieces
and every endpoint.

## Clean replay

Before new science verify 36,919 entries and 29 R374 interruption
hashes and reproduce [R427](../r427/REPLAY.md#clean-replay)
from a fresh export, including its extended checks and documented
examples. For R428 start a new disk export with the archived
results. Run these commands separately and sequentially from
the repository root. The [driver](replay.sh) uses the
[shared setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON as needed. Keep one
numerical thread, 1,536 MiB address space and 420 s per command
and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep raw logs local.

    timeout 420 bash docs/physics-first/r428/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r428/replay.sh maps
    timeout 420 bash docs/physics-first/r428/replay.sh traces
    timeout 420 bash docs/physics-first/r428/replay.sh comparisons
    timeout 420 bash docs/physics-first/r428/replay.sh response
    timeout 420 bash docs/physics-first/r428/replay.sh rounding
    timeout 420 bash docs/physics-first/r428/replay.sh recording
    timeout 420 bash docs/physics-first/r428/replay.sh starts
    timeout 420 bash docs/physics-first/r428/replay.sh intervals
    timeout 420 bash docs/physics-first/r428/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r428/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r428/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r428/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r428/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r428/replay.sh tests

Each phase checks 36,919 earlier entries, the 29 interruption
hashes, 1,254 inputs and 30 result hashes before and after.
Require 2,211 prerequisite tests, 476 earlier products, the
13 direct tables from R375 and R376 and the R405 audit.
Require all 13 R428 tables and the [figure](lag_joint.png)
for 490 products. Repeat all prerequisites and add 52 tests
for 2,263 targeted tests. The groups of 2,056, 46, 54, 55
and 52 tests run in separate processes to release their caches.

Run each extended command separately with the same limits
and the numerical Python interpreter. Only the standard library
is required. Repeat the 21 [reader commands](#reader) as well.

    timeout 420 python -BS -m tests.check_ring_lag_joint cells
    timeout 420 python -BS -m tests.check_ring_lag_joint marks
    timeout 420 python -BS -m tests.check_ring_lag_joint reader

Stop at this joint comparison on the 0.8 µm grid. No new sample,
design, placement search, retuning, added velocity error, noise
simulation, outline fit, evolution, 3D, pressure replay, solver
change, hardware, FEM or historical allocation enters the study.

[Water interpretation](../RING_LAG_JOINT.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
