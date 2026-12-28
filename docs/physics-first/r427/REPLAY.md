# Checking the count choice before a bounded offset is read

[Report](../RING_LAG_PLAN.md) · [Figure](lag_plan.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Checks](resources.txt)

## Fixed comparison

Scientific R427 asks for **one count choice** that distinguishes
the two groups on a specified selection for **every later offset
reading**. A single common reading for a single comparison defeats
that choice. The reading, phases and shifts witnessing another
comparison need not be the same.

The [input check](../../../physics_first/ring_lag_plan_inputs.py)
verifies 1,222 bound inputs. It rebuilds [R426](../r426/REPLAY.md)
and compares every field of 13 tables with 44,371 data rows.
Retain the ten 9 mm maps, placements, averaging widths, point
repeats, five positions per outline, both origins, 0.500 mm pitch
and correction, traversals, support, decisions and numerical
allowances.

Keep both [same-map problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate.

- **Pairs.** Compare 146 incompatible with 1,023 accurate pairs
  of drawings, leaving 1,831 others outside these groups. Both
  estimates in an accurate pair lie within 1% of the modeled
  initial slowing of spreading. An incompatible pair cannot put
  both within 1% of any one slowing, retaining the numerical
  allowances. There are 14,925 comparisons, each with two relative
  orders. Reversing a pair exchanges starts and ends and negates
  the four signed movements and both signed changes in circulation
  together. Reference counts keep their order.
- **Identified originals.** Compare 100 misses with 138 moved
  passes for 1,380 comparisons. Preserve drawing 0 first. Exclude
  two open readings and ten unchanged originals.

Positions use 31,230 [order identities](../r405/orders.csv).
For the combined measurement require agreement on both signed
changes in circulation under [common numerical assignments](../r397/REPLAY.md).
Keep the [joint products and residuals](../r398/REPLAY.md).
There are 377 pair and 49 original links. A selection with no
eligible signed link, including either Upper width, gets a
distinct answer.

## What the record contains

Use µm and the [R426 convention](../r426/REPLAY.md#what-the-record-contains).
One stationary grid per explanation, g = 0, reuse every reading and
take the higher mark on ties. Write p and q for the facing and far
vertical phases. Use

    δ = 0.8,   h = δ/2 = 0.4,   w = 1−δ = 0.2
    m(y,p) = floor((y−p)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(q−p),   d(x,y) = |wrap(x−y)|
    −h ≤ a ≤ s ≤ b ≤ h,   0 ≤ ν, η ≤ h,   −h ≤ ℓ < h.

Both centers of an explanation are at −s relative to their
respective zeros. Each explanation chooses its own s in [a,b],
including the case a = b. The shifts −h and h are distinct.
The raw offsets ±h both give λ = −h. If horizontal alignment is
known, the explanations share the horizontal phase. If hidden,
each explanation chooses its own, common to both sides.

Save the two starting heights relative to the reference centers,
m(y,p)−m(−s,p) and the corresponding expression with q. Keep four
signed movements in steps, horizontal then vertical on the facing
side, then the same on the far side. Count grid steps between
successive references at −1−s, −s and 1−s on each side.

| Choice | Cost | Counts kept |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower then upper facing, lower then upper far |

Always impose **|λ₁|, |λ₂| ≤ ν**. Four alternative measurements
give sets of matching comparisons for each choice.

| Set | Reader mode | Additional requirement |
|---|---|---|
| E | `value` | λ₁ = λ₂ for some exact value |
| R | `reading` | Some ℓ satisfies d(λ₁,ℓ) ≤ η and d(λ₂,ℓ) ≤ η |
| S | `sign` | The signs of λ₁ and λ₂ agree, with zero separate |
| H | `hidden` | None |

The independent bound applies to each true offset. **ℓ may be
outside [−ν,ν].** A sign record is an exact sign of the true
offset. Ignore η for E, S and H. Take unions over possible readings
within each mode, counting each order at most once. A match must
still agree on every saved field within that order.

## Reader

Run the [reader](../../../physics_first/ring_lag_plan_query.py)
from the repository root with Python 3.12 or later. Only the
standard library is needed. Give exact fractions or decimals
in µm, except for map widths in mm. Use an equals sign before
negative fractions. Give the two endpoints of s or `--exact` for
a **fixed s**. The flags `--bound` and `--radius` specify ν and η.

The defaults select pairs, positions alone, hidden horizontal
alignment, two counts, a finite reading and one example.
`--compare` shows all choices and modes. Each cell gives matching
comparisons / maximum disjoint. The last column gives the minimum.
`fail` means all four still admit a match.

    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --radius 0 --measurement combined --compare
    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --radius .001 --measurement combined --compare
    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --radius 1e-18 --horizontal known --compare
    python -BS -m physics_first.ring_lag_plan_query --a=-.001 --b .001 --bound .2 --radius .001 --measurement combined --compare
    python -BS -m physics_first.ring_lag_plan_query --a=-.001 --b .001 --bound .2 --radius .001 --compare

Use `--radii` to vary η and `--bounds` to vary ν, omitting the
quantity varied. Zero is shown separately. Each positive piece
includes its upper end. Merge adjacent pieces with the same
selected geometries in every column. `--onsets` gives the first
radius for the selection and for each eligible geometry. Read
`≥0` as admitting an exact reading, `>0` as requiring some positive
error, and `never` as excluding matches even at η = h.

    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --radius .001 --measurement combined --bounds
    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --measurement combined --onsets
    python -BS -m physics_first.ring_lag_plan_query --exact .35 --bound .2 --order 22 --radii
    python -BS -m physics_first.ring_lag_plan_query --exact .35 --bound .2 --horizontal known --onsets
    python -BS -m physics_first.ring_lag_plan_query --exact=-7/20 --bound 1/5 --radii
    python -BS -m physics_first.ring_lag_plan_query --exact .35 --radius .075 --order 22 --bounds

Inspect constructions or restrict a selection by map or order.
Omit η for `value`, `sign` or `hidden`. Use `--limit 0` to suppress
examples. The reader rounds circulation for display. The final
two commands distinguish a selection with no surviving movement
match from a selection with no eligible signed link.

    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --radius .001 --measurement combined --counts all --limit 3
    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --measurement combined --order 13285 --counts all --mode sign
    python -BS -m physics_first.ring_lag_plan_query --a=-.35 --b=-.25 --bound .25 --measurement combined --map narrow .1875 --counts all --mode value
    python -BS -m physics_first.ring_lag_plan_query --a=-.001 --b .001 --bound .2 --measurement combined --order 19375 --mode hidden
    python -BS -m physics_first.ring_lag_plan_query --exact .35 --bound .2 --radius .075 --order 22 --counts none
    python -BS -m physics_first.ring_lag_plan_query --exact .35 --bound .2 --radius .076 --order 22 --counts none
    python -BS -m physics_first.ring_lag_plan_query --a=-.4 --b .4 --bound .4 --radius .4 --problem original --counts none
    python -BS -m physics_first.ring_lag_plan_query --a=-.4 --b .4 --bound .4 --radius .4 --measurement combined --map upper .5

## Exact conditions

The [movement check](../r419/REPLAY.md#which-orders-can-match)
leaves 66 pair orders in seven [geometries](geometry.csv) and
no identified original. These weights apply across the ten maps
before testing starts and counts.

| Measurement | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, hidden horizontal | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, known horizontal | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

Filter the orders first by map, problem, measurement and horizontal
case. Check that the signed link selection exists before interpreting
a zero. For a count choice, retain exactly the orders satisfying
the following conditions. We give a direct construction and a
shorter equivalent test. An [independent proof](#independent-proof-over-the-continuum)
checks the reduction at every boundary and in every open region.

### From grid marks to two intervals

Represent a phase in (−h,h]. The cells A = (−w,w], B = (−h,−w]
and C = (w,h] give lower and upper step counts (1,1), (1,2) and
(2,1). The closed right ends implement ties up. For p, the
jump m(0,p)−m(−s,p) belongs to {−1,0,1}. Add it to the facing
start measured from zero, and treat q in the same way on the far
side. Match movements and both resulting starts. Compare only
the saved target counts. Keep both sides in each explanation
under the same s. The horizontal phase can be zero whenever
the movements allow common horizontal alignment.

Use the [open intervals from R425](../r425/REPLAY.md#which-offsets-pass).
Suppose p,q are in source cells (i,j], (k,l]. Require p+s,q+s
in translated target cells (u,v], (f,t], each translated by
its jump times δ. For the raw difference z = q−p one must fit
p and p+s respectively in

    J = (max(i,k−z), min(j,l−z)]
    K = (max(u,f−z), min(v,t−z)].

Each interval must have positive length. The open difference
K−J must meet [a,b]. Its two extremes each require an excluded
left endpoint. Expanding gives

    b > max(u−j, f−l),    a < min(v−i, t−k)
    max(k−j, f−v, f−j−b, k−v+a) < z < min(l−i, t−u, l+b−u, t−a−i).

Thus the allowable offsets are open even for a fixed s.
Translate by −δ, 0 and δ and keep copies meeting [−h,h].
Join explanations on the same saved record **before** dropping
the target cells and jumps. Each successful join gives a
rectangle of possible true offsets. Taking the two marginal
unions first could combine incompatible records.

### First common reading

Clip **each** open interval to [−ν,ν]. Discard empty results.
A new end is included only if it lay strictly inside the old
interval. Keep the two flags independently. At ν = h use
both copies of a permitted half step for distance, then wrap
the answer to −h. At ν = 0 a nonempty clip would be the closed
point zero. Here no joined rectangle contains (0,0).

For a pair x,y of allowable true offsets, a common reading exists
exactly when

    d(x,y) ≤ 2η.

Necessity follows from the triangle inequality. For sufficiency
take the midpoint of a shorter arc, for example
ℓ = wrap(x + wrap(y−x)/2). Either shorter arc works at an
antipodal tie. In particular, testing only common true offsets
misses the off-diagonal part of a rectangle.

The [direct calculation](../../../physics_first/ring_lag_plan.py)
keeps the first clipped interval fixed and adds −δ, 0 or δ to
the second. No more distant lift can reduce the distance. In
each lift order the intervals by lower end. Let e be the upper
end of the first and f the lower end of the second. The first
radius and equality condition for this lift are

    r = max(0, f−e)/2
    attained iff f < e or both e and f are included.

For ν > 0 every nonempty clip has positive length. When intervals
overlap, choose a common interior point. At an admitted contact
use both endpoints. Above the infimum, move inward from each end
by at most half its interval length and at most a quarter of
the slack 2η−(f−e). This preserves the distance test and avoids
any excluded end. Undo the lift, restore the explanation order,
and [reconstruct the phases](../../../physics_first/ring_lag_arc.py)
at the selected true offsets. Verify that all saved marks agree.

Minimize over the three lifts, then over all joined assignments.
At a tie prefer an included end. Repeat the same minimum over
the selected orders to obtain the **first radius for a selection**.
No surviving assignment means no match at any radius. An
included zero gives E. For S seek two offsets in the same open
half or the common zero. A feasible half step extends into its
negative side by openness. For H either clipped interval may
supply any point, provided both belong to the same rectangle.

The inclusions E ⊆ R ⊆ H and E ⊆ S ⊆ H always hold. At η = 0,
R = E. At η ≥ min(ν,h/2), R = H because every pair in the bound
has distance at most min(2ν,h). In particular this recovers full
uncertainty at η = h. A full independent bound ν = h allows any
true offset, still subject to agreement on the chosen reading.

### A short test for every geometry

Use the [R423 hidden test](../r423/REPLAY.md#exact-conditions)
at δ = 0.8 first. If ν = 0 every set is empty. Otherwise use
the following abbreviations, all with the strict comparisons
shown. A star evaluates the entire expression on [−b,−a].

    L = a < −w                 P = b > w
    O = L or P                 C = a < 0 < b
    V = ν > w                  M = L or b > 0
    Q = P and a < h            F = Q or C or (L and b > −w)
    G = (O and V) or (P and a < w+ν) or (L and ν > 3w+a)

| Geometry | None | Lower facing | Two | All |
|---|---|---|---|---|
| 177, 481 | M | M | O or C | F |
| 1425, 1577 | M* | O or C | O or C | F* |
| 22 | G | Q and V | Q and V | Never |
| 1893 | G* | O and V | Q* and V | Never |
| 2205 | O | O | O | Never |

A false entry excludes all four modes. Where H holds, the
[reduced rules](../../../physics_first/ring_lag_plan_regions.py)
below are exhaustive.

**For 0 < ν ≤ w**, E and S agree. They include every H match
except in the following rows. The last column tells when R
includes that omitted match.

| Geometry | Counts | Additional condition for omission | R recovers it when |
|---|---|---|---|
| 22 | None | Always | η > max(0,a−w)/2 |
| 1893 | None | Always | η > max(0,−b−w)/2 |
| 177, 1425 | Two | −w ≤ a < 0 < b ≤ w | η > 0 |
| 177, 1425 | All | Always | η > 0 |

**For w < ν ≤ h**, S = H. E agrees except for all four counts
on geometry 1425 under the following test, or 177 under its
reflection. Require either

    −h < a = b < −w             or             ν−3w ≤ a < b ≤ −ν.

These omitted matches return for every η > 0. Both endpoints in
the second condition count. All H matches that E retains are
present at η = 0. These rules recover the earlier [exact and sign
choices in advance](../r425/REPLAY.md#choosing-before-reading-the-offset).

Only **six of 28** geometry and count combinations can change
between E and R. For every **positive η** we have S ⊆ R, and
R agrees with H except possibly for 22 or 1893 with no counts.
A strictly positive first radius occurs on 22 exactly when
0 < ν ≤ w and w < a < w+ν. Reflect for 1893. Neither positive
threshold is attained. These are infima. Elsewhere the first
radius is zero with or without equality, or no radius works.

For a slice over ν at fixed a,b include 0,w,h and any of
p−w, 3w+p, −q in (0,h) for (p,q) = (a,b) or (−b,−a).
These include every change above. Each positive threshold
belongs to the interval on its left. For a slice over η include
0,h and the positive infima for the selection, again keeping
each positive endpoint on the left.

## The least number of counts

For any selection take the first cost 0, 1, 2 or 4 with no
matching order. Each choice contains the preceding counts.
If no cost works, report failure. This solves both individual
orders and maps using the tests above. A missing link still
has its own answer.

### All ten maps

At ν = 0 no counts are needed. For positive ν the following
table gives H and, by the replacement argument below, R at
**every η > 0**. Use the first row containing the whole center
interval [a,b] within one entry of the relevant column. Include
endpoints. Do not merge overlapping entries.

| Cost | Positions, either horizontal case | Combined, either horizontal case |
|---|---|---|
| 0 | {0} | [0,w] |
| 1 | [−w,0] | [−w,0] |
| 2 | [0,w] | No addition |
| 4 | {−h} or {h} | {−h} or [w,h] |

For example, with positions and no counts, removing M and its
reflection forces a = b = 0. With one count remove M, O and C,
which is exactly containment in [−w,0]. With two counts remove
O and C, leaving either central interval. With four remove F and
its reflection. Only the two exact end shifts are added. For
the combined case use the row for 1425 alone.

For **E** (also R at η = 0) and **S** the following adjustments
complete the table.

- Positions with **hidden** horizontal alignment keep the same
  minima. The position matches on 481 and 1577 remain available
  whenever 177 and 1425 respectively lose a two- or four-count
  match. The no-count exceptions are covered below.
- For positions with **known** horizontal alignment and for
  **combined**, if 0 < ν ≤ w, keep the first two rows. Two
  counts now work anywhere within [−w,w], even across zero.
  Four counts work on every remaining interval. This follows
  by deleting the two- and four-count entries specified above.
- For ν > w, S uses the original table. E additionally allows
  cost 4 under the negative test for 1425. For positions with
  known horizontal alignment also allow its reflection for 177.
  These are precisely the cases where E improves on S.

The [archive tests](../../../tests/test_ring_lag_plan_archive.py)
verify these all-map minima against the independent cycles.
On a restricted map use its own eligible geometries. For example,
177 occurs on six maps.

### Why some counts of matches change

At positive η, R can omit an H match only on geometry 22 or
1893 without saved counts. Either omission implies O, so 2205
still matches. Both exceptional geometries and 2205 occur once
on **every map** and all allow known horizontal alignment. None
has a signed link. They use the same accurate pair, drawings
0 and 23, on each map. The 66 surviving orders have distinct
incompatible endpoints, counting map identity.

Thus any disjoint family using an omitted edge can replace it
by the 2205 edge on that map without reusing either endpoint.
No disjoint family uses two of these three edges on the same
map. See all [20 replacements](replacements.csv). This proves
that R and H have the same maximum disjoint count for each
choice on each map and across all maps at positive η. In
particular, they have the same emptiness test and the same
minimum. A selection restricted to one order need not have
this property.

For example fix s = 0.35, ν = 0.20, positions alone, no counts.
Geometry 22 needs η > (0.35−0.20)/2 = 0.075. Its true offsets
can approach 0 from below and 0.15 from above. A reading of
0.075 at η = 0.076 covers −0.0005 and 0.1505. The exact
contact at η = 0.075 still rules out that order.

| Horizontal | Comparisons at 0 ≤ η ≤ 0.075 | Comparisons at 0.075 < η ≤ 0.4 | Maximum disjoint throughout |
|---|---:|---:|---:|
| Hidden | 46 | 56 | 30 |
| Known | 26 | 36 | 10 |

Reflect the interval to s = −0.35 for the threshold on 1893.
For these individual orders, a bound ν = 0.15 excludes the
match entirely. An increase above 0.20 admits an exact match.

## Worked Narrow records

The [three surviving signed orders](circulation.csv) all compare
drawings 15 → 23 and 0 → 23 on geometry 1425. Their order IDs
are 13285, 16435 and 19375 in increasing width. Links 76, 76
and 69 each allow products 1/1 and 1/2. The table gives common
changes for product 1/1 rounded to twelve decimal places. The
archive retains the fractions for both products.

| Width (mm) | Facing change (mm²/s) | Far change (mm²/s) |
|---:|---:|---:|
| 0 | −0.000636770025 | −0.000210223401 |
| 0.1875 | −0.000635549269 | −0.000209819973 |
| 0.5 | −0.000628137012 | −0.000207370546 |

### The interval from −0.35 to −0.25

Use ν = 0.25. The endpoints satisfy a = ν−3w and b = −ν.
The exact value separates with four counts, the sign still
permits all three matches. Widen either end by 0.001 or increase
ν to 0.251 and the exact value also permits all three.

For any η > 0 take 0 < t < min(0.025,η/2), s = −0.30 on both
sides of the comparison and horizontal phase zero. Use

    (p₁,q₁) = (w−t,w+t)          (p₂,q₂) = (h+t,h−t)
    λ₁ = 2t                     λ₂ = −2t                ℓ = 0.

The unshifted vertical cells are AC and BC. The jumps are
(0,0) and (−1,0), the targets AA and AA. The two explanations
give the same starts (−1,0), ends (1,−2), movements (0,2,0,−2)
and counts (1,1,1,1). This proves failure at **every positive
radius** with both signed changes. By taking t < ν/2 as well,
the construction works for every positive ν. At t = 0 one
lands on the grid boundaries and the same cell calculation no
longer applies.

Here are three of the [worked records](worked.csv), with all
four counts and lengths in µm. Each triple is (p,q,s). The
first two true offsets in the second row share a negative sign.
Their common movements are (0,2,0,−1). In the third row the
reading is **outside the bound**. Each true offset lies exactly
0.15 from the reading on the circle. A linear distance test
would reject this valid construction.

| First triple | Second triple | True offsets | ℓ | η |
|---|---|---|---:|---:|
| (0.19975, 0.20025, −0.30) | (0.40025, 0.39975, −0.30) | +0.0005, −0.0005 | 0 | 0.001 |
| (0.1875, 0.0875, −0.275) | (0.415, 0.185, −0.30) | −0.10, −0.23 | −0.165 | 0.065 |
| (0.125, 0.375, −0.30) | (0.475, 0.225, −0.30) | +0.25, −0.25 | −0.4 | 0.15 |

### A narrow crossing and both half steps

Now use [−0.001,0.001] and ν = 0.20. Two counts with the
exact sign or exact value work. Every positive radius again
allows all three matches with four counts. In the construction
above use s₁ = 2t, s₂ = −2t with 2t ≤ 0.001. Both target pairs
become CC, so both gap records become (2,1,2,1). The starts,
movements and true offsets stay the same. This also works
for arbitrarily small positive ν by shrinking t.

At ν = 0.40 take the raw differences +0.40 and −0.40. The
[half-step record](worked.csv) has phases (0.19975,0.59975)
and (0.40025,0.00025), shifts +0.0005 and −0.0005 and
counts (2,1,1,1). Both offsets are recorded as −0.40, so the
reading is exact. This larger ν also permits the earlier
[fixed reading +0.300 ± 0.099](../RING_LAG_ARC.md#the-whole-range-matters)
where two counts separate. That single observation cannot
guarantee separation for every future reading.

## Independent proof over the continuum

The [independent calculation](../../../tests/ring_lag_plan_cycles.py)
uses the [R426 directed cycles](../../../tests/ring_lag_arc_cycles.py)
from absolute grid marks. It has no dependency on the production
intervals, reduced rules or reader. It gives the builder two
files of input **lengths only**. Compare the resulting tables
with the independent decisions separately.

### Absolute marks and strict tests

Start with the seven drawing combinations. Check each pair
of 27 grids by [absolute nearest marks](../../../tests/test_ring_lag_archive.py).
There are 39 vertical patterns and 207 possibilities including
the horizontal cells. Enumerate the four jumps in {−1,0,1}.
[Check starts and ends](../../../tests/ring_gaps_cycles.py) in
both directions. Each of the 208 survivors admits nine candidate
target pairs per explanation, hence 16,848 joint candidates.

Work in units of w = 0.2 µm. Write A = a/w, B = b/w, V = ν/w
and T = λ/w in this section. Use four potentials 0, −s, p and
q in these units. Constrain −s to [−B,−A], p,q to their source
cells and p+s,q+s to the target cells translated by four times
the jumps. Require q−p = T+4k for k in {−1,0,1}. These wraps
suffice for T in [−2,2] since −4 < q−p < 4.

Each edge bounds a potential difference. Require every one of
the 20 directed simple cycles to have a nonnegative sum, strictly
positive if it uses a strict edge. This is sufficient as well
as necessary. Tighten the strict edges by a common small amount.
Finitely many simple cycles are involved, so none need become
negative. Shortest paths from an additional source then give
feasible potentials. Translate to put the first at zero.

Reuse the [earlier pruning on the wider unfolded domain](../r426/REPLAY.md#absolute-observations-and-cycles).
Of 504 local choices, 414 retain no wrap, 77 retain two and 13
retain three. There are 766 remaining joint candidates before
simultaneous feasibility, with 114 distinct local conjunctions.
Closed tests reduce to identities and A ≤ B. All 72 remaining
tests have the form

    c + i A + j B + k T > 0,     ij = 0,     i,j,k ∈ {−1,0,1}.

Every local solution therefore continues into adjacent true-offset
cells at a contact. Store a bit for each **joint** assignment.
For each true offset compute the bits allowed separately on the
first and second explanation.

### Why finitely many center and bound reports suffice

Collect every affine T level where a strict test can change,
its reflection and integer levels, retaining those meeting
[−2,2] somewhere on −2 ≤ A ≤ B ≤ 2. The 41 levels have the form
c + i A + j B with |c| ≤ 4 and at most one nonzero coefficient
i,j, equal to ±1. They include 0, ±1 and ±2.

The weak order of these levels can change only where two coincide.
Include the tests independent of T. After normalization, 32 lines
meet the triangle. Project vertical lines and all intersections
of the other lines within the triangle onto A, including its
boundaries. The nine cuts are −2, −1.5, …, 2. At every cut and
between successive cuts, take each permitted B contact and every
intervening open interval. The order of the B boundaries cannot
change between projected contacts. Using midpoints for open
pieces gives **217 distinct center orders**, including exact
shifts and coincidences.

At each center report insert −V and V into that order. Because
the levels include both signs, all changes occur at their absolute
values. Take every contact in [0,2] and every intervening open
piece. This gives **3,221 [triples](bounds.tsv)** in physical units.
They fix the ranks of all tests in the short rules too. For
example, a < w+ν tests the position of A−1 relative to V, and
ν−3w ≤ a tests the position of 3+A. Equalities and either
reflection are retained.

### Comparing two true offsets

Within [−V,V] keep every singleton cut and open interval. Use
exact integers after clearing denominators and doubling coordinates
for open-cell midpoints. Check the two half-step endpoints have
equal assignment sets and keep only −2 as a point at V = 2.
For each unordered pair of cells X,Y, allowing repetition, take

    (first(X) ∩ second(Y)) ∪ (first(Y) ∩ second(X)).

Only now project onto the 28 geometry and count choices by
checking the required count equality on the surviving assignment
indices. H uses all cell pairs, S those with the same sign, E
the same cell on both sides. An admitted common open cell gives
an identical true offset by choosing any point in the cell.
The zero cell is separate.

For R, equal cells attain distance zero. For distinct ordered
cells X before Y take both possible gaps, in units of w,

    inf Y − sup X                 4 − sup Y + inf X.

An end of an open cell is unavailable. For distinct cells the
gap is attained only for two singletons. Take half the smaller
distance, rescale to µm and prefer attainment at ties. The
calculation examines **701,296 cell pairs**, including **94,188**
with a surviving assignment and a shorter route across the wrap.

### Why distance comparisons between representatives are safe

Ranks do not in general determine the order of two distances.
A second calculation establishes the following on **each** of
the 3,221 weak orders, separately for every choice.

1. If the same cell admits both sides, the first radius is zero,
   included. If H is absent there is no radius. At V = 0 every
   assignment is absent.
2. At V > 0 a feasible point extends into each adjacent open
   cell inside the bound. This follows from the strict tests and
   periodicity at the seam. For a nonexact match two adjacent
   open cells with the same joint assignment therefore give
   infimum zero, excluded. Both statements use ranks only.
3. For each remaining match, enumerate all pairs of admissible
   **open** cells in increasing order. Every point solution
   extends to an interior approach, so these pairs suffice for
   infima. In every remaining case V ≤ 1, checked by rank. The
   direct distance is then at most half the circumference. A
   shorter route through the seam cannot intervene.
4. Write (pᵢ,qᵢ) for the right end of the earlier cell and left
   end of the later one. Set p = max pᵢ and q = min qᵢ. Check
   p < q and that **(p,q) itself occurs**. Thus every required
   gap contains [p,q] and one pair realizes this entire gap in
   the limit. Attainment would allow moving the offsets closer
   by openness inside the bound. The first radius is w(q−p)/2,
   excluded.

All tests in these four steps use only order, equality or
assignment membership. The last step occurs on 56 triples for
22 and 56 for 1893, always with no counts. Its endpoints are
exactly (0,A−1) and (0,−B−1) respectively, both ranks among
the levels above. In either case 0 < q < V ≤ 1. The
[archive tests](../../../tests/test_ring_lag_plan_archive.py)
verify the endpoints and these inequalities. The ranks therefore
prove the stated linear thresholds throughout each region. The
independent two-distance calculation agrees at every representative.

There is at most one positive change per triple. Test zero, h,
any positive threshold and the intervening open pieces. This
gives 9,887 quadruples and **33 [joint outcomes](cases.tsv)**,
each specifying all 28 decisions in all four modes. The archived
representatives are sufficient because the first-radius order,
attainment and earlier tests have just been fixed throughout
each piece.

| First admitting radius over 3,221 × 28 decisions | Number |
|---|---:|
| Zero, included | 50,208 |
| Zero, excluded | 3,800 |
| Positive, excluded | 112 |
| Positive, included | 0 |
| No radius | 36,068 |

A positive first radius can be attained on a single clipped
rectangle across the seam. The zero in this table is after
minimizing over the entire geometry. The distinction is checked
in the [method tests](../../../tests/test_ring_lag_plan.py).

## Controls and certificates

The 33 joint outcomes use eleven different sets of geometries.
Each is checked for 88 selections, covering the ten maps and
their union, the two problems, both measurements and each
horizontal case. For each eligible group verify the exact
identities, a matching with no reused endpoints and a vertex
cover of the same size. Each disjoint edge needs a different
cover vertex, proving maximal size. The totals are 231 groups
with a match, 649 separated and 88 with no signed link. No
surviving comparison has two orders. Check the four minima
for every selection, including positive radii whose outcome
was first encountered at zero.

The [table builder](../../../physics_first/ring_lag_plan_check.py)
writes 13 tables with 25,039 data rows.

| Table | Rows | Contents |
|---|---:|---|
| [geometry](geometry.csv) | 7 | Drawing IDs, horizontal access, multiplicity and links |
| [circulation](circulation.csv) | 6 | Both common signed changes for each link and product |
| [controls](controls.csv) | 7,988 | Earlier prospective and fixed-reading results |
| [onsets](onsets.csv) | 12,884 | Four choices per bound triple, with equality, E, S and H |
| [worked](worked.csv) | 7 | Explicit phases, true offsets, reading and all marks |
| [replacements](replacements.csv) | 20 | Exchanges preserving a disjoint family on the same map |
| [results](results.csv) | 528 | Four modes and four choices per joint outcome |
| [examples](examples.csv) | 816 | The same fields for 51 further reports |
| [minimum](minimum.csv) | 252 | Least costs for all 84 reports on three overall selections |
| [witnesses](witnesses.csv) | 1,225 | Phases, jumps, shifts, marks and numerical readings |
| [groups](groups.csv) | 968 | Eligible orders, matches, maximum disjoint families and covers |
| [differences](differences.csv) | 28 | First profile for each distinction, blank if absent |
| [transitions](transitions.csv) | 310 | Four-mode minimum outcomes per selection and first profile |

In the onset table `g22` through `g2205` give the conditions on
η for each geometry. In worked records and witnesses `lag` is
**ν**. Test `lag_a` and `lag_b` against this bound and, where
applicable, test both against `ell` at the report's η. Each ID
in the results corresponds to a geometry in the same position.
Recheck all 5,699 uses of the 1,225 witnesses. There are 363
with different true offsets accounting for 845 uses. Recalculate
nearest absolute marks and reverse the drawings. Substitute all
16 values per side of each signed joint assignment into both
drawings' formulas. Check the numerical allowances, common
changes and their negatives on reversal.

The earlier choices give 288 [R423](../r423/REPLAY.md), 904
[R424](../r424/REPLAY.md) and 88 [R425](../r425/REPLAY.md)
controls at this spacing. All 1,280 must agree. For each of
the 6,708 [R426](../r426/REPLAY.md) fixed-reading results and
examples, bound every possible true offset by min(h,|ℓ|+η).
For the exact nominal use |ℓ|. Compare the fixed nominal and
the union of exact values with E, the two-offset arc with R.
The earlier set must be a subset because its reading is a
permitted choice. Require equality for a centered arc and
for full uncertainty. In 3,056 cases containment is strict.

The [extended checks](../../../tests/check_ring_lag_plan.py)
compare 90,188 first radii and 276,836 decisions at contacts
and in open pieces with the direct solution and compact rules.
Check the earlier prospective choices, the R423 bound and
270,564 centered and one-sided arc reports. At ℓ = 0, η = ν
the earlier union and arc give E and H. The two arcs centered
at ±ν/2 with radius ν/2 recover S by taking the union of the
two arc decisions. At ν > 0 openness supplies the interior
side of a zero or half-step contact.

Verify the first admissible construction in both directions for
every match, checking the infimum itself when excluded. Use the
full-radius negative control when there is no match. Compare
the exact, sign and hidden constructions with the absolute
marks as well. Check the reader for all 968 groups, 2,844
comparison tables and 264 further missing-link answers. Verify
103,072 threshold labels including selection minima. Check
6,554 radius pieces on 3,221 reports and 2,198 bound pieces
on 703 reports, including all contacts, mergers and upper ends.

## Clean replay

Before new science verify 35,666 entries and 29 R374 interruption
hashes and reproduce [R426](../r426/REPLAY.md#clean-replay)
including its extended checks. For R427 use a fresh disk export.
Run each command below separately and sequentially from its
root. The [driver](replay.sh) uses the [shared setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON as
needed. Keep disk scratch, one numerical thread, 1,536 MiB
address space and 420 s per command and phase. The
[signal observer](../../workflow/REPLAY_SIGNALS.md) is optional
on daisy. Keep raw logs local.

    timeout 420 bash docs/physics-first/r427/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r427/replay.sh maps
    timeout 420 bash docs/physics-first/r427/replay.sh traces
    timeout 420 bash docs/physics-first/r427/replay.sh comparisons
    timeout 420 bash docs/physics-first/r427/replay.sh response
    timeout 420 bash docs/physics-first/r427/replay.sh rounding
    timeout 420 bash docs/physics-first/r427/replay.sh recording
    timeout 420 bash docs/physics-first/r427/replay.sh starts
    timeout 420 bash docs/physics-first/r427/replay.sh intervals
    timeout 420 bash docs/physics-first/r427/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r427/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r427/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r427/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r427/replay.sh tests

Each phase verifies 35,666 earlier entries, the 29 interruption
hashes, 1,222 inputs and 31 result hashes before and after.
Require 2,156 prerequisite tests, all 462 earlier products, the
13 direct R375 and R376 tables and the R405 audit. Add the
13 new tables and [figure](lag_plan.png) for 476 products.
Repeat the earlier tests and add 55 for 2,211 targeted tests.
The 2,056, 46, 54 and 55 tests run in separate processes to
release cached archives.

Run the extended checks individually under the same limits
with the numerical interpreter. These need only the standard
library. Also repeat the [reader examples](#reader).

    timeout 420 python -BS -m tests.check_ring_lag_plan cells
    timeout 420 python -BS -m tests.check_ring_lag_plan marks
    timeout 420 python -BS -m tests.check_ring_lag_plan reader

Stop at the choice before observing ℓ at δ = 0.8 µm. No new
sample, flow evolution, noise simulation, hardware qualification
or historical allocation enters this comparison.

[Water interpretation](../RING_LAG_PLAN.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
