# Reference levels with a different vertical origin

[Report](../RING_ORIGIN.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_origin_check.py) · [Checks](resources.txt)

## One record with a fixed reference

[Recover](../../../physics_first/ring_origin_inputs.py) all seven
R414 tables, preserving [the groups and exclusions](../r414/REPLAY.md#which-records-are-compared).
On the same map compare one incompatible pair (a) and a
pair of accurate estimates (b). Both orders of b are possible,
reversing all signed changes together. The separate comparison
of a miss against a pass with an identified original starts
both at drawing 0. Reuse the saved original. Keep the four
signed step counts, facing x and z then far x and z. No label,
actual offset or true error enters a warning.

There are 146 incompatible and 1,023 accurate pairs, giving
14,925 within-map comparisons and 29,850 orders. There are
1,380 comparisons of 100 misses and 138 moved passes against
the known original. Exclude 1,831 other pairs, two open readings
and ten unchanged originals. With movement and reference
information only, use “position”. With both signed circulation
changes also required, use “combined”. Keep the [common
numerical assignments](../r397/REPLAY.md) for each individual
comparison with the same 377 and 49 signed links. No velocity
error is added. Requiring a rule to handle different numerical
assignments could allow more conflicts.

All coordinates and phases below are in µm. The observer knows
the map and the increment 0 < δ ≤ 1. Within either explanation
both outline drawings, both sides and the reference have one
fixed grid. Set g = 0. Let the unreported vertical phase at the
outline levels be φ. At the reference levels use (φ + s) modulo
δ. **Positive s increases effective phase.** A physical
translation of levels toward higher marks would have the
opposite sign. Every level uses the nearest mark with ties up,
index floor((level − phase)/δ + ½). Both sets of three levels
are −1, 0 and 1 relative to their own origin.

Compare three interpretations of s.

- **Fixed** supplies one known s in [0, δ) for both explanations.
- **Common** requires the same s for both, known only to be at
  circular distance at most ρ from zero.
- **Separate** allows the two explanations to propose different
  s values within the same closed bound.

In the last two cases 0 ≤ ρ ≤ δ/2. Each proposed shift is fixed
across all readings in that explanation. There is no drift.

## Which reference patterns are possible?

At δ ≤ ⅔ or δ = 1, and for the known-original problem at all
spacings here, even unreported alignment with no reference
[leaves no conflicts](../r413/REPLAY.md#why-only-seven-patterns-remain).
It suffices to analyze **⅔ < δ < 1**. Use h = δ/2, t = 3δ/2 − 1,
w = 1 − δ and L = 2t = δ − 2w. The three [phase cells](../r414/REPLAY.md#three-cells-are-sufficient)
apply to both sets of levels.

| Cell | Phase modulo δ | Lower gap | Upper gap | Equal | Span |
|---|---|---:|---:|---:|---:|
| A | (−t, t] | 1 | 1 | 1 | 2 |
| B | (h, δ − t] | 1 | 2 | 0 | 3 |
| C | (t, h] | 2 | 1 | 0 | 3 |

All 56 possible movement conflicts require **AB** or **AC**
at the outlines. AB means A for a and B for b. The
[orders and allowed horizontal cells](../r414/orders.csv)
are unchanged. The horizontal offset is either hidden or
known and common. Only orders allowing all nine horizontal
combinations can use the latter. Any known value works for
those. Reference measurements here concern z alone.

### Exact intersections

For source cell J = (l, u] and target cell K = (a, b] choose
lifts in (−h, h], so B is (−h, −t]. For 0 ≤ s < δ we need

    φ ∈ (l, u] ∩ (a + nδ − s, b + nδ − s]    for n = 0 or 1.

These two copies cover the whole possible range of φ + s.
Take the larger left and smaller right endpoints. Equality
of these endpoints leaves no value because the left end is
excluded. Equivalently s is in **(a − u, b − l)** modulo δ,
open at both ends. Use the union of all valid intersections.
For each possible reference cell take the retained reading
in the cell table, the two ordered counts, or a single
unrestricted reading when no reference is kept. Intersect
the resulting reading sets for a and b. A common reading
admits the corresponding family. This also handles a
particular observed value, by checking its membership.

The three boundary points occur in order at 0, L and δ − w
when the start of A is used as origin. All differences modulo
δ are **0, w, 2w, L, δ − w**. Thus no other shift can change
the source-to-reference intersections. At any shift outside
this set, each shared boundary between A and B or A and C
lands strictly inside a reference cell. Take outline phases
just to either side of that boundary. Both reach the same
reference cell. Both families therefore survive even with
both ordered counts supplied, for some common observation
per family.

### Exact shifts with both gap counts

The event order changes only at L = w (δ = ¾) and L = 2w
(δ = ⅘). These follow by comparing w, 2w, δ − 2w and δ − w
with 0 < w < δ/2. Between events their order is strict and
all intersections have the same status. The table gives
all **nonzero** event shifts, with their surviving families.
Repeated boundaries are listed just once. At zero neither
family survives. A dash means no family survives.

| Spacing | s | Family | Common gaps for AB | Common gaps for AC |
|---|---|---|---|---|
| (⅔, ¾) | L | AC | — | 2+1 |
| (⅔, ¾) | w | AB | 2+1 | — |
| (⅔, ¾) | δ − w | AC | — | 1+2 |
| (⅔, ¾) | 2w | AB | 1+2 | — |
| ¾ | w = L | — | — | — |
| ¾ | 2w = δ − w | — | — | — |
| (¾, ⅘) | w | AB | 1+1 | — |
| (¾, ⅘) | L | AC | — | 1+2 |
| (¾, ⅘) | 2w | AB | 2+1 | — |
| (¾, ⅘) | δ − w | AC | — | 1+1 |
| ⅘ | w | AB | 1+1 | — |
| ⅘ | 2w = L = h | — | — | — |
| ⅘ | δ − w | AC | — | 1+1 |
| (⅘, 1) | w | AB | 1+1 | — |
| (⅘, 1) | 2w | Both | 1+1 | 1+1 |
| (⅘, 1) | L | Both | 1+1 | 1+1 |
| (⅘, 1) | δ − w | AC | — | 1+1 |

Here “2+1” denotes lower count 2, upper count 1. To recover
the results for a coarser reference, **first** map each
explanation's possible cells to the retained reading, **then**
intersect. Simply coarsening the common values in this table
can lose conflicts. [Shifts](shifts.csv) lists which reference
cells can follow each outline cell in all 44 fixed cases,
including the intervals. For instance at δ = ¾ and s = ½,
A goes to B, B to C and C to A. Comparing AB with the two
ordered counts distinguishes B and C. Equality and span see
no difference between those two reference cells.

| Reference retained | All shifts resolving both families |
|---|---|
| None | Never in this spacing range |
| Lower count | Only s = ¼ at δ = ¾ |
| Upper count | s = ½ at δ = ¾ |
| Equal or span | s = 0, also s = ⅖ at δ = ⅘ |
| Ordered counts | s = 0, also s = ¼ or ½ at δ = ¾ and s = ⅖ at δ = ⅘ |

At zero, the lower count leaves AB and the upper leaves AC,
as in [R413](../r413/REPLAY.md#what-each-extra-observation-rules-out).
Equality or span works as in [R412](../r412/REPLAY.md#inverse-for-one-record).
At δ = ⅘ and s = ⅖, A maps into B and C, while B and C
both map into A. The equality answer is always reversed.
That explains why one bit suffices at this exceptional shift.

## A bounded unknown difference

For a common unknown s take the union of the common readings
over the allowed shifts. For separate possible shifts take
the union for each explanation **before** intersecting. The
[solver](../../../physics_first/ring_origin.py) splits the
allowed set at every event and tests endpoints and intervening
open intervals separately. At fixed δ a radius can add an
event or interval only at a distance of an event from zero.
Split also at 0 and h. This gives an exact prescription
including ties throughout the stated ranges.

At ρ = 0 the two conventions give the zero-shift answer.
For **any ρ > 0** each permits both families if we accept
any common reading. There is always an allowed nonzero
shift between zero and the nearest positive event. This
statement is about existence. A particular observed pair
of gaps can still be informative.

| Outline family | Ordered readings for every ρ > 0, common s | Additional reading for ρ > min(L, w) | Readings for every ρ > 0, separate s |
|---|---|---|---|
| AB | 1+1, 1+2 | 2+1 | 1+1, 1+2, 2+1 |
| AC | 1+1, 2+1 | 1+2 | 1+1, 1+2, 2+1 |

For AB, shifts just above and just below zero allow both
origins to reach A and B respectively. To reach C together
use coordinates with A = (0, L], C = (L, δ − w] and
B = (δ − w, δ]. From A, C is reachable for s in (0, δ − w).
From B, C is reachable for s in (L, δ). The common interval
(L, δ − w) approaches a circular distance min(L, w) from
zero but excludes both endpoints. With separate shifts,
A can use an arbitrarily small positive shift and B a
negative one. For AC the third target B requires the
reflected common interval (w, δ − L), with the same open
distance bound. This argument uses open shift intervals
even though individual marking cells have one closed end.

For the one-gap and binary readings apply the cell rule
directly. For example `lower = 2` identifies C unambiguously,
so the AB threshold for that observation agrees with 2+1.
At the maximum radius and with no reference we recover the
[R414 full uncertainty counts](../r414/REPLAY.md#counts-and-disjoint-sets).

## Counts and certificates

Every surviving family admits all its orders because the
reference only probes the vertical cells. A specific reading
may select a smaller set of families than the unrestricted
result. [Membership](membership.csv) gives every order's
record IDs, orientation, link, numerical product IDs,
horizontal condition and measurement. Count each comparison
once. The following numbers are comparisons followed by
maximum disjoint counts. The latter count records used
at most once, without requiring simultaneous realization.

| Admitted families | Positions, x hidden | Positions, x known | With circulation, either x |
|---|---:|---:|---:|
| Neither | 0 / 0 | 0 / 0 | 0 / 0 |
| AB only | 30 / 20 | 20 / 10 | 3 / 3 |
| AC only | 26 / 20 | 16 / 10 | 0 / 0 |
| Both | 56 / 30 | 36 / 10 | 3 / 3 |

[Groups](groups.csv) carries the 352 verified selections from
R414 with denominators and the status for full uncertainty.
The current counts come from the indicated **state**.
Select a map and width or all, problem, measurement and
horizontal condition. The matching column lists disjoint
order IDs. Cover_alert and cover_accurate list equally many
records together touching every conflict. These certify the
maximum. [Per-map totals and eligible signed links](../r414/REPLAY.md#counts-and-disjoint-sets)
apply without change. Both Upper maps have no signed link.
A missing link is distinct from ruling one out by measuring
the movements and reference.

### The Narrow example

At δ = 0.8, s = 0.001, take outline phases 0.7995 and
0.5995. These give A and B. The reference phases 0.0005
and 0.6005 give A and A. On Narrow, 15 → 23 and 0 → 23
give the same counts (0,2,0,−1). Use order 13285, 16435
or 19375 with the same [signed assignments](../r411/REPLAY.md#the-narrow-record).
A common shift of 0.6 instead admits only AC for ordered
gaps, leaving no signed link among the survivors.

If the observed reference gaps are 2+1, a **common** shift
needs ρ strictly above 0.2 for the Narrow conflicts. With
separate possible shifts even ρ = 0.001 works. For example
take outline phases 0.19975 and 0.4005 with shifts 0.0005
and −0.001 respectively. This reads C at both references.
See [Narrow](narrow.csv) for controls immediately beside
the exceptional shift and the bounded cases.

## How to use the evidence

[Results](results.csv) uses one row per regime, shift or
bound interval and retained field. All lengths are exact
fractions in µm. Numbers in the sample column represent
every interior point when singleton is zero. Otherwise the
row is just that endpoint. In fixed mode use the symbolic
left and right boundaries to substitute any spacing in the
same region. The fine row applies through ⅔ and unit at 1.
For the other five regions use the five spacing rows of
the [event classification](#exact-shifts-with-both-gap-counts).
The symbols d, h, L and w mean δ, δ/2, 3δ − 2 and 1 − δ.
Each AB or AC column lists all possible common readings.
A blank means none. A hyphen represents an omitted reference.
[Witnesses](witnesses.csv) joins by row number and provides a
pair of compatible phases and shifts per admitted reading at
the sample. For the fixed mode, recover every phase interval
using the [intersection formula](#exact-intersections).

The [standard-library reader](../../../physics_first/ring_origin_query.py)
recovers orders from R405. From the repository root use
decimals or fractions in µm. The default retains both ordered
gap counts and signed circulation. Choose a field and
optionally a particular observed value. The filter uses the
reading alphabet of the three possible conflict patterns.
Without an amount the reader lists all shift or bound
intervals, including individual endpoints. With an amount
it also prints an example when one exists. It shows the
underlying ordered gaps even for a coarser observed field.

    python -BS -m physics_first.ring_origin_query --increment .8 --measurement position
    python -BS -m physics_first.ring_origin_query --increment .8 --amount .001 --order 13285 --horizontal known
    python -BS -m physics_first.ring_origin_query --increment .8 --amount .4 --reference equal
    python -BS -m physics_first.ring_origin_query --increment .8 --mode common --observed 2+1
    python -BS -m physics_first.ring_origin_query --increment .8 --mode separate --observed 2+1 --amount .001
    python -BS -m physics_first.ring_origin_query --increment 3/4 --amount 1/4 --measurement position --reference lower
    python -BS -m physics_first.ring_origin_query --increment 3/4 --amount 1/2 --reference equal
    python -BS -m physics_first.ring_origin_query --increment .7 --amount .3 --measurement position --horizontal known --limit 0
    python -BS -m physics_first.ring_origin_query --increment 2/3 --reference none
    python -BS -m physics_first.ring_origin_query --increment .8 --problem original --amount .1

## Independent checks

The [archive tests](../../../tests/test_ring_origin_archive.py)
measure distances to individual marks at both origins, partition
at the raw ties and check both endpoints and interiors. Directly
compare the signed step counts from raw marked drawings on
every direction-compatible geometry for all 732 result rows
and both horizontal conditions. Verify all 1,750 reading
witnesses, the membership lists and all disjoint certificates.
Try subsets independently on each map. The [method tests](../../../tests/test_ring_origin.py)
probe the changes just to either side of the coincidence
spacings, arbitrarily small shifts, common and separate
interpretations, reader and input handling.

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r415/replay.sh maps
    timeout 420 bash docs/physics-first/r415/replay.sh traces
    timeout 420 bash docs/physics-first/r415/replay.sh comparisons
    timeout 420 bash docs/physics-first/r415/replay.sh response
    timeout 420 bash docs/physics-first/r415/replay.sh rounding
    timeout 420 bash docs/physics-first/r415/replay.sh recording

Before and after each phase verify 22,789 earlier entries, 29 R374
interruption hashes, 930 bound inputs and 19 result hashes. Require
1,709 prerequisite and 1,738 targeted tests. Recover seven R375
and six R376 direct tables. Compare 358 generated files byte for
byte from R379 through R415. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411–R414, the six new tables with 3,030 data rows, the
[figure](origin.png) and the expanded tests. Preserve all
[stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
