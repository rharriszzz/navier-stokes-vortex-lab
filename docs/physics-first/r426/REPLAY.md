# Checking an offset with a closed circular error range

[Report](../RING_LAG_ARC.md) · [Figure](lag_arc.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Checks](resources.txt)

## Fixed comparison

Scientific R426 compares two explanations of one observation.
The [input check](../../../physics_first/ring_lag_arc_inputs.py)
verifies 1,189 bound inputs. It reconstructs [R425](../r425/REPLAY.md)
and compares every field of eleven tables with 49,530 data rows.
Retain the ten 9 mm maps, placements, widths, point repeats,
five positions per outline, both origins, 0.500 mm pitch and
correction, traversals, support, decisions and numerical allowances.

Keep the [two problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate. Both explanations must use the same map.

- **Pairs** compare 146 incompatible with 1,023 accurate pairs of
  drawings. Exclude 1,831 other pairs. There are 14,925 same-map
  comparisons, each with two relative orders. Reversing a pair
  exchanges its starts with its ends, negates all four movements
  and negates both signed circulation changes together. The
  reference counts keep their order.
- **Identified originals** compare 100 misses with 138 moved
  passes, giving 1,380 comparisons. Keep drawing 0 first. Exclude
  the two open readings and ten unchanged originals.

Use all 31,230 [order identities](../r405/orders.csv) for positions.
For the combined measurement require both signed circulation changes
to agree using the same [common assignments](../r397/REPLAY.md),
[products and residuals](../r398/REPLAY.md). There are 377 pair
and 49 original links. Preserve a separate answer for no eligible
link, including both Upper widths.

## What the record contains

Use µm and one stationary grid per explanation. Set g = 0, take
the higher mark on a tie and reuse each reading. Write p and q
for the facing and far vertical phases.

    δ = 0.8,    h = δ/2 = 0.4,    w = 1−δ = 0.2
    m(y,p) = floor((y−p)/δ + ½)
    −h ≤ a ≤ s ≤ b ≤ h
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(q−p),    −h ≤ ℓ < h,    0 ≤ η ≤ h
    |wrap(λ−ℓ)| ≤ η

The true lag λ is the far minus facing offset. The measured value
is ℓ. Both +h and −h as raw differences give −h. The shifts s = h
and s = −h are distinct. Within each explanation both centers
lie at −s from their local zeros. The two explanations may choose
their own s from the same closed [a,b], including a singleton.
They share a horizontal phase if known. If hidden, each uses its
own phase, still common to its two sides.

Save both starting heights, using m(y,p)−m(−s,p) and the same
expression with q. Save four signed movements in steps, horizontal
then vertical on the facing side, then the same on the far side.
Count steps between successive references at −1−s, −s and 1−s on
each side. Compare only the counts saved.

| Choice | Cost | Saved counts |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower then upper facing, lower then upper far |

For each choice take three sets of matching comparisons.

- **E** (`exact`) uses λ₁ = λ₂ = ℓ, ignoring the error radius.
- **U** (`union`) requires λ₁ = λ₂ anywhere in the closed arc.
  This is the union of exact matches at every possible true lag.
- **A** (`arc`) allows each explanation its own λ in that arc.

Thus E ⊆ U ⊆ A. The shared value in U can vary between comparisons.
In every mode an order with more than one construction counts once.
No order can be rejected on the basis of a hidden phase, shift,
offset within its allowed range or unsaved count.

## Reader

Use Python 3.12 or later from the repository root. The
[reader](../../../physics_first/ring_lag_arc_query.py) uses
only the standard library and exact fractions or decimals.
Use an equals sign before a negative fraction. A site width is
in mm. The other lengths are in µm. Give both endpoints of s or
use `--exact` for a **fixed s**. Use `--offset` for ℓ.

The defaults are pairs, positions alone, hidden horizontal
alignment, two counts, mode `arc` and one example. Use `--compare`
for all choices and modes. Each cell gives the number of comparisons
and the maximum number using disjoint records. `fail` means four
are insufficient. A missing link gets its own message.

    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset .300 --radius .099 --measurement combined --compare
    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset .300 --radius .0991 --compare
    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset=-.1 --radius .0991 --horizontal known --compare
    python -BS -m physics_first.ring_lag_arc_query --exact=-.3 --offset=-.3 --radius .001 --measurement combined --compare

Omit the radius with `--radii` for a complete table of minima
or `--onsets` for the first matches. Zero is separate. Every
positive interval includes its upper endpoint. An onset `>0`
means any positive radius works for a match. `≥0` includes
the exact reading. `never` excludes the entire circle.

    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset 0 --measurement combined --radii
    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset .201 --measurement combined --onsets
    python -BS -m physics_first.ring_lag_arc_query --exact=-3/10 --offset=-2/5 --counts all --onsets
    python -BS -m physics_first.ring_lag_arc_query --exact=-.3 --offset=.25 --measurement combined --counts all --onsets

Omit ℓ with `--bands` for the matching measured offsets. Omit both
ℓ and η with `--segments` for the common true offsets and the
additional segments a range can cross.

    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --radius .001 --measurement combined --bands
    python -BS -m physics_first.ring_lag_arc_query --exact=-.3 --counts all --measurement combined --segments
    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --counts none --segments

For individual constructions, select the map or order, count
choice and mode. `--limit 0` suppresses examples. Circulation
is rounded only for display. The last two queries distinguish
no surviving match from no signed comparison.

    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset .201 --radius .001 --measurement combined --map narrow 0 --counts all
    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset .399 --radius .001 --measurement combined --order 16435 --mode union --counts all
    python -BS -m physics_first.ring_lag_arc_query --a=-.001 --b .001 --offset=-2/5 --radius 0 --measurement combined --order 19375 --counts all
    python -BS -m physics_first.ring_lag_arc_query --exact=-.3 --offset=-.3 --radius .001 --measurement combined --order 13285 --counts all
    python -BS -m physics_first.ring_lag_arc_query --exact=-.3 --offset=-.3 --radius .001 --measurement combined --mode exact --limit 0
    python -BS -m physics_first.ring_lag_arc_query --a=-.4 --b .4 --offset 0 --radius .4 --problem original --counts none
    python -BS -m physics_first.ring_lag_arc_query --a=-.4 --b .4 --offset 0 --radius .4 --measurement combined --map upper .5

## Exact conditions

The [movement screen](../r419/REPLAY.md#which-orders-can-match)
leaves 66 pair orders in seven [geometries](geometry.csv) and
no identified originals. The following weights count comparisons
across all maps before imposing the starts and saved counts.

| Measurement | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, hidden horizontal | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, known horizontal | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

Filter these orders by the problem, map, measurement and horizontal
case. For a given choice, sum the retained weights over the
geometries satisfying the test below. **The least cost with sum
zero** in order 0, 1, 2, 4 is necessary and sufficient. Each choice
keeps all the previous counts. If no cost gives zero, every choice
allows a match. The same rule applies to one order. Check link
availability before interpreting a zero.

### From marks to open intervals

Use the [R425 elimination](../r425/REPLAY.md#which-offsets-pass).
Represent a phase in (−h,h]. The cells A = (−w,w], B = (−h,−w]
and C = (w,h] give lower and upper counts (1,1), (1,2) and (2,1).
The closed right endpoints implement the tie rule.

For one explanation take source cells (i,j], (k,l] for p, q
and translated target cells (u,v], (g′,t′] for p+s, q+s. Each
translation is an integer jump times δ. For p the jump is
m(0,p)−m(−s,p), one of −1, 0, 1. Add it to the unshifted
facing start and do the same for q on the far side. Require
both starts to agree between explanations. Keep the joint
assignments with equal saved counts and the required movements.
The horizontal phase can be taken to be zero whenever the
movement pattern allows a common horizontal phase.

For raw difference z = q−p the facing phase and its shifted
value lie in the two intervals

    J = (max(i,k−z),  min(j,l−z)]
    K = (max(u,g′−z), min(v,t′−z)].

Both must have positive length. K−J, the set of possible shifts,
is open because each extreme uses an excluded left endpoint.
It must meet [a,b]. Expanding these conditions gives exactly

    b > max(u−j, g′−l),    a < min(v−i, t′−k)
    max(k−j, g′−v, g′−j−b, k−v+a) < z < min(l−i, t′−u, l+b−u, t′−a−i).

In particular the admitted true differences form an **open**
set even if a = b. Keep each interval with its target cells
and jumps until the two explanations have been joined. Taking
separate unions before checking agreement would mix incompatible
records.

### From two intervals to one error radius

Unfold the reported arc as [ℓ−η,ℓ+η] within [−δ,δ]. Use all
periodic copies of each open interval that can meet it. The
[implementation](../../../physics_first/ring_lag_arc.py)
first takes copies meeting the fundamental half step range,
then translates by −δ, 0 and δ. This covers every point of the
unfolded arc. Openness covers a contact at a half step from
both sides. Keep the original open ends, including where the
interval extends across the seam.

For one compatible assignment and two such copies I and J, set

    u = max(I.lower, J.lower)      v = min(I.upper, J.upper)
    f(ℓ) = max(u−ℓ, ℓ−v).

The arc must reach past each lower end and start before each
upper end. Thus both intervals meet it exactly when η > f(ℓ).
For a shared point we also need I ∩ J nonempty, or u < v. In
that case the same inequalities say the arc meets I ∩ J.

| Match | Necessary and sufficient for some compatible assignment and copies |
|---|---|
| E | f(ℓ) < 0 |
| U | u < v and η > f(ℓ) |
| A | η > f(ℓ) |

These conditions apply unchanged at zero radius. For each mode
retain the least f over its candidates. Dropping a term with
u−v ≥ δ is safe since 2η ≤ δ. A term with a smaller or equal u
and larger or equal v dominates another for every ℓ and preserves
a shared intersection whenever the other has one.

- A **negative** least value gives a match at zero, attained.
- A least value of **zero** separates exactly and gives a match
  at every positive radius.
- A **positive** least value below h is the largest separating
  radius. Equality still separates. A match exists immediately
  above it. There is no smallest positive admitting radius.
- With no usable term there is no match even at h. Any nonempty
  open set on the circle contains points strictly closer than h
  to a given ℓ, so a first admission at h alone is impossible.

For a fixed η take the union of the open intervals
(u−η,v+η) of positive length, requiring u < v in U. Use η = 0
for E. Merge only strictly overlapping intervals, then clip to
[−h,h). Two intervals touching at one excluded endpoint leave a
separating point. Include −h only if the open union contains it.

For a construction prefer ℓ, then one common true lag, then two
different true lags. Choose interior points of the intersections
with the arc if ℓ itself cannot be used. Wrap and reconstruct the
marks at those true values. For each explanation choose s in the
intersection of K−J with [a,b], using the midpoint even for a
valid singleton. Then choose p inside J ∩ (K−s), take q = p+z
and reduce both phases modulo δ. The [table builder](../../../physics_first/ring_lag_arc_check.py)
rereads the positions and verifies the two circular distances.

### Exactly where a union misses a match

There is a second way to calculate the thresholds. U needs only
the [earlier exact bands](../r425/REPLAY.md#which-offsets-pass).
If ℓ is in a band the infimum is zero, attained. Otherwise take
the nearest circular distance to their boundaries, including a
contact at distance zero. Equality is excluded. For no bands use
h as a sentinel for never.

For A keep that test and allow the arc to **cross** an additional
closed segment [x,y] in the list below. In one periodic copy
this means ℓ−η < x and ℓ+η > y. For a point x = y the arc must
straddle it. Taking the best translate gives the extra condition

    η > (y−x)/2 + |wrap((x+y)/2−ℓ)|.

This follows by writing the larger distance to the two ends as
half the length plus distance to the midpoint. Keep the lesser
of the U threshold and the thresholds for all listed segments.
For a given geometry and choice let these two infima be τᵤ and τₐ.
If τₐ < τᵤ, the **entire extra range is (τₐ, τᵤ]**. Otherwise
it is empty. When U is impossible the right endpoint is h.
Both modes agree exactly at zero. No attainment flag can give
an additional difference there.

For each retained order this locates A ∖ U. For an overall
separation decision take the minimum threshold over the retained
geometries, separately in each mode. At a tie for zero, any
attained match suffices. To see every cost change, partition η at
zero, h and all positive thresholds. A threshold belongs to the
piece on its left, so evaluate zero and the right end of each
piece (lo,hi].

### Additional segments for every center report

The following list is the [compact rule](../../../physics_first/ring_lag_arc_regions.py).
Omitted cases have no additional segment. Take unions of applicable
rows. The [independent proof](#independent-proof-over-the-continuum)
recovers the list from minimal consecutive blocks of true lags.
Here and below “two” always specifies the selected two counts.

**2205** has none. For **22** with no counts set (L,R) = (a,b).
For **1893** with no counts use (L,R) = (−b,−a). Use the first
applicable condition in each group below.

| Geometry and choice | Condition | Segment |
|---|---|---|
| 22 or 1893, none | R > w | [0, max(0,L−w)] |
| 22 or 1893, none | Otherwise L < −w | [0, 3w+L] |
| 22, lower | b > w and a < h | [0, max(w,a)] |
| 1893, lower | a < −w | [0,w] |
| 1893, lower | Otherwise b > w | [0,3w−b] |

For **1425 and 1577** put P = −a and Q = −b. For **177 and
481** use P = b and Q = a. Thus P ≥ Q. Use two abbreviations
in the table. A “singleton” has w < P = Q < h. “Outer” means
Q > w and P+Q < 3w. Each number in the last column written
alone means a point segment.

| Choice | Geometries | Condition | Segments or points |
|---|---|---|---|
| none | 1425, 177 | 0 < 2P ≤ w and Q ≥ −w | [P−w,−P] |
| lower | 177 | 0 < 2P ≤ w and Q ≥ −w | [P−w,−P] |
| lower | 1425 | Singleton and 2P > 3w | −P |
| lower | 177, 481 | Singleton and 2P > 3w | P−3w |
| two | 1425, 177 | 0 < P ≤ w and −w ≤ Q < 0 | 0 |
| two | 1425, 177 | Outer | [−w,Q−h] and [3w−Q,h] |
| two | 1425, 177 | Singleton | P−3w and −P |
| two | 481, 1577 | Singleton and 2P > 3w | P−3w |
| all | 1425, 177 | P > 0 > Q or P > −w > Q or (P > w and Q < h) | 0 |
| all | 1425, 177 | Q ≥ w and w < P < h | [−w,Q−h] |
| all | All four | w < Q < h | [P−w,w] |
| all | 481, 1577 | Outer | [3w−Q,h] |
| all | All four | Singleton | P−3w and P |

The [segments table](segments.csv) gives the common bands and the
extra segments for all 217 endpoint orders. Their lengths and
positions vary continuously within each strict ordering according
to the formulas. Use the actual a and b in the formulas or reader.

### Earlier measurements and the seam

- **η = 0** recovers [R425](../RING_EXACT_LAG.md) at ℓ. The
  only allowed true lag in both explanations is ℓ.
- **ℓ = 0** gives |λ| ≤ η in each explanation. A therefore
  recovers [R423](../RING_INTERVALS.md) with ν = η. At η = h
  every ℓ admits the full circle and A recovers R423 at ν = h.
  U can still be smaller. If s = 0 exactly there are no matches
  even with this full range, by the [starting heights](../RING_LAG.md).
- **One side of zero.** For a positive-length arc in [0,ν]
  with ν ≤ h, A is contained in the positive [R424](../RING_LAG_SIGN.md)
  set at ν. Feasible true lags are open for each fixed assignment.
  A solution at zero or +h can move slightly into the arc while
  preserving the assignment. This also works for a shared lag.
  The corresponding inclusion holds on [−ν,0] for the negative
  sign. Equality holds for arcs filling those entire intervals
  with ν > 0. For example the central [0.201,0.399] separates
  with two counts, whereas the entire positive range to 0.399
  contains the match at 0.2005. A singleton inside a strict sign
  uses the exact test. Zero alone excludes every match and a
  nonzero sign at ν = 0 is impossible.
- A range **touching** zero on one side can use the preceding
  argument. A range **crossing** zero can require opposite signs.
  Similarly the true half step belongs to −h. At an endpoint
  +h of a positive-length arc, move slightly left for the positive
  sign test. For a singleton use the stored −h. A range crossing
  the seam has two pieces in [−h,h). Keep both in the same
  comparison, including constructions using one lag on each side.

For a sign reported in advance take the union of the two
one-sided answers and the zero case. U on each side recovers
the corresponding R425 union. A on each side recovers R424.
Taking the two sign sets separately can miss a match if the
sign itself was hidden.

## The central example

Let s be in [−0.001,0.001] and write L = ℓ−η, R = ℓ+η in µm.
In this example every arc crossing the half-step seam contains
a matching half step. The following rules use ordinary containment
of [L,R] with the given representative ℓ. Put

    N = [−0.200,0]     P = [0,0.200]     B = [0.201,0.399]
    G = [−0.199,−0.001]    F = [0.001,0.200].

Say the arc crosses G when L < −0.199 and R > −0.001. Read
the following rows from the top down, stopping at the first
applicable cost. A dash means the cost is never the minimum.

| Cost | With circulation, either alignment | Positions with known alignment | Positions with hidden alignment |
|---:|---|---|---|
| 0 | In N without crossing G | In N without crossing G | Exactly {0} |
| 1 | In N or in F | In F | Exactly {0.200} |
| 2 | In P or in B | In N, P or B | In P or in B |
| 4 | — | — | In G |
| Fail | Otherwise | Otherwise | Otherwise |

To see this, intersect the arc with the following common-lag
bands, then check the extra segments. The [movement weights](#exact-conditions)
discard 481 and 1577 with known alignment and keep only 1425
for circulation. In this example 22, 1893 and 2205 never match.
Group the common offsets as follows in [−h,h).

    D = [−0.400,−0.200)      T = (0.200,0.201) ∪ (0.399,0.400)
    V = [−0.400,0)           Y = [−0.400,−0.199) ∪ (−0.001,0)

| Geometries | None | Lower | Two | All |
|---|---|---|---|---|
| 1425, 177 | D ∪ (0,h) | D ∪ (0,0.001) ∪ (w,h) | D ∪ T | D ∪ T |
| 481 | V ∪ (0,h) | V ∪ (0,0.001) ∪ (w,h) | V ∪ T | Y ∪ T |
| 1577 | V ∪ (0,h) | V ∪ (0,w) ∪ (w,h) | V ∪ T | Y ∪ T |

With no counts, 1425 and 177 add a crossing of G. With the lower
count only 177 adds that crossing. With two or all counts both add
a crossing of zero. Thus at ℓ = −0.100, reaching η = 0.099
still avoids crossing G. Immediately above, 1425 requires the
lower count and 177 still matches with that count. The hidden
horizontal case also has 481 and 1577, each with ten comparisons
surviving four counts there.

For two or four counts with circulation, U fails to see the
extra matches exactly for

    |ℓ| < 0.100,    |ℓ| < η ≤ 0.200−|ℓ|.

Indeed the only additional crossing is zero. Staying clear of
the common bands while crossing zero requires [L,R] inside
[−0.200,0.200]. In the positive interval B the largest separating
radius is 0.099−|ℓ−0.300|. In N and P it is the distance to the
nearer endpoint of that interval. All these maxima include equality.

More generally, for −w ≤ a < 0 < b ≤ w, the two and four count
tests on **1425** retain N and P. Replace B by [w−a,h−b] and
discard it if the ends are reversed. This follows from the
[R425 crossing conditions](../r425/REPLAY.md#an-interval-across-zero)
and the extra point zero. For 177 reflect [a,b] to [−b,−a].
At a = −e, b = e the high interval shrinks to the single value
0.300 at e = 0.100 and disappears for e > 0.100. The exact case
a = b = 0 instead excludes every match.

## Worked Narrow records

All three signed orders use geometry 1425 with drawings 15 → 23
and 0 → 23. The following are [actual constructions](witnesses.csv)
for the four-count arc test. Both horizontal phases are zero.
Triples give (facing phase p, far phase q, shift s) in µm. Starts
are facing then far. Movements and counts are in record order.

| ID | Incompatible | Accurate | True offsets | Starts | Movements | Counts |
|---:|---|---|---|---|---|---|
| 3061 | (0.19975,0.40025,0.0005) | (0.400125,0.600625,−0.00075) | 0.2005, 0.2005 | −1,0 | 0,2,0,−1 | 2,1,1,2 |
| 3081 | (0.199875,0.599375,0.00075) | (0.40025,0.79975,−0.0005) | 0.3995, 0.3995 | −1,0 | 0,2,0,−1 | 2,1,1,1 |
| 3091 | (0.19975,0.59975,0.0005) | (0.40025,0.00025,−0.0005) | −0.4, −0.4 | −1,0 | 0,2,0,−1 | 2,1,1,1 |
| 3121 | (0.19975,0.20025,0.0005) | (0.40025,0.39975,−0.0005) | 0.0005, −0.0005 | −1,0 | 0,2,0,−2 | 2,1,2,1 |
| 3190 | (0.19975,0.70025,−0.3) | (0.40025,0.09975,−0.3) | −0.2995, −0.3005 | −1,0 | 0,2,0,−1 | 1,1,1,2 |
| 3215 | (0.19975,0.50025,−0.3) | (0.425,0.675,−0.3) | 0.3005, 0.2500 | −1,−1 | 0,2,0,−1 | 1,1,2,1 |
| 3229 | (0.19975,0.10025,−0.3) | (0.40025,0.19975,−0.3) | −0.0995, −0.2005 | −1,0 | 0,2,0,−1 | 1,1,1,1 |
| 3238 | (0.150,0.550,−0.3) | (0.40025,0.69975,−0.3) | −0.400, 0.2995 | −1,−1 | 0,2,0,−1 | 1,1,2,1 |

- Rows 3061 and 3081 apply at ℓ = 0.201 and 0.399 respectively
  with η = 0.001. For any positive η an interior point of the
  adjacent matching band exists. Row 3091 gives raw differences
  +0.4 and −0.4 at the exact same ℓ = −0.4.
- Row 3121 works at ℓ = 0, η = 0.001. Replace its two triples
  by (w−t,w+t,2t) and (h+t,h−t,−2t). For any positive η choose
  0 < t < min(0.0005,η/2). The phases stay in the same source
  and target cells with the same jumps and the two lags are ±2t.
- For row 3190 fix s = −0.300. Use (w−t,0.700+t,s) and
  (h+t,0.100−t,s) with the same bound on t. The unchanged
  marks now give −0.300+2t and −0.300−2t. This works for every
  positive radius at ℓ = −0.300, wholly within one sign even for
  arbitrarily small radii.
- For this fixed s the common band for all four counts is empty.
  The extra segments are the points −0.300, 0 and +0.300 and
  the intervals [−0.200,−0.100], [0.100,0.200]. With z = |ℓ|
  the largest separating radius is the minimum of z, |z−0.300|
  and max(0.200−z,z−0.100). Rows 3215 and 3229 work at
  ℓ = 0.250 and −0.150, both with η = 0.051. At 0.050 the arc
  only touches an end and still separates. For row 3238 use
  −0.400 ± 0.101. The second lag is 0.1005 from the first around
  the circle. At radius 0.100 the record still separates.

Each row admits the six [signed assignments](circulation.csv),
one per product and order. At zero width order 13285 compares
1463 with 1223 using link 76. The two products 1/1 and 1/2
both give facing change −0.000636770025 mm²/s, with far changes
−0.000210223401 and −0.000280286887 respectively, rounded here.
At widths 0.1875 and 0.5 mm use orders 16435 and 19375 with
links 76 and 69. The three comparisons are disjoint. Reversing
both pairs negates both signed changes and movements, swaps
starts with ends and preserves every equality.

## Independent proof over the continuum

The [cycle calculation](../../../tests/ring_lag_arc_cycles.py)
and [sweep](../../../tests/ring_lag_arc_sweep.py) use absolute
marks, directed cycle inequalities and integer comparisons. They
do not call the production offset formulas. The sweep supplies
only input lengths to the table builder. Its answers are used
separately in the [archive tests](../../../tests/test_ring_lag_arc_archive.py)
and [extended checks](../../../tests/check_ring_lag_arc.py).

### Absolute observations and cycles

1. Start from the seven drawing combinations and [test every
   pair of 27 grids](../../../tests/test_ring_lag_archive.py).
   Nearest absolute marks give 39 vertical patterns and 207
   possibilities including horizontal cells. Enumerate all four
   jumps in {−1,0,1}. [Compare starts and ends](../../../tests/ring_gaps_cycles.py)
   independently to check reversal. The 208 surviving assignments
   have nine possible target pairs on each explanation, for
   16,848 joint candidates.
2. Use units of w = 0.2 µm. Write A₀ = a/w, B₀ = b/w, X = ℓ/w,
   R = η/w and T for an unfolded true lag in these units.
   The three cells are (−1,1], (−2,−1] and (1,2]. Use four
   potentials 0, −s, p, q in the new units. Constrain the second
   to [−B₀,−A₀]. Bound p and q by their source cells, p+s and
   q+s by their targets shifted by four times the jumps. For
   T in [−4,4] require q−p = T+4k using both directions, for
   each k in {−1,0,1}. These wraps suffice since the raw
   difference is strictly between −4 and 4.
3. An edge from i to j gives an upper bound on the potential
   at j minus that at i. A left endpoint is strict. The 20
   directed simple cycles must have nonnegative sums, strictly
   positive if any edge is strict. This is sufficient. Tighten
   all strict edges by a common small positive amount. There
   are only finitely many simple cycles, so none becomes negative.
   Shortest paths from an extra source now give feasible
   potentials. Translate to put the first at zero.
4. Discard inequalities true everywhere and wraps ruled out by
   the limits of any one cycle. Of 504 local combinations, 414
   have no wraps left, 77 have two and 13 have three. There
   remain 766 joint candidates before simultaneous feasibility,
   with 114 distinct local conjunctions. The only closed tests
   are identities and A₀ ≤ B₀. The 72 remaining tests are

       c + i A₀ + j B₀ + k T > 0,    ij = 0,    i,j,k ∈ {−1,0,1}.

   This gives a separate proof of openness in the true lag for
   fixed center bounds. Keep one bit per **joint** assignment.
   Record feasibility for each explanation separately. Filter
   by geometry and the actual equality of the chosen counts.

### Exact points and positive arcs

At fixed A₀,B₀, collect the levels t where one of the nonconstant
tests changes with T, including the integer levels −4 through 4.
At a contact remove the falling tests first, evaluate equality,
then add rising tests. Keep the truth set at each level and in
each intervening open cell. At R = 0 intersect the two assignment
sets at X, including exact contacts.

For R > 0 a closed arc meets a consecutive block of open cells
i through j, with zero-based indices determined by

    tᵢ ≤ X−R < tᵢ₊₁        tⱼ < X+R ≤ tⱼ₊₁.

An assignment feasible at a contact continues into the adjacent
interior of the arc by openness. Thus no endpoint-only admission
is lost. Let Fₖ and Gₖ be the two assignment sets on cell k.

    U = union over k of (Fₖ ∩ Gₖ)
    A = (union over k of Fₖ) ∩ (union over k of Gₖ)

Both expressions keep the joint assignment index until the end.
Project onto the 28 geometry and choice combinations only then.

A minimal block for a given match ceases to admit it if either
end cell is removed. A one-cell block gives a common true offset.
A longer minimal block cannot contain a shared solution, since
one cell would then suffice. It requires extending strictly past
both ends of [tᵢ₊₁,tⱼ]. Conversely every arc crossing that
segment meets the whole minimal block and therefore works.
Any admitting block contains a minimal one by successive removal.
Discard segments of length at least four and keep one periodic
copy with midpoint in [−2,2). A segment shorter than four with
that midpoint fits within the unfolded range. This proves the
segment description, including zero-length segments.

### Why the finite sweep is exhaustive

There are 57 affine true-lag levels before restricting to [−4,4].
A level is an integer or an integer plus or minus one center
endpoint. At fixed X a positive R can change the block only by
passing a distance |t−X|. Equality keeps the prior block. The
order of distances can change with X only at the level itself,
at a midpoint of two levels, or through 2 at a level shifted
by ±2. Include the two walls of X. After removing levels that
cannot enter [−2,2], there are 189 affine levels of **twice X**.

Project their pairwise equalities, all true-lag order changes,
the stationary cycle tests and the domain walls onto the
triangle −2 ≤ A₀ ≤ B₀ ≤ 2. Normalize the integer coefficients
and discard equations that miss the triangle. The 155 lines
that solve for B₀, their intersections and the vertical cuts
give 137 values of A₀ including the walls. For each contact
and intervening midpoint in A₀ use every permitted B₀ contact
and intervening midpoint. The same lifting step on X gives
each contact and gap up to, but excluding, +2. Integer scaling
retains ties exactly. At R = 0 use the exact point. For positive
R use the right endpoint of every piece (r₁,r₂], up through 2.

Between cuts all signs and weak orders used above are fixed.
At a tie the lower-dimensional piece is included in its own
right. This establishes completeness of the joint outcomes.
There are 24,873 center reports, 4,383,024 triples with X
and 85,019,380 reports after lifting R. These are representatives
of decisions, with no sampling or probability interpretation.

For checking all blocks, the 24,873 center reports reduce to
217 distinct sequences of truth sets and 1,295 distinct truth
sets. Each sequence fixes the ranks of all levels, including
coincidences, walls and levels beyond the walls. The checks
verify this in both directions. To see why the production
and compact tests can be checked on these same sequences,
observe that every interval end in the elimination, after a
wrap or period shift, is an integer or an integer plus or minus
A₀ or B₀ in the scaled units. Every such end in [−4,4] is a
cut. The comparisons with a or b before forming intervals are
against integers. The compact tests also compare these same
levels, for instance P+Q < 3w compares P with 3w−Q. For these
tests a rank outside the walls has a fixed relation to the
relevant interior value. Terms that cannot meet the unfolded
domain have no effect. Thus the block tests depend on ranks,
even when the ordering of distances from X varies within one
sequence. Check every block with tⱼ−tᵢ₊₁ < 4, a superset of
the blocks needed for the allowed X. Return to the full lift
to count joint outcomes.

## Controls and certificates

The 500 [joint outcomes](cases.tsv) include 74 with E = U = A,
201 with E strictly smaller than U = A, 20 with E = U strictly
smaller than A and 205 with both inclusions strict. The first
example of each kind per geometry and choice is in
[differences.csv](differences.csv). U and A differ somewhere in
4, 5, 4 and 4 geometries respectively for none, lower, two and
all counts. These are **17 distinct geometry and choice pairs**.
Every other pair has identical U and A throughout the domain.

When every available map is included, these are all the strict
changes in the least sufficient count from U to A.

| Measurement | Changes |
|---|---|
| Positions, hidden horizontal | 4 → fail |
| Positions, known horizontal | 0 → 1, 0 → 2, 1 → 2, 2 → fail, 4 → fail |
| Combined, either | 0 → 1, 1 → 4, 2 → 4, 2 → fail, 4 → fail |

Each of the 40 possible geometry sets is certified in 88 scopes,
using the eleven map selections, two problems, two measurements
and two horizontal cases. For each [group](groups.csv) check a
matching of disjoint comparisons and a cover of the same size.
Every disjoint set needs a different cover vertex for each edge,
proving the maximum. Check the eligible and surviving identities,
map counts, orientations and missing links. There are 961 groups
with a match, 2,239 separated and 320 without a signed link.
No surviving comparison has two orders. With all four counts,
the largest numbers of matches in the three rows above are 36,
16 and 3, with disjoint maxima 30, 10 and 3 respectively.

The archive has 13 tables with 44,371 data rows.

| Table | Rows | Contents |
|---|---:|---|
| [geometry](geometry.csv) | 7 | Drawings, orders, horizontal access and links |
| [circulation](circulation.csv) | 6 | Exact signed changes by product and order |
| [controls](controls.csv) | 3,260 | Earlier rows at this spacing |
| [segments](segments.csv) | 6,076 | 28 choices per [center representative](centers.tsv) |
| [onsets](onsets.csv) | 9,100 | Infima and attainment at 325 center and offset reports |
| [ranges](ranges.csv) | 10,332 | Matching ℓ bands for 369 center and radius reports |
| [results](results.csv) | 6,000 | Three modes and four choices per joint outcome |
| [examples](examples.csv) | 708 | Same fields for 59 additional worked reports |
| [minimum](minimum.csv) | 1,677 | Least costs for all 559 reports |
| [witnesses](witnesses.csv) | 3,351 | Actual phases, jumps, shifts and marks |
| [groups](groups.csv) | 3,520 | Eligible counts, matching and cover certificates |
| [differences](differences.csv) | 28 | First profile for each distinction, blank if absent |
| [transitions](transitions.csv) | 306 | All U to A cost transitions by scope and first profile |

In the onset table both fields are empty for an impossible match.
In the witnesses table `lag` is the larger absolute wrapped lag
for rereading earlier records. Use `lag_a` and `lag_b` with the
report's ℓ and η to test the calibration. The archive tests check
all 23,804 uses of the 3,351 witnesses. Of them 454 constructions
with 548 uses have different true lags. The tests recalculate
absolute nearest marks, both directions, and substitute all
16 values of each side's joint assignment with the earlier
numerical allowances into both drawings' circulation formulas.

The controls include 288 [R423](../r423/REPLAY.md) rows, 2,260
[R424](../r424/REPLAY.md) rows and 712 [R425](../r425/REPLAY.md)
rows, including choices before reading the offset. Preserve the
24 impossible signed requests at bound zero. The builder checks
476 earlier band rows as well. The extended checks compare whole
blocks, prior sign and bound controls, radius infima and equality,
constructions at first admission and all displayed answers.
See the [recorded checks](resources.txt) for inventories and costs.

## Clean replay

Before new science, verify 34,445 entries and 29 interruption
hashes and reproduce [R425](../r425/REPLAY.md#clean-replay).
For R426 use a fresh disk export. Run the following phases
separately, sequentially, from its root. The [driver](replay.sh)
uses the [shared setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON if needed. Keep one
numerical thread, 1,536 MiB address space and 420 s per command
and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep raw logs local.

    timeout 420 bash docs/physics-first/r426/replay.sh maps
    timeout 420 bash docs/physics-first/r426/replay.sh traces
    timeout 420 bash docs/physics-first/r426/replay.sh comparisons
    timeout 420 bash docs/physics-first/r426/replay.sh response
    timeout 420 bash docs/physics-first/r426/replay.sh rounding
    timeout 420 bash docs/physics-first/r426/replay.sh recording
    timeout 420 bash docs/physics-first/r426/replay.sh starts
    timeout 420 bash docs/physics-first/r426/replay.sh intervals
    timeout 420 bash docs/physics-first/r426/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r426/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r426/replay.sh lag_arc

Each phase verifies 34,445 earlier entries, the 29 R374
interruption hashes, 1,189 current inputs and 32 result hashes
before and after. Require 2,102 prerequisite tests, all 448
earlier products, the 13 R375 and R376 direct tables and the
R405 optimization audit. The final phase adds 13 tables and
[one figure](lag_arc.png) for 462 products. It repeats the 2,102
tests and adds 54, giving 2,156. The 2,056, 46 and 54 tests run
in separate processes to release cached archives between suites.

Run the extended checks individually under the same limits with
the numerical interpreter. The checks and reader need only the
standard library.

    timeout 420 python -BS -m tests.check_ring_lag_arc cells
    timeout 420 python -BS -m tests.check_ring_lag_arc radii
    timeout 420 python -BS -m tests.check_ring_lag_arc marks
    timeout 420 python -BS -m tests.check_ring_lag_arc reader

Stop at this comparison of finite calibration at δ = 0.8 µm.
No new samples, flow evolution, simulated noise, instrument
qualification or historical allocation enter the calculation.

[Water interpretation](../RING_LAG_ARC.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
