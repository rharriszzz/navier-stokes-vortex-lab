# Can reused terms have one consistent value?

**Scientific R397 · Request R411, step 12 · 26 December 2026**

**Yes, for 377 of the 594 apparent matches.** Sharing the same
numerical discrepancy in a reused slope rules out the other **217**.
Sharing the remaining terms as well narrows some ranges further
and leaves the same 377 matches. All 217 exclusions have a strict gap.

We compare two ways of tracing the facing and far outlines on the same
velocity map. The question is whether their two signed circulation
changes can distinguish two groups. In one group the estimates cannot
both be within 1% of any common slowing. In the other group both
estimates are within 1% of the modeled slowing. We keep the [original
groups](RING_ORDER.md), 9 mm gap and ten maps.

![The facing changes for 9 to 21 and 18 to 12 cannot coincide. Those for 9 to 21 and 3 to 12 can. Counts vary from zero to 112 on one map.](r397/consistent.png)

## The same motion can cancel an uncertainty

On the Narrow point map compare the incompatible tracings **9 to 21**
with the accurate tracings **18 to 12**. In the [separate
intervals](RING_AMBIGUITY.md#when-both-signs-still-leave-a-choice),
both allow changes of (+300, +50) µm²/s. The facing outlines trace
two different moves.

- **9 to 21** goes from 1 µm left of center to 1 µm above.
- **18 to 12** goes from 1 µm below center to 1 µm right.

Both move 1 µm right and 1 µm up. The two changes therefore include
exactly the same linear response to translation. Any error in that
response shifts the two estimates together. It cannot close the
distance between them.

The facing changes differ by **20.326 µm²/s**. Separately the two
allowances sum to 155.150 µm²/s. Cancel the common slopes and only
**8.795 µm²/s** remains available to close that gap. The closest
approach is **11.531 µm²/s**, even allowing four times each cost.
The far changes could agree but the facing changes cannot. The other
reader order does not work either. The [earlier example with equal
magnitudes](RING_AMBIGUITY.md#when-a-sign-settles-the-question),
19 to 23 and 18 to 24, still has an exact magnitude match and no
signed match.

## A match that survives

Keep the same incompatible tracings. Compare them with **3 to 12**
on the same map. This time the facing change of the accurate pair
uses a 1 µm shift to the right from the original. Only the horizontal
slope cancels.

| Tracings | Facing change, µm²/s | Far change, µm²/s | Absolute gap in slowing, percentage points |
|---|---:|---:|---:|
| 9 to 21, incompatible | +250.922 | −9.092 | 2.1379 |
| 3 to 12, both accurate | +256.272 | +10.226 | 0.6419 |
| One common reading | **+256.139** | **+0.563** | |

Substitution in both expressions gives the same two changes before
rounding. Each numerical discrepancy uses at most 0.508 times its
original cost. Four times each cost is allowed. Both examples use
different moves on each side. [Numerical terms](r397/terms.csv) ·
[All orientations and common readings](r397/orientations.csv)

## How many comparisons are left?

All counts use one map at a time. A match links a member of each
group. The same member can appear in several matches.

| Comparison | Separate intervals | Excluded by sharing | Still possible | Distinct cases involved, one count per group |
|---|---:|---:|---:|---:|
| Two tracings, magnitudes | 1,026 | 479 | 547 | 119 and 288 |
| Two tracings, signed | 594 | 217 | **377** | **72 and 208** |
| Known original, magnitudes | 54 | 0 | 54 | 48 and 42 |
| Known original, signed | 49 | 0 | 49 | 43 and 37 |

The signed matches involve 72 of the 146 incompatible pairs and
208 of the 1,023 accurate pairs. Of the 377 matches, **329 are on
the three Narrow maps** and none are on the two Upper maps. The
ten maps are prescribed calculations on a single modeled release.
They give no frequency estimate for water. The known-original rows
use the separate groups of 100 missed and 138 accurate displaced
estimates with the original always subtracted first.

We can select [68 signed matches with no pair repeated](r397/certificates.csv).
Each has a consistent numerical explanation by itself. Different
matches can require different values for a shared slope. The count
does **not** establish 68 simultaneous coincidences. The [earlier
82 disjoint overlaps](RING_AMBIGUITY.md#how-often-do-the-ranges-overlap)
still apply to a guarantee over the separate intervals. Keeping every
number at its central value gives zero signed matches.

[All links](r397/links.csv) · [Counts by map](r397/summary.csv)

## What is hardest to do in water?

**Producing the flow.** The required gap, tilt, circulation and core
profiles still need to coincide at the same age across repeated
launches. Reusing a velocity map says nothing about reproducibility
of the launch.

**Measuring the slowing.** Keep the signed displacements of both
outlines and the common velocity data. Without them, two tracings
can appear consistent even when the same slope would have to take
two different values. Even with that dependence accounted for,
circulation changes alone can coincide across the two groups in
this numerical model. The allowances are limits on calculations.
Whether velocity errors or optical distortions could realize them
is unknown. Timing, calibration, sampling, shape changes, tracer slip,
noise and duration remain open.

[Calculation and replay](r397/REPLAY.md) · [Plan](r397/PLAN.md) · [Checks](r397/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
