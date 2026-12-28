# Comparing closed intervals for the common center shift

[Report](../RING_INTERVALS.md) · [Figure](intervals.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Recorded checks](resources.txt)

## Fixed comparison

Use the ten 9 mm velocity maps, placements, widths, point repeats,
two origins, 0.500 mm pitch and correction, traversals, support,
decisions and allowances in the [plan](PLAN.md). The [input
calculation](../../../physics_first/ring_intervals_inputs.py)
reconstructs all nine [R422 tables](../r422/REPLAY.md), 5,289
data rows, after verifying the 1,104 bound inputs.

Keep the [two problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate. Both compare records on the **same map**.

- **Pairs.** The 146 incompatible pairs of drawings and 1,023
  accurate pairs give 14,925 comparisons. Try both relative
  orders. Reversing a pair exchanges start and end and negates
  the four movements and both signed changes in circulation
  together. The references stay fixed. Exclude 1,831 other pairs.
- **Identified original.** Keep drawing 0 first. Compare the
  100 misses and 138 moved passes, giving 1,380 comparisons.
  Exclude two open readings and ten unchanged originals.

These give 31,230 [order identities](../r405/orders.csv).
For position plus circulation, retain the 377 pair and 49
original signed links, the [shared numerical assignments](../r397/REPLAY.md),
[products and residuals](../r398/REPLAY.md). A map without a
signed link has no candidate for that test.

## What the record contains

Use µm, g = 0, reuse and one stationary grid per explanation.
Reuse means the same coordinate on a given ruler has the same
mark throughout. Round ties to the higher index. For spacing δ
and phase p, the mark at height y has index m(y,p).

    0 < δ ≤ 1,    h = δ/2,    m(y,p) = floor((y − p)/δ + ½)
    −h ≤ a ≤ s ≤ b ≤ h
    λ = ((q − p + h) modulo δ) − h,    |λ| ≤ ν ≤ h.

The vertical phases are p facing and q far. Both the sign and
magnitude of λ are hidden. The half-step lag has representative
−h. Horizontal alignment is common to both sides. If known, it
also agrees across explanations.

Both centers lie at −s relative to their local zeros. Calibration
reports the **same closed interval [a,b]** for either explanation.
Their values of s may differ. No additional sign is reported.
An exact shift has a = b. Shifts −h and h are distinct.

Save four signed movements, horizontal then vertical on the facing
side, followed by the same on the far side. Also save both starting
heights. A height y on the facing side reads m(y,p) − m(−s,p).
Use q on the far side. Count steps in the lower and upper 1 µm gaps
by successive differences of the indices at −1−s, −s and 1−s.
Choose what to keep before seeing any readings.

| Choice | Saved reference counts |
|---|---|
| `none` | No counts |
| `lower` | Lower facing |
| `two` | Lower facing and upper far |
| `all` | Lower then upper on each side, facing first |

The [constructor](../../../physics_first/ring_intervals.py)
uses only the chosen answers in the record comparison. It also
returns the hidden phases, shifts, lags and unused marks so the
[checks](../../../physics_first/ring_intervals_check.py) can
reconstruct both explanations.

## Reader

Run from the repository root with Python 3.12 or later. These
queries use the standard library and take exact decimal or
fractional lengths. Use an equals sign for a negative fraction.
With no endpoints or lag bound, the reader gives the exact
conditions at the requested spacing. The overall pairs query
also lists the closed ranges that distinguish the groups.

    python -BS -m physics_first.ring_intervals_query --increment .8 --counts all
    python -BS -m physics_first.ring_intervals_query --increment .7 --counts all --measurement combined

Give the two endpoints and ν for a specific reading. The default
keeps the lower facing and upper far counts. Use `--compare` to
compare all four choices. The counts report possible orders,
different comparisons and the maximum number with neither record
repeated. Use `--limit 0` to suppress examples.

    python -BS -m physics_first.ring_intervals_query --increment .8 --a=-.001 --b .001 --lag-bound .001 --compare
    python -BS -m physics_first.ring_intervals_query --increment .8 --a 0 --b .002 --lag-bound .001 --compare
    python -BS -m physics_first.ring_intervals_query --increment .8 --exact=-3/10 --lag-bound .001 --counts all --measurement combined --map narrow 0 --order 13285

Omit any one of a, b or ν to see every point and open interval
as that parameter varies. Braces enclose a single attained value.
The other options select the horizontal information, the separate
original problem, a map and averaging width in mm, or an order.
The last example has no signed link on the selected map.

    python -BS -m physics_first.ring_intervals_query --increment .8 --a=-.001 --lag-bound .001 --counts all
    python -BS -m physics_first.ring_intervals_query --increment .8 --b .2 --lag-bound .001 --horizontal known
    python -BS -m physics_first.ring_intervals_query --increment .8 --a=-.4 --b .4 --problem original
    python -BS -m physics_first.ring_intervals_query --increment .8 --a=-.4 --b .4 --lag-bound .4 --measurement combined --map upper .5

The [reader](../../../physics_first/ring_intervals_query.py)
reconciles constructed matches with the endpoint rules and
the disjoint certificates. Its signed decimal display rounds
only for readability. Use the [rational values](circulation.csv)
for substitution.

## Intervals with no conflicts

The [movement test](../r419/REPLAY.md#which-orders-can-match)
leaves seven geometries, 66 pair orders and no identified originals.
Each requires the same number of steps for a 1 µm and a 2 µm
movement. For δ ≤ ⅔ the first is at most ceil(1/δ) and the second
at least floor(2/δ), strictly larger. At δ = 1 they give 1 and 2.
For ν = 0 a common shift changes both starts equally and the
[R416 test](../RING_BASELINE.md) rules out every match.
An exact s = 0 restores the [R419 starts](../RING_LAG.md) and
also rules out every match.

Henceforth take **⅔ < δ < 1** and **0 < ν ≤ h**. Write

    w = 1 − δ,    c = h − w,    t = 2c = δ − 2w,    k = max(w,t).

Across the ten maps, for **either** horizontal case, there is
no conflict exactly when [a,b] fits inside **one** of the closed
ranges in the relevant entry. Discard a range if its left end
exceeds its right end. Keep a singleton. L and R here denote
the central ranges [−w,0] and [0,w].

| Counts | Positions alone | With both signed changes in circulation |
|---|---|---|
| None | [0,0] | R |
| Lower facing | L | L or R |
| Lower facing and upper far | L or R | L or R |
| All four | L or R or [−h,−k] or [k,h] | L or R or [−h,−t] or [w,min(h,2w)] |

**Keep overlapping ranges separate.** At δ = 0.7 the last entry
includes [−0.35,−0.1] and [−0.3,0]. Each rules out all signed
conflicts. Their union [−0.35,0] permits all three.

The largest possible width in the table is **w**. The negative
outer range in the last column has length h − t = 2w − h < w
when present. Its positive outer range has length at most w.
The position ranges fit within those bounds. Every width l with
0 < l ≤ w occurs both in a separating interval, e.g. [−l,0] with
two counts, and in a conflicting one, [−l/2,l/2] even with all
counts. A width larger than w guarantees a conflict even with all
counts and both signed changes. This statement concerns the full
set of maps. Individual maps and orders can have fewer conflicts.

With all counts and a = b = s, some **position** comparison agrees
exactly when w < |s| < t. The **combined** test admits a conflict
exactly when −t < s < −w or s > 2w. Thus for δ ≤ ¾ even an outer
exact shift distinguishes the groups, though a range straddling
+w can still leave a signed match. At δ = 0.8 the outer position
ranges each reduce to one half step. For δ > 0.8 both disappear.

## Exact conditions

The following table counts conflicts, including those that remain
when some other geometries are excluded. The [28 rules](rules.csv)
are expanded in the [source](../../../physics_first/ring_intervals_regions.py).
These are **strict** tests. A star replaces [a,b] by [−b,−a] in
the preceding predicate. The symbol ∧ means “and”, ∨ means “or”.
D below means the interval reaches outside [−w,w].

    D  = (a < −w) ∨ (b > w)
    Z  = a < 0 < b
    G  = (a < 0) ∨ (b > w)
    O  = (b > 2w) ∨ (a < −w ∧ b > −t)
    K  = O ∨ Z ∨ (a < w < b)
    V  = ν > w
    Q  = δ > 3w
    T  = (ν > 2w) ∧ (a < −2w ∨ b > 2w)
    J  = (D ∧ V) ∨ (b > w ∧ a − ν < w) ∨ (a < −w ∧ ν − a > δ − w)

| Geometry | Orders | None | Lower facing | Two | All four |
|---|---:|---|---|---|---|
| 22 | 10 | J | O★ ∧ V | O★ ∧ V ∧ Q | T |
| 177 and 481 | 6 + 10 | G★ | G★ | D ∨ Z | K★ |
| 1425 and 1577 | 10 + 10 | G | D ∨ Z | D ∨ Z | K |
| 1893 | 10 | J★ | D ∧ V | O ∧ V ∧ Q | T |
| 2205 | 10 | D | D | D | T |

Add each applicable row once for positions. If horizontal phase
is known, remove 481 and 1577. They need horizontal cell pairs
AB and AC respectively. The other five allow every horizontal
cell pair, including all three equal choices. For the combined
test only **three** orders in 1425 have signed links. Keep those
three exactly when its rule holds.

Taking the union for positions gives a < 0 or b > 0 for no counts,
G★ for the lower facing count, D ∨ Z for two and K ∨ K★ for four.
In particular T implies K or K★. For the combined test read the
1425 row alone. Negating these expressions gives the closed ranges
above. For example, on the nonnegative side, avoiding K requires
either b ≤ w or both a ≥ w and b ≤ 2w. Avoiding K★ as well requires
a ≥ t whenever b > w. If t ≤ h then 2w ≥ h, giving [k,h].

## Why four counts can still agree

Here is a direct proof of the four-count decision across all maps.
Represent the unshifted phases in (−h,h]. The [three mark
patterns](../r422/REPLAY.md#why-the-minimum-is-two-counts) are

| Cell | Phase | Lower and upper counts |
|---|---|---|
| B | (−h,−c] | 1, 2 |
| A | (−c,c] | 1, 1 |
| C | (c,h] | 2, 1 |

A phase p moves into the reference cell containing p + s − nδ,
where n = m(0,p) − m(−s,p) is the jump to add to both heights.
The jump is −1, 0 or 1. Four matching counts require the same
target cell on each side.

In [every movement pattern](../r419/patterns.csv) for 1425,
1577, 1893 and 2205, the facing phases start in A and B and the
first height is one step lower than the second. Write s₁, s₂
for the two shifts. The jumps must be (0,−1) or (1,0).

- With (0,−1) the second target phase is positive. A common C
  requires s₁ > 0 > s₂. A common A requires s₁ > −2c and s₂ < −w.
  Indeed p₁ ≤ c must end above −c and p₂ > −h must land at or
  below c after adding δ.
- With (1,0) the first target phase is nonpositive. A common B
  requires s₁ > w and s₂ < w. A common A requires s₁ > δ − 2c = 2w.

These are precisely the four alternatives in K. In the remaining
geometries 22, 177 and 481, the far phases start in A and C with
the first height one step higher. For jumps (0,1), a common B
requires s₁ < 0 < s₂ and a common A requires s₁ < 2c, s₂ > w.
For (−1,0), a common C requires s₁ < −w, s₂ > −w and a common A
requires s₁ < −2w. These give K★. This argument retains the
asymmetry of the ties.

**Constructions.** For 1425 choose horizontal phase zero and
the following unshifted vertical phases.

    (p₁,q₁) = (c − ε, c + ε)
    (p₂,q₂) = (−h + ε, h − ε).

Their signed lags are +2ε and −2ε. Choose 0 < 8ε ≤ min(w,c,ν)
and impose the extra bounds below. Each row gives the same
target on both sides of both records.

| Condition | s₁ | s₂ | Also bound 8ε by | Target |
|---|---|---|---|---|
| a < 0 < b | 2ε | −2ε | min(−a,b) | C |
| a < w < b | w + 2ε | w − 2ε | min(w−a,b−w) | B |
| b > 2w | b | b | b − 2w | A |
| a < −w and b > −t | r | a | min(−r,r+t,−w−a) | A |

For the last row choose r halfway between max(a,−t) and min(b,0).
This gives −t < r < 0 even if the two ends coincide. In the first
and last rows the jumps are (0,0) in the first explanation and
(−1,0) in the second. In the other two rows they are (1,1) and
(0,1). These correct both starting heights, and the movements
already match. For 177 use the reflected interval to choose the
example and replace (p,q,s) by (−q,−p,−s) on each record. All
phases used in this reflection avoid ties. Changing only the second
horizontal cell to C for 1577 or B for 481 gives the other two
geometries. The [independent tests](../../../tests/test_ring_intervals_archive.py)
read all four constructions and their reflections from absolute
marks on every applicable cycle truth set.

## Narrow examples

Use order 13285 at δ = 0.8, ν = 0.001 and horizontal phase zero.
The incompatible pair 15 → 23 has p₁ = 0.19975, q₁ = 0.20025.
The accurate pair 0 → 23 has p₂ = 0.40025, q₂ = 0.39975 modulo δ.
The lags are +0.0005 and −0.0005. All three [constructions](witnesses.csv)
give steps (0,2,0,−2). Each row shows identical readings for the two
explanations. The last column gives the two counts on **each** side.

| ID | Reported [a,b] | s₁ | s₂ | Starts | Ends | Gaps |
|---|---|---:|---:|---|---|---|
| 2238 | [−0.001,0.001] | 0.0005 | −0.0005 | −1, 0 | 1, −2 | 2, 1 |
| 2279 | [0.199,0.201] | 0.2005 | 0.1995 | 0, 1 | 2, −1 | 1, 2 |
| 2313 | [−0.3,−0.3] | −0.3 | −0.3 | −1, 0 | 1, −2 | 1, 1 |

All three can use [link 76 and product 1/1](circulation.csv).
The common signed changes are about −0.000636770025 mm²/s facing
and −0.000210223401 mm²/s far. Narrow widths 0, 0.1875 and 0.5 mm
have orders 13285, 16435 and 19375 with links 76, 76 and 69.
The archive tests substitute products 1/1 and 1/2 for every
width into the original readings using the same assignments,
including residuals, and check all numerical allowances.

## Eliminating the two vertical phases

For the full count table retain all solutions of the movement
and start equations. The two sides have unshifted cells (i,j]
and (k,l]. Translate each target cell by its integer jump times δ.
Call these lifted intervals (u,v] and (g′,t′].
For one explanation the constraints are

    i < p ≤ j,    k < q ≤ l,    u < p+s ≤ v,    g′ < q+s ≤ t′
    r − ν ≤ q − p ≤ r + ν,    q − p < r + h,    r ∈ {−δ,0,δ}.

At fixed s the possible phases are the intersections of the
source cells and the translated targets minus s. Call these
(P₀,P₁] and (Q₀,Q₁]. Each must have positive length. Then
q − p varies through the open interval (Q₀−P₁,Q₁−P₀). To hit
the lag band, its lower end must be below r + ν and its upper
end above r − ν. For ν = h the upper half step is excluded,
which preserves these same tests. For ν = 0 the difference must
be r, strictly inside the open interval.

Expanding the two lengths and both difference bounds gives

    max(k−j,g′−v) < r + ν,    min(l−i,t′−u) > r − ν
    lo = max(u−j, g′−l, g′−j−r−ν, u−l+r−ν)
    hi = min(v−i, t′−k, v−k+r+ν, t′−i−r+ν)
    lo < s < hi.

Retain nonempty open intervals that meet [−h,h]. Join the two
explanations only when their start differences equal the second
jumps minus the first jumps on both sides. Compare the chosen
gap answers. Each explanation needs a value of s in [a,b].
Thus the exact joint test is

    b > max(lo₁,lo₂)    and    a < min(hi₁,hi₂).

**Do not require max(lo₁,lo₂) < min(hi₁,hi₂).** The two feasible
sets may be disjoint, as they are for the first Narrow example.
Only a singleton report forces the same shift. Drop a branch if
another requires a weakly smaller b threshold and a weakly larger
a threshold. Take the union of the remaining tests.

For each successful branch take the midpoint between max(a,lo)
and min(b,hi) separately for each explanation. It works even for
a = b = ±h when admitted. Recompute the phase intervals there.
Choose the midpoint of the intersection for q − p, then the
midpoint of the interval for p with that difference. Reduce
phases modulo δ and re-read the actual marks in both directions.

## Independent proof over all four parameters

The [independent calculation](../../../tests/ring_intervals_cycles.py)
starts from absolute drawing coordinates and nearest indices. It
uses no production solver or interval rules to decide feasibility.

1. Enumerate 27 grids per explanation and seven geometries.
   The 39 vertical movement matches have 207 combinations with
   horizontal cells included. Try four jumps in {−1,0,1}, check
   both starts and independently both ends. The 208 remaining
   assignments allow nine target cell pairs per explanation,
   hence 16,848 candidates before feasibility or gap selection.
2. Measure lengths in h. Set x = w/h, z = ν/h, U = a/h and V = b/h.
   Then 0 < x < 1, 0 ≤ z ≤ 1 and −1 ≤ U ≤ V ≤ 1. For each of the
   504 local source, target and jump combinations, build a graph
   on 0, −s, p and q in these units. Bound p and q by the sources
   and p+s, q+s by the targets lifted by twice their jumps.
   Bound −s between −V and −U. For wrap j in {−1,0,1} require
   −z ≤ q−p−2j ≤ z and q−p−2j < 1.
3. An edge i → j with weight d bounds potential j minus potential i
   by d, strictly for an excluded endpoint. Sum around all 20
   directed simple cycles with every choice of parallel edges.
   Each sum must be nonnegative and must be positive if any edge
   is strict. This suffices. Tighten every strict edge by the same
   sufficiently small positive amount. There are finitely many
   simple cycles and every sum stays nonnegative. Shortest paths
   from a new source give feasible potentials. Translate them to
   give the origin potential zero.
4. The only test involving both endpoints is V − U ≥ 0. Removing
   that domain condition, automatic tests and impossible branches
   leaves 50 strict affine tests. They include the 17 comparisons
   in the printed rules and the z = 0 boundary. Collect the common
   list of U and V thresholds plus −1, 0 and 1. The 29 levels are
   affine in x,z. Project all crossings, including the conditions
   independent of U,V, onto x,z. Include z = 0 and 1. Project the
   resulting 54 z lines and any x-only tests onto x, giving 29
   internal cuts.
5. Lift back through x, z and the ordered endpoints. Take each
   contact and a midpoint in each open piece. The boundary order
   is fixed between consecutive cuts. Use the **same** list for
   U and V, taking all ordered pairs with U ≤ V. If two endpoints
   lie inside one open piece, equality at its midpoint has the
   same truth values as any ordered pair inside it. No other
   mixed constraint remains. This preserves the diagonal,
   intersections of boundaries and all included box faces.
6. The 1,361 spacing and lag points give 877,113 lifted tuples and
   3,598 distinct truth sets of cycle tests. Intersect tests for
   each wrap, take the union over wraps and intersect the two
   explanations. Exactly 1,412 of the 16,848 candidates work
   somewhere. Now compare the selected counts. The [archive
   tests](../../../tests/test_ring_intervals_archive.py) verify
   every rule on the full partition, including contacts.

The 17 printed comparisons, with a separate inactive case encoded
by the empty set, give 210 attainable [profiles](profiles.csv).
The eight spacings used to find short rational representatives
are only for choosing examples. Coverage follows from the cycle
proof. The profiles give 31 distinct outcomes across the four
choices and eight distinct sets of matching geometries.

## Controls and certificates

The [controls](controls.csv) recover 172 R420 rows with both starts
and either no counts or all four by setting [a,b] = [−ρ,ρ].
They also recover 432 R422 rows for these four policies and all
four sign selections.

For a specified negative sign take the union over closed intervals
contained in [−ρ,0). Use (0,ρ] for positive and [0,0] for zero.
The union over the three separate answers recovers `reported`.
For ρ > 0 a convenient computation for the negative case first
uses [−ρ,0]. Each explanation has an **open** feasible shift
interval, so any use of zero can be moved slightly below zero.
The constructor checks the two actual shifts have the requested
strict sign and rechecks the closed interval spanned by them.
The positive case is symmetric. At ρ = 0 even the singleton
has no match. This proves equality of these unions of matches.
An interval ending at zero still permits s = 0 and conveys
different information from a strict sign.

- [Geometry](geometry.csv) gives the seven drawing combinations,
  their 66 orders and the three signed links. [Circulation](circulation.csv)
  gives both products on each linked order.
- [Results](results.csv) gives 840 profile and choice combinations.
  The 180 [examples](examples.csv) cover 45 named reports. Read
  [witness IDs](witnesses.csv) in geometry order. The 4,439 references
  use 2,593 distinct constructions. The archive tests recover every
  mark by distance, resolving a tie by the higher index, and check
  both drawing orders. Each row of the reference counts is ordered
  lower facing, upper facing, lower far, upper far.
- [Groups](groups.csv) gives the eligible orders, possible matches
  and maximum disjoint counts. For each of eight geometry sets use
  ten maps plus the total, both problems, both measurements and
  both horizontal cases. Of 704 rows, 198 have matches, 442 are
  separated and 64 have no signed link on Upper. Each eligible
  comparison can contribute at most one matching order here.
  In the bipartite graph of alert and accurate records, `matching`
  lists orders sharing neither record. The two cover columns list
  vertices meeting every edge. An equal-size cover proves the
  matching is maximum. The tests check both certificates directly.

For example, at δ = 0.8 and ν = 0.001, with all four counts and
[−0.001,0.001], 36 comparisons match with hidden horizontal phase
and 30 can be disjoint. With known horizontal phase the counts
are 16 and 10. Both cases leave three disjoint signed matches.
For [0,0.002] the corresponding counts are all zero.

The [detailed checks](../../../tests/check_ring_intervals.py)
compare all 28 constructive decisions at each lifted tuple with
the independent proof. They also run the public constructor on
all 3,598 truth sets, reading the 53,563 positive constructions
in both directions. The reader check covers all 704 group
selections, 180 examples, 840 four-choice comparisons, 2,520
slices at 32,796 points, 91,308 printed conditions and 26,088
decisions using the closed ranges.

## Clean replay

First reproduce [R422](../r422/REPLAY.md#clean-replay) before
new scientific work. For R423 use a fresh disk export and run
each phase separately at its root. Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON if needed in the
[shared setup](../r387/phases.sh). The [driver](replay.sh)
uses one numerical thread, 1,536 MiB address space and 420 s
per command. Limit each phase to 420 s as well. On daisy the
[signal observer](../../workflow/REPLAY_SIGNALS.md) is optional.
Keep raw logs local.

    timeout 420 bash docs/physics-first/r423/replay.sh maps
    timeout 420 bash docs/physics-first/r423/replay.sh traces
    timeout 420 bash docs/physics-first/r423/replay.sh comparisons
    timeout 420 bash docs/physics-first/r423/replay.sh response
    timeout 420 bash docs/physics-first/r423/replay.sh rounding
    timeout 420 bash docs/physics-first/r423/replay.sh recording
    timeout 420 bash docs/physics-first/r423/replay.sh starts
    timeout 420 bash docs/physics-first/r423/replay.sh intervals

Check 30,972 earlier entries, 29 R374 interruption hashes, 1,104
inputs and 25 result hashes before and after every phase. Require
1,964 prerequisite and 2,008 targeted tests. Reproduce 13 R375
and R376 direct tables, the R405 optimization audit and 415
earlier products. The last phase rebuilds R421 and R422 and adds
nine R423 tables and [one figure](intervals.png), giving 425
products in all.

Run two further checks separately under the same thread,
address space and time limits.

    timeout 420 python -BS -m tests.check_ring_intervals points
    timeout 420 python -BS -m tests.check_ring_intervals reader

[Recorded checks](resources.txt) · [Water interpretation](../RING_INTERVALS.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
