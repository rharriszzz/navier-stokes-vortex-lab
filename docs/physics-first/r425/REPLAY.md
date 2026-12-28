# Comparing two explanations at the same exact vertical grid offset

[Report](../RING_EXACT_LAG.md) · [Figure](exact_lag.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Checks](resources.txt)

## Fixed comparison

The [input check](../../../physics_first/ring_exact_lag_inputs.py)
verifies 1,157 bound inputs and rebuilds all ten [R424 tables](../r424/REPLAY.md),
21,008 data rows. It checks every field against the archive.
Keep all ten 9 mm maps, placements, widths, point repeats, five
positions per outline, both origins, 0.500 mm pitch and correction,
traversals, support, decisions and numerical allowances fixed.

Keep the [two problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate and require the same map in both explanations.

- **Pairs.** Compare 146 incompatible and 1,023 accurate pairs of
  drawings. Exclude 1,831 other pairs. The 14,925 comparisons
  have two relative orders each. Reversing a pair exchanges
  starts with ends and negates the four movements and both signed
  circulation changes together. The references stay put.
- **Identified original.** Compare 100 misses and 138 moved passes.
  Keep drawing 0 first. Exclude two open readings and ten
  unchanged originals. There are 1,380 comparisons.

Of the 31,230 [orders](../r405/orders.csv), 377 pair and 49
original orders have signed circulation links. Compare positions
alone and also require both signed changes for the combined
measurement. Preserve the [common assignments](../r397/REPLAY.md)
and [products and residuals](../r398/REPLAY.md). An absent link
is distinct from a link excluded by the position readings.

## What the record contains

Use lengths in µm, g = 0, one stationary grid per explanation and
the same index for every use of a coordinate. Round to the nearest
index, taking the higher on a tie. Let p and q be the facing and
far vertical phases. The known spacing is δ.

    0 < δ ≤ 1,    h = δ/2,    m(y,p) = floor((y − p)/δ + ½)
    −h ≤ a ≤ s ≤ b ≤ h
    λ = ((q − p + h) modulo δ) − h,    −h ≤ λ < h
    |λ| ≤ ν ≤ h

The centers lie at −s from their respective local zeros. Each
explanation chooses one s in the same closed report [a,b]. The
two s need not agree. With a = b the shift is exact. The two
shifts −h and h are distinct. The lag has just one half-step
representative, −h. Both sides of one explanation use the same
horizontal phase. If horizontal alignment is known the two
explanations must share that phase.

Keep both starting heights. The facing reading at height y is
m(y,p) − m(−s,p). Use q on the far side. Keep the signed horizontal
and vertical movements on the facing side, then on the far side.
On each side count the steps between successive marks at −1−s,
−s and 1−s. Save only the selected counts.

| Choice | Number | Saved counts |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower then upper on each side, facing first |

For a specified λ, call its sign σ. Use three sets of matches
at any compatible ν.

- **E, exact.** Both explanations must use this λ.
- **U, union.** Take the union of E over all exact values of
  sign σ and magnitude at most ν. Within any one comparison
  the two explanations must still use the same value. Different
  comparisons may use different values.
- **S, sign.** In [R424](../r424/REPLAY.md#exact-conditions)
  two explanations may choose different magnitudes at most ν,
  both with sign σ.

Thus E ⊆ U ⊆ S. Count each comparison once in a union. A
single reported interval for λ with unobserved variation inside
it could permit different values in the two explanations.
That would require a separate calculation. No such variation
is included in E or U.

## Reader

Run from the repository root with Python 3.12 or later. The
[reader](../../../physics_first/ring_exact_lag_query.py) uses the
standard library. Give exact fractions or decimals in µm. Use
an equals sign before a negative fraction. Defaults are pairs,
positions, hidden horizontal alignment, two counts and the
exact offset. The comparison bound defaults to |λ|. Use
`--exact` for **shift s** and `--lag` for **offset λ**.

Compare all four choices and their minima at one bound or every
compatible bound. Each cell gives the number of comparisons and
the maximum sharing no record. Here each matching comparison
has just one matching order. A failure leaves at least one
comparison even with all four counts.

    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.001 --b .001 --lag .001 --measurement combined --compare
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.001 --b .001 --lag .201 --compare
    python -BS -m physics_first.ring_exact_lag_query --increment .7 --a=-.001 --b .001 --lag=-.31 --measurement combined --compare
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --exact=-.3 --lag=-.0005 --horizontal known --bounds

For a choice made **before** observing any lag answer, specify
the bound only, along with the center report. Each row includes
every answer to the calibration, even if both signs are possible
for the same order. Count that order once.

    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.35 --b=-.25 --lag-bound .25 --measurement combined --plan
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.35 --b=-.25 --lag-bound .251 --measurement combined --plan

Omit λ for the complete matching bands and strict thresholds per
geometry. Omit [a,b] and give λ to find the maximal closed ranges
for the center shift that leave no matches. **One** range must
contain the entire reported interval. Brackets include endpoints,
parentheses exclude them, and braces denote a single value.

    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.001 --b .001 --counts all --measurement combined
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --exact=-3/10 --counts all
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --lag=-.0005 --counts all

For a single choice, pick a measurement, site and averaging width
in mm, order, record type and number of examples. The two
constructions show possible nuisance parameters. Only the stated
observations distinguish the records. Circulation values are
rounded for display. Use [exact rationals](circulation.csv) in
substitutions. The last two commands distinguish separation from
missing links.

    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.001 --b .001 --lag .2005 --counts all --measurement combined --map narrow 0 --order 13285
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.001 --b .001 --lag=-2/5 --counts all --measurement combined --order 19375
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.001 --b .001 --lag .201 --mode union --counts all --measurement combined
    python -BS -m physics_first.ring_exact_lag_query --increment .7 --a=-.001 --b .001 --lag=-.31 --mode sign --counts all --measurement combined
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --exact=-.3 --lag=-.0005 --counts all --limit 0
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.4 --b .4 --lag=-.4 --problem original --counts none
    python -BS -m physics_first.ring_exact_lag_query --increment .8 --a=-.4 --b .4 --lag=-.4 --measurement combined --map upper .5

## Exact conditions

The [movement screen](../r419/REPLAY.md#which-orders-can-match)
leaves 66 pair orders in seven [geometries](geometry.csv) and
no identified originals. Each surviving order would have to
give the same number of steps for a 1 µm and a 2 µm movement.
For δ ≤ ⅔, ceil(1/δ) < floor(2/δ) separates them. At δ = 1 their
counts are 1 and 2. With λ = 0 both starts change by the same
amount and [R416](../RING_BASELINE.md) rules out a match. This
also covers ν = 0, when either nonzero sign is impossible.
An exact s = 0 gives the [R419 starts](../RING_LAG.md), which
also exclude every match. An interval merely containing zero
does not specify zero.

For **⅔ < δ < 1**, write w = 1 − δ, c = h − w, t = δ − 2w.
The following finite tests are necessary and sufficient on the
full domain. They use only the seven drawing combinations and
the fixed record, then exact comparisons of lengths. The shorter
rules below are consequences for particular reports.

| Geometry | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, horizontal unknown | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, horizontal known | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either horizontal case | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

Filter by map, measurement and horizontal alignment first. Add
the weights of the geometries that pass, once each. For each
record type E, U or S, read the choices in order 0, 1, 2, 4.
The first zero gives the minimum. If no choice gives zero, all
four fail. The same procedure applies to a single order.

### Which offsets pass

Each phase can be represented in (−h,h]. The step counts below
and above a zero at local marks −1, 0 and 1 determine three cells.
Ties assign the right endpoint of each cell to that cell.

| Cell | Phase | Counts |
|---|---|---|
| A | (−c,c] | 1, 1 |
| B | (−h,−c] | 1, 2 |
| C | (c,h] | 2, 1 |

Use the [same movement patterns](../../../physics_first/ring_lag.py)
as R419. For the two vertical source cells of one explanation
write (i,j] and (k,l]. For the two reference cells of p+s and q+s,
write (u,v] and (g′,t′], after adding each integer jump times δ.
The jump for p is m(0,p) − m(−s,p). Only −1, 0 and 1 can occur.
For instance a facing start equals its unshifted value plus
that jump. Match both starts by adding the first explanation's
unshifted starts minus the second's to the first jumps to get
the second jumps. Retain only target combinations with identical
selected counts. Horizontal phases follow the movement screen.
Where a common one exists, phase zero works.

For each wrap r in {−δ,0,δ}, put D = λ + r. Within this explanation
q − p = D. At a fixed λ the [construction](../../../physics_first/ring_exact_lag.py)
intersects the far cells translated by −D with the facing cells.

    J = (max(i, k−D), min(j, l−D)]       for p
    K = (max(u, g′−D), min(v, t′−D)]     for p+s

Both must have strictly positive width. Then the possible shifts
are exactly the open interval

    L = K.lower − J.upper < s < K.upper − J.lower = H.

Both endpoints are excluded because each difference uses an
excluded left endpoint. For the two explanations require

    b > max(L₁,L₂)    and    a < min(H₁,H₂).

These are two independent intersections with the same closed
report. Requiring the shifts to agree can lose valid comparisons.
Choose each s at the midpoint after clipping to [a,b], including
a valid singleton. Take p in the interior of J ∩ (K−s) and set
q = p+D. Reduce phases modulo δ. This gives an actual witness.

For fixed λ the same tests give **all separating center reports**.
Start with [−h,h]. For each feasible branch intersect every
remaining range separately with s ≤ max(L₁,L₂) and with
s ≥ min(H₁,H₂). Keep the nonempty results including singletons.
Discard only contained ranges. Avoiding a branch means the entire
closed report lies on one of those two sides, so the procedure
is exact by induction. Overlapping ranges cannot be merged.

Alternatively fix [a,b]. Expanding the four width and overlap
tests eliminates both phases and the shift. For **each**
explanation require

    b > max(u−j, g′−l)    and    a < min(v−i, t′−k)
    max(k−j, g′−v, g′−j−b, k−v+a) < D < min(l−i, t′−u, l+b−u, t′−a−i).

Subtract r from these open D intervals. **Intersect the two
explanations' λ intervals before taking the union** over compatible
paths. Clip the result to [−h,h). The left wall −h is included
only when it lies strictly inside an open interval. Merge only
strictly overlapping bands. When two open bands meet, their common
endpoint can be the only separating value between them. These
[ranges](../../../physics_first/ring_exact_lag_regions.py) give
a second test for E with no search over parameter values.

### Comparing every compatible bound

For each sign and geometry compute two thresholds. Use h when
there is no admissible magnitude. For a nonzero sign,

1. **τU** is the infimum of |λ| over its matching bands. A
   negative band contributes minus its right endpoint. A
   positive band contributes its left endpoint.
2. **τS** comes from the corresponding [R424 rule](../r424/rules.csv).
   Substitute δ, a and b. Discard any clause with a false fixed
   condition. Every remaining bound test is ν > constant. For
   each clause take the maximum of zero and those constants.
   Take the minimum over the surviving clauses and h.

A match is in U exactly when ν > τU and in S exactly when
ν > τS. Equality fails. Even an included −h belongs to an open
neighborhood before clipping, so it cannot be an isolated
minimum. Zero λ never gives a match. Always τS ≤ τU. Thus

    S loses this match under U exactly for τS < ν ≤ τU.
    U loses it under E exactly for ν > τU and λ outside the bands.

For any fixed λ restrict these tests to |λ| ≤ ν ≤ h. For the
least count, apply the [first-zero rule](#exact-conditions) to
the resulting sets. Only the thresholds of eligible geometries
can change the answer as ν grows. The reader checks the lowest
bound separately, then each piece with its right endpoint
included. This includes a bound of exactly h when λ = −h.

These are **all** the geometries for which some calibration gives
a strict inclusion U ⊊ S. A dash means equality throughout.

| Sign | None | Lower facing | Two | All four |
|---|---|---|---|---|
| Negative | 22, 177, 1425, 1893 | 22, 177, 481, 1893 | 177, 1425 | 177, 1425, 2205 |
| Positive | 177, 1425 | 177 | — | 177, 481, 1425, 1577 |

The [difference table](differences.csv) gives the first profile
for each attainable outcome on each of the 56 rows. Exactly
20 rows allow S without U. In all 51 rows where E is possible
some other calibration allows U without E. Geometry 2205 never
admits a common positive λ and never admits either sign with
all four counts.

## Choosing before reading the offset

Suppose we must choose counts for every possible reading up to
ν. For the exact instrument take U negative ∪ U positive, adding
the empty zero set. For the sign instrument use the corresponding
union of S. Either union counts a comparison only once. Requiring
agreement within a record still matters.

Across all ten maps, **an existing minimum for the sign is
unchanged**. The only possible improvement takes a failure to
four counts. There is no improvement for positions with hidden
horizontal alignment. For the other two comparisons the following
conditions are necessary and sufficient.

Use ⅔ < δ < 1 and **w < ν ≤ h**. Test the negative shift report
as follows, always within [−h,h].

| Report | Condition for improvement |
|---|---|
| Exact a = b = s | −2w ≤ s < −w **and** −t < s ≤ w−t |
| Positive width a < b | max(−2w, ν−δ+w) ≤ a < b ≤ min(−ν, w−t) |

- **Combined** uses this test directly, for either horizontal case.
- **Positions with known horizontal alignment** use this test
  or the same test on [−b,−a].

Outside these cases use the [R424 minimum for a reported sign](../r424/REPLAY.md#exact-conditions).
Even if the minimum stays the same the number of matches may
change. Use the [planning table](planning.csv) or `--plan`
for counts. The rule above addresses the three overall comparisons.
For individual maps use their eligible orders.

**Why only these spacings?** For a singleton, the intersection
[−2w,−w) ∩ (−t,w−t] requires w < t ≤ 3w. This is precisely
**¾ < δ ≤ ⅚**. The same constraints are necessary with positive
width, with the upper one strict. At δ = ⅚ the only improving
negative report is s = −⅓. For δ = 0.8, the exact shifts form
(−0.4,−0.2) µm. With ν = 0.25 the widest improving negative
interval is [−0.35,−0.25] µm. Both endpoints count.

The [independent calculation](../../../tests/ring_exact_lag_rules.py)
checks the rule over the whole domain. In the sweep below, combine
the two signs before taking each minimum. This gives 23 distinct
pairs of four geometry sets. Check that each change in a minimum
is a failure becoming four counts. For every center report, collect
the bound pieces where that happens. For the combined measurement
the pieces are exactly (w,h] for the qualifying singleton, or
(w,min(−b,δ−w+a)] if −2w ≤ a < b ≤ w−t, empty if the upper bound
is at most w. For known horizontal alignment also take the reflected
pieces. Every boundary used here occurs in the projection, including
a = b, the contacts ±2w and ±(t−w), and both variable cuts on ν.

## Exact centers and narrow crossings

### A single shift

With **all four counts**, a = b = s and ⅔ < δ ≤ 0.8, known
horizontal alignment or the combined measurement always gives
separation. With hidden horizontal alignment, positions match
exactly for

    w < |s| < t    and    |s|−t < λ < 0.

This requires δ > ¾. The ten matches can all be disjoint. They
use geometry 1577 at negative s, 481 at positive s. For δ = 0.8
and s = −0.3 the band is (−0.1,0) µm. [R424 witness 7496](../r424/witnesses.csv)
recurs as [13454](witnesses.csv) with λ = −0.0005 twice, hidden
horizontal offsets 0 and 0.3 and all four counts equal to one.
The new witness table records the actual maximum magnitude used.
At ν = 0.4 the sign alone allows 20 position matches with hidden
alignment, 10 with known alignment and 3 combined, for **each**
sign at this negative shift. Requiring a common value leaves
10, 0, 0 for the negative sign and 0, 0, 0 for the positive sign.

The upper spacing limit is sharp. For 0.8 < δ < 1 at either
s = −h or s = h, a positive λ permits all three circulation
matches with all counts exactly when w < λ < h−w. This band
opens as h becomes greater than 2w. At δ = 0.81 and s = −0.405,
λ = 0.2 works. See [13497](witnesses.csv).

### An interval across zero

For −w ≤ a < 0 < b ≤ w put A = −a, B = b and z = |λ| > 0.
Only 1425, 1577 and their reflections 177, 481 can remain.
The following compact tests give E for 1425, hence for all
three comparisons with circulation. Read ∧ before ∨.

    V = z > w
    M = (z < t+B) ∨ (z > δ−w−A)
    P = (z < w+A) ∨ (z > 2w−B)

| Sign | None | Lower facing | Two or all four |
|---|---|---|---|
| Negative | V ∨ (w−A < z < A) | V | V ∧ M |
| Positive | V ∨ (z < t) ∨ (z > δ−w−A) | V ∨ (z < min(B,t)) ∨ (δ−w−A < z < w) | V ∧ P |

At z = h use only the negative row. For either two or four
counts reflect A and B to get 177. For 1577 the positive test
remains V ∧ P. The negative test is M with two counts and

    (z < B) ∨ (z > δ−w−A) ∨ ((z > w−A) ∧ (z < t+B))

with four. Interchange A and B for 481. The [short-rule checks](../../../tests/ring_exact_lag_rules.py)
also cover the other two choices, where only saving lower facing
breaks the reflection symmetry.

For example, with two or four counts the combined comparison
admits a common **negative** λ at bound ν precisely for

    ν > w    and    (t+B > w    or    ν > δ−w−A).

This follows by intersecting z > w with M and z ≤ ν. The sign
alone admits matches whenever ν > w. With a positive sign U
and S both give matches whenever ν > w since A is positive.
The distinction survives arbitrarily narrow crossings.

### A direct construction

On any crossing of zero and for any ν > w, pick a positive
r less than min(w,c,−a,b,ν−w)/8. At geometry 1425 take horizontal
phase zero and these triples of facing phase, far phase and shift.

    (c−r/2, h+r/2, r)          (h+r/4, h+w+5r/4, −3r/2)

Both differences equal w+r. The source cells are AB and BA
and the targets are CB twice. The two counts on each side are
(2,1) and (1,2). Both starts and all movements agree. Thus even
an arbitrarily small crossing retains a positive band just above w.

With hidden horizontal alignment, for any ν > 0 use geometry
1577 and 0 < e < min(w,c,−a,b,ν)/8. The quadruples are horizontal
phase, facing phase, far phase and shift.

    (0, c−e, c−3e, 4e)         (c+e, h+e, h−e, −2e)

Both lags equal −2e, all counts are (2,1,2,1) and the starts
and movements agree. This works even when ν ≤ w.

### The 0.8 µm rule

Take δ = 0.8, s in [−e,e], 0 < e ≤ w = 0.2. Now h = t = 0.4.
The following minima follow by substitution in the crossing
conditions. A zero lag always needs zero counts.

- For **negative** λ with horizontal alignment hidden, positions
  separate with four counts exactly for e ≤ z ≤ w−e. Otherwise
  all four fail. With known alignment or the combined measurement
  all four fail for z > w. For z ≤ w no counts are needed except
  when w−e < z < e. In that case save two with known alignment,
  or one with circulation.
- For **positive** λ and all three comparisons, four counts fail
  for w < z < w+e or h−e < z < h. Else save two, with these
  exceptions. One suffices for positions with hidden alignment
  at z = w. With known alignment or circulation one suffices
  throughout e ≤ z ≤ w.

For e = 0.1 the two positive open bands touch at 0.3 µm.
**Exactly 0.3 separates with two counts** while both neighboring
open intervals fail with four. The negative interval for four
counts with hidden horizontal alignment similarly shrinks to
the single value −0.1 µm.

## Narrow examples

Geometry 1425 compares the incompatible pair 15 → 23 with
the accurate pair 0 → 23. Use horizontal phase zero. Each row
uses the same [signed assignments](circulation.csv). On Narrow,
widths 0, 0.1875 and 0.5 mm give orders 13285, 16435 and 19375
with links 76, 76 and 69. Each has products 1/1 and 1/2.
For example link 76, product 1/1 gives common changes of about
−0.000636770025 mm²/s facing and −0.000210223401 mm²/s far.
The archive tests substitute the exact 16 values on each side
against the same residual allowances for both explanations.

In the table use δ = 0.8 and s in [−0.001,0.001] µm unless
specified below. The two triples give (p, q, s) in µm. Each
[construction](witnesses.csv) gives the same four signed
movements (0, 2, 0, −1) in both explanations. Both starts are
(−1, 0). The last column shows all gap counts, even if the
record keeps fewer.

| ID | Incompatible | Accurate | λ values in µm | Gaps in the two explanations |
|---|---|---|---|---|
| 13205 | (0.7995, 0.0005, 0) | (0.40025, 0.40125, −0.0005) | +0.001 twice | 1111 and 2112 |
| 13214 | (0.199375, 0.199875, 0.00075) | (0.40025, 0.40075, −0.0005) | +0.0005 twice | 2121 and 2112 |
| 13248 | (0.19975, 0.40025, 0.0005) | (0.400125, 0.600625, −0.00075) | +0.2005 twice | 2112 twice |
| 13272 | (0.19975, 0.40025, 0.0005) | (0.40025, 0.60025, −0.0005) | +0.2005 and +0.200 | 2112 twice |
| 13360 | (0.199875, 0.599375, 0.00075) | (0.40025, 0.79975, −0.0005) | +0.3995 twice | 2111 twice |
| 13099 | (0.19975, 0.59975, 0.0005) | (0.40025, 0.00025, −0.0005) | −0.4 twice | 2111 twice |
| 13591 | (0.04975, 0.69975, 0.0005) | (0.35025, 0.04525, −0.0005) | −0.05 and −0.305 | 2111 twice |

- With λ = +0.001, witness 13205 works without counts. Lower
  facing separates every signed comparison by the crossing test.
  With only the positive sign and ν = 0.001, even a **common**
  smaller offset works with the lower facing count, as in 13214.
  The upper far count separates that record.
- At λ = +0.201 and ν = 0.201, 13272 works for S and 13248
  for U. Neither uses the specified offset throughout. The
  [bands](ranges.csv) exclude **every** construction for E with
  two or four counts. For negative offsets those bands run from
  −0.4 inclusive to −0.2 exclusive. For positive offsets they
  are (0.2,0.201) and (0.399,0.4).
- In 13099 the raw differences are +0.4 and −0.4. They represent
  the same λ = −0.4. A neighborhood of the wrap admits matches
  from both sides. The reported sign jumps at the wrap.
- **13591 uses δ = 0.7** and the same center interval. With
  ν = 0.31 both negative readings work for S. For a common
  negative lag the two-count test needs z > 0.3 and either
  z < 0.101 or z > 0.399. Neither is possible through h = 0.35.
  Thus even U excludes all three circulation comparisons.

## Independent proof over the continuum

The [cycle calculation](../../../tests/ring_exact_lag_cycles.py)
uses absolute marks and a graph of differences. It does not use
the production intervals, bands or sign thresholds to decide a
match. All tests are rational. The representative inputs encode
regions of the continuous problem, with no frequency interpretation.

### Feasibility and a fixed offset

1. Start with 27 combinations of horizontal, facing and far
   cells per explanation. The 39 vertical movement matches
   give 207 combinations including horizontal cells. Test all
   four jumps in {−1,0,1}. Check the starts and independently
   the ends. This leaves 208 assignments, with nine possible
   target cell pairs per explanation, or 16,848 joint candidates.
2. Work in units of h with X = w/h, Z = |λ|/h, U₀ = a/h and
   V₀ = b/h. Here 0 < X < 1, 0 ≤ Z ≤ 1 and −1 ≤ U₀ ≤ V₀ ≤ 1.
   Use potentials 0, −s, p and q in these units. For each of
   504 local source, jump and target combinations, impose the
   source cells on p and q and the targets lifted by twice the
   jumps on p+s and q+s. Bound −s by [−V₀,−U₀]. For sign
   ε = ±1, impose q−p = 2j+εZ with both inequalities, for each
   j in {−1,0,1}. Check Z = 1 on both raw lifts and retain only
   the negative answer for an actual reading.
3. An edge from i to j bounds potential j minus potential i.
   The sums along the 20 directed simple cycles must all be
   nonnegative and strictly positive on a cycle with any strict
   edge. This suffices. Since there are finitely many simple
   cycles we can tighten all strict bounds by a common small
   positive amount without making any sum negative. Shortest
   paths from an extra source give feasible potentials. Translate
   them to put the origin at zero.
4. Remove impossible branches, tautologies and the domain
   condition V₀ ≥ U₀. Exactly 59 strict affine tests remain.
   Take their union with the 50 [R424 cycle tests](../../../tests/ring_lag_sign_cycles.py)
   evaluated at a bound Z in these units. This gives 71 tests.
   None mixes the two center endpoints. For each candidate
   intersect the conditions within each wrap, join the two
   explanations and then union the possible wraps. Across
   all contacts, 576 negative and 390 positive candidate and
   wrap combinations are feasible somewhere before filtering
   counts. The raw half-step check is included.
5. Project the crossings of the 31 common endpoint levels
   onto X,Z. Include the other conditions and Z = 0,1.
   Project the resulting 58 lines and X conditions onto X
   to get 29 internal cuts. Lift back, keeping every contact
   and one midpoint between consecutive contacts. The order
   of the levels stays fixed inside each piece. Take all ordered
   pairs of endpoints from the same list. Two values inside
   one open piece give the same tests as its midpoint twice.
   This includes the diagonal and both half shifts. There are
   1,361 spacing and magnitude pairs, 877,113 lifted tuples
   and 11,195 distinct sets of true affine tests.
6. Compare the fixed-lag construction with all 49,118,328
   decisions for the seven geometries, four choices and both
   raw directions. Of these, 20,979,221 admit matches. With
   +h mapped to −h the public constructor makes 626,920 calls
   at the distinct truth sets. Read every one of the 237,803
   positive constructions directly from absolute positions in
   both directions. Include the horizontal phase, jumps, starts,
   movements, ends, saved counts and wrapped offset.

### Every bound for one center report

The preceding partition answers a point. To form U, hold **the
same δ, a and b** while varying the magnitude. It would be wrong
to combine lags taken from different center reports.

The [second projection](../../../tests/ring_exact_lag_sweep.py)
uses the same 71 tests and sweeps Z **last**. Include the walls
and U₀ = V₀. Eliminate Z, then V₀, then U₀ by projecting the
crossings of each pair of levels and all conditions independent
of that coordinate. Normalize each equation and discard only
planes missing the domain. This gives 120 internal X cuts,
129 levels for U₀, 70 for V₀ and 39 for Z. Again lift back
including the contacts and intervening open pieces. The integer
units in the sweep clear denominators for X and U₀, then allow
a further factor of two for V₀ levels and another for midpoints.

The 806,153 center reports give 18,964,529 lifted tuples and
36,645 distinct ordered sequences of truth sets. They visit
exactly the same 11,195 sets as the first projection. At a
contact remove tests that turn false before adding tests that
become true just above it. At the last magnitude the two raw
lifts agree, but the exact positive answer ends strictly before
h. The positive sign is still possible at **bound** h.

For each sign separately, move the bound up the ordered list.
Accumulate all exact matches seen so far and compare them with
the independent R424 sign result at that bound. Record every
earlier possible exact answer paired with the current bound,
including equality. Two ordered magnitudes within one open
piece have the same decisions as its midpoint used twice.
This covers 17,593,127 nonzero lag and bound pairs on the
distinct sequences. Zero is checked at the start of every
sequence. Neither inclusion ever fails.

The [1,016 inputs](cases.tsv) cover all distinct joint outcomes
for nonzero readings, 624 negative and 392 positive. Each outcome
combines the sign with twelve sets of matching geometries, one
per record type and count choice. The [23 planning inputs](plans.tsv)
cover every joint outcome before seeing the sign, including zero
bound. The files contain only lengths. The tests regenerate them
byte for byte. A separate check compares the full projected bands
with 43,198,176 decisions including every contact, every open
piece and only one representative of the half step.

## Controls and certificates

The [generator](../../../physics_first/ring_exact_lag_check.py)
writes eleven tables with 49,530 data rows.

| File | Rows | How to use it |
|---|---:|---|
| [Geometry](geometry.csv) | 7 | Drawing and order IDs, horizontal eligibility and links |
| [Circulation](circulation.csv) | 6 | Signed products and exact common changes |
| [Controls](controls.csv) | 7,400 | Reproduce 6,040 R424 results and 1,360 examples, then restrict to common values |
| [Ranges](ranges.csv) | 8,680 | All bands and strict thresholds for 310 center reports and 28 geometry and count choices |
| [Results](results.csv) | 12,192 | Twelve decisions for each nonzero profile |
| [Examples](examples.csv) | 516 | Twelve decisions for each of 43 named cases |
| [Minimum](minimum.csv) | 3,177 | Least counts for each case and each overall comparison |
| [Planning](planning.csv) | 66 | Save a value or sign for 23 profiles and 10 examples before seeing λ |
| [Differences](differences.csv) | 56 | Profiles witnessing each possible relation between E, U and S |
| [Witnesses](witnesses.csv) | 13,646 | Constructions used 49,707 times, including hidden values for verification |
| [Groups](groups.csv) | 3,784 | Orders, comparisons, maximum disjoint sets and covers |

Use one witness ID per geometry in listed order. The witness
field `lag` records the larger absolute magnitude actually used,
which can be smaller than the requested bound `nu`. The reported
shift range stays unchanged. An empty band or geometry list means
no match. For the hidden and reported R424 control rows, the
common-value column unions negative, positive and zero. Only
the old hidden result also allows opposing signs. Negative or
positive reports at bound zero are impossible.

The [archive tests](../../../tests/test_ring_exact_lag_archive.py)
recount every witness and verify all 43 geometry sets in all
88 selections. These are the ten maps and the total for two
problems, two measurements and two horizontal cases. The matching
list uses distinct records. The two cover lists touch every edge
and have the same total size as the matching list. This proves
maximality in cardinality. There are 1,027 selections with matches,
2,413 separated selections and 344 without a link. The latter
are Upper combined cases. The [reader checks](../../../tests/check_ring_exact_lag.py)
verify the displays, counts, maxima, minima, threshold pieces,
advance choices and the maximal closed intervals for s.

## Clean replay

First reproduce [R424](../r424/REPLAY.md#clean-replay) before new
science. For R425 use a fresh disk export. Run each phase separately
from its root. Set WATER_PYTHON, WATER_SCIPY_PATH and
WATER_PLOT_PYTHON if needed in the [shared setup](../r387/phases.sh).
The [driver](replay.sh) uses one numerical thread, 1,536 MiB
address space and 420 s per command. Apply the same time limit to
each phase. On daisy the [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r425/replay.sh maps
    timeout 420 bash docs/physics-first/r425/replay.sh traces
    timeout 420 bash docs/physics-first/r425/replay.sh comparisons
    timeout 420 bash docs/physics-first/r425/replay.sh response
    timeout 420 bash docs/physics-first/r425/replay.sh rounding
    timeout 420 bash docs/physics-first/r425/replay.sh recording
    timeout 420 bash docs/physics-first/r425/replay.sh starts
    timeout 420 bash docs/physics-first/r425/replay.sh intervals
    timeout 420 bash docs/physics-first/r425/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r425/replay.sh exact_lag

Verify 33,257 earlier entries, the 29 R374 interruption hashes,
1,157 inputs and 31 result hashes before and after each phase.
Require 2,056 prerequisite tests, all 436 earlier products, the
13 R375 and R376 direct tables and the R405 optimization audit.
The last phase adds eleven tables and [one figure](exact_lag.png),
giving 448 products. It runs the same 2,056 tests followed by
46 new tests in a fresh process to release the older archives
before the new sweep. All 2,102 are required.

Run the following checks individually with the same thread,
address space and time limits using the numerical interpreter.

    timeout 420 python -BS -m tests.check_ring_exact_lag points
    timeout 420 python -BS -m tests.check_ring_exact_lag bands
    timeout 420 python -BS -m tests.check_ring_exact_lag reader

[Recorded checks](resources.txt) · [Water interpretation](../RING_EXACT_LAG.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
