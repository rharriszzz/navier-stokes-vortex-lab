# Comparing records that include the sign of the phase difference

[Report](../RING_LAG_SIGN.md) · [Figure](lag_sign.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Recorded checks](resources.txt)

## Fixed comparison

On each of the ten 9 mm maps, compare two explanations for a
single record. Keep the placements, widths, point repeats, both
origins, 0.500 mm pitch and correction, five positions per outline,
traversals, support, decisions and numerical allowances fixed.
The [input calculation](../../../physics_first/ring_lag_sign_inputs.py)
checks 1,130 bound inputs and rebuilds all nine [R423 tables](../r423/REPLAY.md),
5,172 data rows. It compares every field against the archive.

Keep the [two problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate. A comparison always uses the same map on both sides.

- The **pairs** problem compares 146 incompatible and 1,023
  accurate pairs of drawings. There are 14,925 comparisons with
  two relative orders each. Reversing a pair exchanges starts
  and ends and negates all four movements and both signed changes
  in circulation together. The references stay fixed. Exclude
  1,831 other pairs.
- The **identified original** problem keeps drawing 0 first.
  There are 1,380 comparisons between 100 misses and 138 moved
  passes. Exclude two open readings and ten unchanged originals.

This gives 31,230 [orders](../r405/orders.csv). Check positions
alone and also require both signed changes in circulation for the
combined comparison. Use the same 377 pair and 49 original links,
[common assignments](../r397/REPLAY.md), [products and residuals](../r398/REPLAY.md).
Report an absent link separately from a link ruled out by the marks.

## What the record contains

Use µm, g = 0, reuse and one stationary grid per explanation.
Each ruler assigns the same index whenever a coordinate is reused.
Round to the nearest index, taking the higher on a tie. Write δ
for the spacing, p for the facing vertical phase and q for the far
vertical phase. Use these definitions throughout.

    0 < δ ≤ 1,    h = δ/2,    m(y,p) = floor((y − p)/δ + ½)
    −h ≤ a ≤ s ≤ b ≤ h
    λ = ((q − p + h) modulo δ) − h,    |λ| ≤ ν ≤ h.

The facing and far sides share a horizontal phase x. If known,
it also agrees across the two explanations. The centers are at
−s from their respective local zeros. Calibration gives the same
closed interval [a,b] for both explanations. Each can choose its
own s inside the interval. Setting a = b specifies an exact shift.
Shifts −h and h are distinct. A half-step **lag** has just one
representative, −h.

For **hidden** λ, each explanation can choose any admitted λ.
For **negative**, **zero** or **positive** λ, both explanations
must give that answer. Magnitudes can differ. For **reported** λ
sign, take the union of those three sets of matches. The same
order can have both a negative and a positive construction.
Count each order once. Two explanations of opposite signs
cannot establish membership in that union.

Keep four signed movements, horizontal then vertical on the
facing side followed by the same on the far side. Keep both
starting heights. A facing height y gives m(y,p) − m(−s,p).
Use q on the far side. On each side count the steps between
successive marks at −1−s, −s and 1−s. Choose which of the four
counts to save before reading the marks.

| Choice | Counts | Saved fields |
|---|---:|---|
| `none` | 0 | Neither reference |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower then upper on each side, facing first |

## Reader

Run from the repository root with Python 3.12 or later. The
[reader](../../../physics_first/ring_lag_sign_query.py) uses the
standard library. Enter lengths in µm as exact decimals or fractions.
Use an equals sign with negative fractions. The defaults are pairs,
positions, hidden x, two counts and a reported sign.

With all three lengths a, b and ν, compare every choice and sign.
Each entry gives different comparisons and the maximum number
sharing no record. Here every matching comparison has exactly
one matching order. The least count is for the indicated answer.
Use the `reported` row for a choice that must work for all signs.

    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.001 --b .001 --lag-bound .001 --compare
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.001 --b .001 --lag-bound .2 --horizontal known --compare
    python -BS -m physics_first.ring_lag_sign_query --increment .7 --a .2 --b .25 --lag-bound .001 --compare

With no lengths beyond δ, get exact conditions for the number
of conflicts. With ν alone, get the maximal closed intervals that
give zero conflicts. The entire report must fit inside a single
interval. Omitting one of a, b and ν gives every open piece and
every contact as that parameter varies. Braces enclose a singleton.

    python -BS -m physics_first.ring_lag_sign_query --increment .8 --counts none --lag-sign negative
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --lag-bound .2 --horizontal known
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --lag-bound .2 --counts all --measurement combined
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.001 --b .001 --measurement combined
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --b .2 --lag-bound .001 --lag-sign positive
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.2 --lag-bound .001 --lag-sign hidden

For one choice, ask for a specific shift or interval, map and
width in mm, order or number of examples. Signed changes are
rounded for display. Use the [rational values](circulation.csv)
for substitution. The last command illustrates a missing link.

    python -BS -m physics_first.ring_lag_sign_query --increment .8 --exact=-3/10 --lag-bound .001 --counts all --limit 0
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.001 --b .001 --lag-bound .201 --counts all --measurement combined --map narrow 0 --order 13285
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.4 --b .4 --lag-bound .4 --problem original
    python -BS -m physics_first.ring_lag_sign_query --increment .8 --a=-.4 --b .4 --lag-bound .4 --measurement combined --map upper .5

## Exact conditions

The [movement test](../r419/REPLAY.md#which-orders-can-match) leaves
seven geometries with 66 pair orders and no identified originals.
Each needs a 1 µm and a 2 µm movement to have the same step count.
For δ ≤ ⅔, ceil(1/δ) < floor(2/δ) separates them. At δ = 1 their
counts are 1 and 2. With λ = 0 a common shift changes the two
starts equally, so [R416](../RING_BASELINE.md) excludes every
match. This covers ν = 0, when a nonzero answer is impossible.
An exact s = 0 gives the [R419 starting heights](../RING_LAG.md),
which also exclude every match.

Now take **⅔ < δ < 1**, **0 < ν ≤ h**. The following tests are
necessary and sufficient for **at least one conflict** across
the ten maps. Read each row left to right. The first false entry
gives the [least count](minimum.csv). If all four entries hold,
even saving every count fails. In the table, ∧ means “and” and ∨
means “or”. A star applies the predicate to [−b,−a], leaving the
sign of λ unchanged. All comparisons are strict.

    w = 1 − δ,    c = h − w,    t = δ − 2w = 2c
    D = (a < −w) ∨ (b > w)
    Z = a < 0 < b
    V = ν > w
    J = (a < 0) ∨ (b > 0)
    G = (a < 0) ∨ (b > w)
    K = Z ∨ (a < w < b) ∨ (b > 2w) ∨ (a < −w ∧ b > −t)
    B = K ∨ K★
    N = (b > w) ∨ (a < 0 ∧ ν − a > w)
    P = (a < 0 ∧ b + ν > −w) ∨ (D ∧ V) ∨ (b > w ∧ b + ν > δ − w)

| Sign of λ | Comparison | None | Lower facing | Two | All four |
|---|---|---|---|---|---|
| Hidden | Positions, either x | J | G★ | D ∨ Z | B |
| Hidden | Combined, either x | G | D ∨ Z | D ∨ Z | K |
| Reported | Positions, hidden x | J | G★ | D ∨ Z | B |
| Reported | Positions, known x | J | G★ | D ∨ (V ∧ Z) | V ∧ B |
| Reported | Combined, either x | G | D ∨ Z | D ∨ (V ∧ Z) | V ∧ K |
| Negative | Positions, hidden x | J | D ∨ (b > 0 ∧ (a < t ∨ b + ν > w)) | D ∨ Z | B |
| Negative | Positions, known x | N ∨ N★ | D ∨ N★ | D ∨ (V ∧ Z) | V ∧ B |
| Negative | Combined, either x | N | D ∨ (V ∧ Z) | D ∨ (V ∧ Z) | V ∧ K |
| Zero | Any | Never | Never | Never | Never |
| Positive | Positions, either x | P ∨ P★ | P★ | V ∧ (D ∨ Z) | V ∧ B |
| Positive | Combined, either x | P | Z ∨ (V ∧ D) | V ∧ (D ∨ Z) | V ∧ K |

For the exact **number** of conflicts, use the [140 conditions](rules.csv),
one per geometry, choice and sign selection. Apply “and” before
“or”. Count the [orders](geometry.csv) of each passing geometry
once, even if several clauses hold.

| Geometry | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, hidden x | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, known x | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either x | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

Geometries 481 and 1577 need different horizontal cells, AB and AC
respectively. For a particular map restrict the orders first.
Union over the eligible geometries gives the table above.
The [independent tests](../../../tests/test_ring_lag_sign_archive.py)
check both tables against every attainable set of cycle decisions.

## Exactly when the sign helps

For a choice that must work with **any reported sign**, the first
two columns of tests are unchanged. So are all columns for positions
alone with hidden x. With known x or the combined measurement,
nothing changes in these tests if ν > w. At **0 < ν ≤ w** the
two-count test reduces to D, and four counts always suffice.
This yields the [decision table](../RING_LAG_SIGN.md#when-to-save-two-counts-and-when-to-save-four).

Thus if the hidden minimum already exists, it stays the same.
Indeed the only new two-count successes have Z and no D, hence
both K and B hold, so even four counts failed before. When the
hidden minimum is absent, the sign resolves that failure exactly
for known x or the combined measurement and ν ≤ w. Choose two for
a crossing of zero inside [−w,w] and four otherwise. The widest
separating interval in these cases grows from w to 2w for two
counts and from w to δ for four. At larger ν use the [R423 ranges](../r423/REPLAY.md#intervals-with-no-conflicts)
for the reported sign as well.

A **specified** answer can change the minimum even on a report
that already allowed separation. For positive λ with ν ≤ w, two
counts always suffice, including with hidden x. For negative λ
and [−e,e] with e > 0 and e + ν ≤ w, N and N★ are false. No
counts are needed with known x or the combined measurement, while
positions alone with hidden x still fail with all four. For zero
no counts are needed. At ν = 0 the reader labels negative and
positive requests impossible.

For a = b = s, the hidden four-count position condition B is
w < |s| < t. The combined condition K is −t < s < −w or s > 2w.
For the reported sign retain B with hidden x and multiply B or K
by the condition ν > w in the other two cases. At δ = 0.8 and
ν = 0.001 the following counts use all four gaps. Both exact
half shifts separate the groups. The report immediately inside
either half step behaves differently from the singleton.

| Report for s | Hidden sign, positions x hidden / known | Hidden sign, combined | Reported sign, positions x hidden / known | Reported sign, combined |
|---|---|---:|---|---:|
| [−0.001, 0.001] | 36 / 16 | 3 | 20 / 0 | 0 |
| [−0.002, 0] or [0, 0.002] | 0 / 0 | 0 | 0 / 0 | 0 |
| [−0.201, −0.199] or [0.199, 0.201] | 36 / 16 | 3 | 20 / 0 | 0 |
| Exact −0.3 or [−0.4, −0.399] | 20 / 10 | 3 | 10 / 0 | 0 |
| Exact +0.3 or [0.399, 0.4] | 16 / 6 | 0 | 10 / 0 | 0 |
| Exact −0.4 or +0.4 | 0 / 0 | 0 | 0 / 0 | 0 |

For **any** selection, [compute maximal separating ranges](../../../physics_first/ring_lag_sign_regions.py)
by starting with [−h,h]. Substitute δ and ν in each conjunction
of the active rules. A surviving clause requires a < L and b > R
using the tightest bounds, with a missing bound automatic.
Intersect the current ranges separately with s ≥ L and s ≤ R,
keeping every nonempty result including singletons. Remove only
contained ranges. Never combine overlapping ranges. The complement
of each clause requires the **whole** report to fit on one side.
This proves the procedure by induction over the clauses.

## Why the second count works through the cutoff

Here is a direct argument for the central result. Suppose
−w ≤ a ≤ b ≤ w and ν ≤ w. The [hidden comparison](../r423/REPLAY.md#exact-conditions)
already rules out 22, 1893 and 2205 with two counts. Known x
also rules out 481 and 1577. Only 1425 has signed links.

Represent unshifted phases in (−h,h]. The [three cells](../r422/REPLAY.md#why-the-minimum-is-two-counts)
encode the lower and upper gap answers in that order.

| Cell | Phase | Counts |
|---|---|---|
| B | (−h,−c] | 1, 2 |
| A | (−c,c] | 1, 1 |
| C | (c,h] | 2, 1 |

A facing phase p gives the reference cell containing p + s − nδ,
where the jump n = m(0,p) − m(−s,p) is added to both unshifted
heights. Use q for the far side. Each jump is −1, 0 or 1.

For 1425 the five [vertical patterns](../r419/patterns.csv) in
order p₁ q₁ p₂ q₂ are AABA, AABB, ABBA, ABBB and ACBC. The first
facing start is one step lower. The two unshifted far starts
agree. Since p₁ is in A, p₁+s₁ stays in (−h,h]. Its jump is
zero. Matching starts forces the second facing jump to be −1,
so p₂+s₂ ≤ −h and s₂ < 0. Adding δ puts that phase strictly
above c because p₂ > −h and s₂ ≥ −w. It is in C. Agreement on
the **lower facing** count now requires p₁+s₁ > c and s₁ > 0.

The two far jumps have to agree. Opposite shifts force both to be
zero. Thus q₂+s₂ > −h ≥ p₂+s₂, so q₂ > p₂. Consider both signs.

- **Negative.** This positive raw difference must wrap, giving
  q₂−p₂ ≥ δ−w = h+c. Hence q₂ > c. Only ACBC remains. Now
  0 < q₁−p₁ < h+c because q₁ > c ≥ p₁ > −c. It cannot give a
  negative lag of magnitude at most w.
- **Positive.** We need q₁ > p₁. A wrapped positive lag would
  require q₁−p₁ ≤ −h−c, impossible since q₁ > −h and p₁ ≤ c.
  Thus q₁+s₁ > c and the first upper far count is one. On the
  second side 0 < q₂−p₂ ≤ w, so q₂+s₂ ≤ −h+w = −c. The second
  upper far count is two. The **upper far** reading distinguishes
  the records even at equality.

The zero answer was excluded above. For 177, exchange the sides
and negate both phases and the shift. This sends its five patterns
to those of 1425, preserves λ, swaps the two selected counts
and reflects the report. To justify reflection at a tie, first
move both phases of each explanation the same sufficiently small
amount downward within their source and shifted cells. Each cell
includes its upper endpoint and excludes its lower endpoint.
This preserves all readings and the phase difference and puts
the phases in the interiors. The reflection now avoids every tie.

## Examples at arbitrarily small widths

Let a < 0 < b and ν > 0. Use 0 < 8ε ≤ min(w,c,ν,−a,b). Each
tuple below is (x,p,q,s). Phases are understood modulo δ. The
[absolute mark tests](../../../tests/test_ring_lag_sign_archive.py)
read these families in both drawing directions.

**Saving only the lower facing count.** For 1425 take

    (0, c−3ε, c−ε, 4ε)    and    (0, h+2ε, h+6ε, −4ε).

Both lags are positive, 2ε and 4ε. The gap vectors are (2,1,2,1)
and (2,1,1,2). The starts, movements and lower facing count agree.
This works for all three linked orders with known x.

**Hidden horizontal alignment.** For 1577 take

    (0, c−ε, c−3ε, 4ε)    and    (c+ε, h+ε, h−ε, −2ε).

Both lags equal −2ε. All four counts agree at (2,1,2,1). Replacing
(x,p,q,s) by (−x,−q,−p,−s) gives 481 with counts (1,2,1,2).
The allowed shifts include both reflected values. Each geometry
has ten orders. These are the twenty remaining position matches
when the report stays in [−w,w] and ν ≤ w.

**Beyond the cutoff.** For ν > w now use
0 < 8ε ≤ min(w,c,ν−w,−a,b). For 1425 the following two rows
give the same starts, movements and four counts within each row.

| Sign | First (x,p,q,s) | Second (x,p,q,s) | Lags | Counts |
|---|---|---|---|---|
| Negative | (0,c−ε,c−3ε,2ε) | (0,h+ε,c−ε,−2ε) | −2ε, −w−2ε | 2,1,1,1 |
| Positive | (0,c−ε,h+ε,2ε) | (0,h+ε,ε−c,−2ε) | w+2ε, w | 2,1,1,2 |

Reflection as above gives 177. The constructions work for every
strict crossing, however narrow or asymmetric. This proves
sharpness at ν = w without a limiting match at that endpoint.

## Narrow examples

Use Narrow at width 0 mm, order 13285 in geometry 1425, horizontal
phase zero, δ = 0.8 and [a,b] = [−0.001,0.001]. In each row
the incompatible pair 15 → 23 uses s₁ = 0.0005 and the accurate
pair 0 → 23 uses s₂ = −0.0005. All start at (−1,0). Each ID
links the [saved construction](witnesses.csv) to its [report](examples.csv).

| ID | ν | p₁, q₁ | p₂, q₂ | λ₁, λ₂ | Four counts, first / second |
|---|---:|---|---|---|---|
| 7328 | 0.001 | 0.19975, 0.20025 | 0.40025, 0.39975 | +0.0005, −0.0005 | 2121 / 2121 |
| 7337 | 0.001 | 0.199625, 0.199875 | 0.40025, 0.40075 | +0.00025, +0.0005 | 2121 / 2112 |
| 8297 | 0.201 | 0.19975, 0.09925 | 0.40025, 0.19975 | −0.1005, −0.2005 | 2111 / 2111 |
| 8313 | 0.201 | 0.19975, 0.40025 | 0.40025, 0.60025 | +0.2005, +0.2 | 2112 / 2112 |

Read one count per digit in the order lower facing, upper facing,
lower far, upper far. The movements are (0,2,0,−2) in row 7328
and (0,2,0,−1) in the other three. The sign rules out 7328.
The upper far count rules out 7337. Both 8297 and 8313 survive
all four counts and give the **same comparison**.

At ν = h = 0.4 also try (p₁,q₁) = (0.19975,0.59975) and
(p₂,q₂) = (0.40025,0.00025) with these shifts. The raw
differences are +0.4 and −0.4. Both give **λ = −0.4**, starts
(−1,0), movements (0,2,0,−1) and counts (2,1,1,1). An exact
half step belongs to the negative answer only.

All these examples can use [link 76, product 1/1](circulation.csv).
The common signed changes are about −0.000636770025 mm²/s facing
and −0.000210223401 mm²/s far. Widths 0, 0.1875 and 0.5 mm give
orders 13285, 16435 and 19375 with links 76, 76 and 69. For
both products 1/1 and 1/2 at each width, the tests substitute
the same numerical assignments including residuals into the
original readings and check every allowance.

## Eliminating the vertical phases

The [constructor](../../../physics_first/ring_lag_sign.py) handles
the general interval with all signs. For one explanation take
source cells (i,j] and (k,l] and lift the target cells by their
integer jumps times δ, giving (u,v] and (g′,t′]. For each wrap
r in {−δ,0,δ} impose

    i < p ≤ j,    k < q ≤ l,    u < p+s ≤ v,    g′ < q+s ≤ t′
    q − p = r + λ,    −h ≤ λ < h.

For hidden, negative, zero and positive respectively intersect
the half-open lag domain with [−ν,ν], [−ν,0), {0}, (0,ν].
Discard an empty band. Call L and H the lower and upper limits of
the resulting band for **q−p**, including the translation by r.

At fixed s intersect each source with its target minus s. Call
the resulting intervals (P₀,P₁] and (Q₀,Q₁]. Both lengths must
be positive. The possible differences fill the **open** interval
(Q₀−P₁,Q₁−P₀). Meeting the band requires Q₀−P₁ < H and
Q₁−P₀ > L. These conditions are sufficient even for an open
end or the singleton L = H. Expanding both lengths and the two
difference bounds gives

    max(k−j,g′−v) < H,    min(l−i,t′−u) > L
    lo = max(u−j, g′−l, g′−j−H, u−l+L)
    hi = min(v−i, t′−k, v−k+H, t′−i−L)
    lo < s < hi.

In particular the third upper bound uses **+H** and the fourth
uses **−L**. Keep nonempty shift intervals meeting [−h,h].
Match the two jumps to the required starting height differences
and compare only the chosen counts. For a common answer join
the two explanations **before** taking a union over signs. The
remaining joint conditions are

    b > max(lo₁,lo₂)    and    a < min(hi₁,hi₂).

The two shifts can differ. Their feasible intervals need not
overlap. Discard a branch only if another allows a weakly lower
threshold for b and a weakly higher one for a. For each accepted
explanation use the midpoint between max(a,lo) and min(b,hi).
This covers admitted singletons, including either half shift.
Recompute the phase intervals and take the midpoint of the
admitted differences, then of the interval for p at that
difference. Recover q and reduce phases modulo δ. The [checks](../../../physics_first/ring_lag_sign_check.py)
reconstruct the marks from the saved values.

## Independent proof over all four parameters

The [second calculation](../../../tests/ring_lag_sign_cycles.py)
builds difference constraints from absolute marks. It uses no
production placement, sign rule or endpoint test to decide a
match.

1. Start from each of 27 grids per explanation and the seven
   geometries. The 39 vertical movement matches have 207
   combinations with horizontal cells included. Try four jumps
   in {−1,0,1}. Check starts and independently both ends. The
   208 possible assignments have nine choices of target cells
   per explanation, giving 16,848 joint candidates before
   checking the lag or comparing counts.
2. In units of h put X = w/h, z = ν/h, U = a/h and V′ = b/h.
   The domain has 0 < X < 1, 0 ≤ z ≤ 1, −1 ≤ U ≤ V′ ≤ 1.
   For each of 504 local combinations of source, jumps and
   target and each of the four basic sign selections, use
   potentials 0, −s, p, q in these units. Bound p and q by
   their sources, p+s and q+s by their targets lifted by
   twice the jumps, and −s by [−V′,−U]. For each integer
   wrap j in {−1,0,1}, constrain q−p−2j to [−z,z], [−z,0),
   {0} or (0,z] and always require q−p−2j < 1.
3. An edge i → j bounds the potential at j minus that at i.
   Sum weights around all 20 directed simple cycles, trying
   every parallel edge. Each sum must be nonnegative, strictly
   positive if any edge is strict. This also suffices. Tighten
   all strict edges by the same small positive amount. There
   are finitely many simple cycles, so all sums can be kept
   nonnegative. Shortest paths from an added source give
   feasible potentials. Translate them to make the origin zero.
4. The only condition involving both U and V′ is the domain
   constraint V′ − U ≥ 0. After removing it, automatic tests
   and impossible branches, exactly 50 strict affine tests
   remain. The tests check equality of this set, including
   strictness, with the [R423 forms](../../../tests/ring_intervals_cycles.py)
   **before** reusing its partition. The common list of thresholds
   for U and V′, including −1, 0 and 1, has 29 levels affine in
   X and z. Project their crossings and the endpoint-independent
   conditions onto X,z. Include z = 0 and z = 1. Project the
   resulting 54 lines for z and X-only tests onto X to obtain
   29 internal cuts.
5. Lift back in order X, z and the two endpoints, using each
   contact and a midpoint in each open piece. The order of the
   levels is fixed between crossings. Take ordered pairs U ≤ V′
   from the same list. Two endpoints inside one open piece have
   the same truth values as the common midpoint because no other
   mixed test remains. This retains the diagonal, every contact
   and every included box face. The 1,361 spacing and allowance
   pairs give 877,113 lifted tuples with 3,598 distinct truth
   sets of the cycle tests.
6. For each sign intersect constraints within a wrap and take
   the union over wraps. Intersect the two explanations before
   combining answers. Of 16,848 candidates, 1,412 work somewhere
   with hidden sign, 886 for negative, none for zero and 708 for
   positive. The latter sets can overlap. Now require the chosen
   reference counts. The [archive tests](../../../tests/test_ring_lag_sign_archive.py)
   verify the rules, nesting, reported union and hidden controls
   on the whole partition.

The 17 earlier strict tests leave 14 of the 210 earlier profiles
with more than one possible outcome when distinguishing named
signs. Adding **ν−a > w**, **b+ν > w**, **ν > a** and **b > −ν**
suffices. All 21 comparisons and the ν > 0 gate occur among the
50 cycle tests. The inactive case uses the empty set. The resulting
302 [profiles](profiles.csv) give 60 distinct joint outcomes across
all choices and signs and 16 different sets of matching geometries.
The eight spacings used for short rational representatives merely
select examples. The cycle partition establishes coverage.

The [detailed checks](../../../tests/check_ring_lag_sign.py) compare
all 140 constructive decisions at each lifted tuple with the cycle
test. All 122,795,820 agree, including 54,129,945 positive decisions.
At the 3,598 truth sets they also call the public constructor
503,720 times and read all 182,956 positive constructions from
absolute coordinates in both directions. They check the phase
difference, common sign, horizontal alignment, shift, starts,
movements and selected counts.

## Controls and certificates

The [controls](controls.csv) recover 840 R423 results and 180
examples including the deterministic hidden constructions. The
other 900 controls use R421 with both starting heights and no
counts or four counts. For the 180 hidden center sign rows use
[−ρ,ρ]. The remaining 720 rows check the center direction.

For a specified negative center direction take the union over
closed intervals contained in [−ρ,0). Use (0,ρ] for positive and
[0,0] for zero. For a reported direction take the union over the
three separate answers. For ρ > 0 the negative case can first
use [−ρ,0]. Each feasible shift interval is **open** before
intersection with the report, so any use of zero can be moved
slightly below zero. The constructor checks both actual shifts
are strictly negative and retests the closed subinterval spanned
by them. The positive case is symmetric. At ρ = 0 there is no
match. These unions recover the earlier decisions. A report
ending at zero still admits zero and conveys different information
from a strict sign.

The ten CSV files have **21,008 data rows**.

| Table | Rows | Contents |
|---|---:|---|
| [Geometry](geometry.csv) | 7 | Drawing combinations, orders and signed links |
| [Circulation](circulation.csv) | 6 | Two products per linked order |
| [Rules](rules.csv) | 140 | One condition per geometry, choice and sign selection |
| [Profiles](profiles.csv) | 302 | Attainable combinations of strict tests and representatives |
| [Results](results.csv) | 6,040 | Twenty decisions per profile with counts and witness IDs |
| [Examples](examples.csv) | 1,360 | Twenty decisions for each of 68 named reports |
| [Minimum](minimum.csv) | 1,110 | Three measurement cases at each profile and named report |
| [Witnesses](witnesses.csv) | 8,715 | Constructions used 21,801 times, in geometry order in the results |
| [Groups](groups.csv) | 1,408 | Orders, comparisons, disjoint matches and covers |
| [Controls](controls.csv) | 1,920 | Rows recovered from R423 and R421 |

The group table uses the 16 geometry sets, ten maps plus the
total, both problems, both measurements and both horizontal
cases. Of these selections, 369 have matches, 911 are separated
and 128 have no signed link on Upper. The rows recover the earlier
R423 subset and the whole R421 group table. For each group the
`matching` column lists orders sharing neither record. The two
cover columns name records meeting every matching possibility.
A cover with as many records as the listed disjoint orders proves
that no larger disjoint set exists. Tests check each edge,
matching and cover directly.

The [reader check](../../../tests/check_ring_lag_sign.py) covers
all 1,408 group selections and 1,360 examples, 1,208 comparison
tables, 24,249 symmetric points with 1,500 distinct R421 checks,
18,104 slices at 286,088 points and 16 impossible requests.
It checks 456,540 printed conditions and 215,880 decisions from
maximal closed ranges.

## Clean replay

First reproduce [R423](../r423/REPLAY.md#clean-replay) before
new science. For R424 use a fresh disk export. Run each phase
separately from its root. Set WATER_PYTHON, WATER_SCIPY_PATH
and WATER_PLOT_PYTHON if needed in the [shared setup](../r387/phases.sh).
The [driver](replay.sh) uses one numerical thread, 1,536 MiB
address space and 420 s per command. Apply the same time limit
to each phase. On daisy the [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r424/replay.sh maps
    timeout 420 bash docs/physics-first/r424/replay.sh traces
    timeout 420 bash docs/physics-first/r424/replay.sh comparisons
    timeout 420 bash docs/physics-first/r424/replay.sh response
    timeout 420 bash docs/physics-first/r424/replay.sh rounding
    timeout 420 bash docs/physics-first/r424/replay.sh recording
    timeout 420 bash docs/physics-first/r424/replay.sh starts
    timeout 420 bash docs/physics-first/r424/replay.sh intervals
    timeout 420 bash docs/physics-first/r424/replay.sh lag_sign

Verify 32,101 earlier entries, the 29 R374 interruption hashes,
1,130 inputs and 26 result hashes before and after every phase.
Require 2,008 prerequisite and 2,056 targeted tests. Recover
the 13 R375 and R376 direct tables and the R405 optimization
audit. The first eight phases reproduce 425 earlier products.
The last adds ten tables and [one figure](lag_sign.png), giving
436 in all.

Run the following two checks separately with the same thread,
address space and time limits using the numerical interpreter.

    timeout 420 python -BS -m tests.check_ring_lag_sign points
    timeout 420 python -BS -m tests.check_ring_lag_sign reader

[Recorded checks](resources.txt) · [Water interpretation](../RING_LAG_SIGN.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
