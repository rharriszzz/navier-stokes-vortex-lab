# How steady must the reference be between tracings?

**Scientific R404 · Request R418 · 26 December 2026**

**A shift of 0.1332 µm per tracing can hide the difference between
two pairs of drawings on the Narrow maps.** The shifts have to vary
between tracings. Moving the reference by the same amount every
time has no effect.

We are trying to measure how much one vortex ring slows the spread
of the other. On one velocity map we draw an outline on the side
facing the partner and another on the far side. Draw them again.
How far did each drawing move along the direction of flight? The
two movements compare tracings of **one image**. No time has elapsed
in the flow.

One pair of drawings gives estimates of slowing that cannot both
lie within 1% of a common value. Another pair gives two estimates
within 1% of the modeled slowing. Can we tell these pairs apart
using both movements and both signed changes in circulation? A
single exact match defeats any warning based only on those readings.

![On Narrow the facing and far readings meet when each reference can shift by 0.1332 µm. In the separate movement test, all 29 matches work individually at 0.125 µm and together at 0.500 µm.](r404/registration.png)

## How four shifts close two gaps

Keep the [earlier spacing allowance](RING_REUSE.md) h = ⅓ µm.
Each saved outline coordinate can be off by ⅙ µm. Its error stays
the same wherever we use it on that map. Now give each tracing its
own reference shift of at most g in either direction. It moves both
reported positions together, preserving the spacing between them.

On Narrow take exactly the [same coordinate errors](r403/REPLAY.md#two-comparisons-on-narrow)
that first made the spacing changes agree. Read the numbered
tracings in the order shown. The first pair has a miss and a pass.
The second has two passes.

| Pair | [Estimates of slowing](r387/assignments.csv) in mm²/s, point map | Facing movement in µm | Far movement in µm | Shift applied to both movements |
|---|---:|---:|---:|---:|
| 17 → 21 | 8.115 → 8.292 | +1.565 | −0.667 | −2g |
| 0 → 23 | 8.203 → 8.315 | +1.033 | −1.199 | +2g |
| At the first match | Estimates unchanged | **+1.299** | **−0.933** | |

Each movement in the first row exceeds the one below it by exactly
√3/2 − ⅓ µm, about 0.5327 µm. The entries round separately. Shift
the reference by +g at 17 and −g at 21. That subtracts 2g from
both movements in the first pair. Use −g at 0 and +g at 23. That
adds 2g in the second pair. Four shifts can close at most 4g, so
the first match is at **g = (3√3 − 2)/24 ≈ 0.133173 µm**.

The distance between the two extreme reference positions is then
**0.266346 µm**. The recorded spacing change stays at +2.232 µm in
both pairs. The two signed circulation changes can agree at about
−636.770 and −210.223 µm²/s on the point map under the [shared
numerical allowance](RING_ALLOWANCE.md). The same tracings match
first at both other Narrow widths. [Exact example](r404/REPLAY.md#the-narrow-matches)

With a [fixed reference](RING_MOVEMENTS.md) the first match with
circulation required a larger spacing allowance of ½ µm, on Wide.
This calculation asks how much shift would bring back the earlier
match at ⅓ µm. We have yet to map the tradeoff between those two
spacing allowances.

## Why knowing the original changes the answer

Now compare each drawing with one known original. Its spacing is
exact. Both recorded positions can still move together. When we
compare two changes from that same starting point, the shift at
the start cancels. **Only two shifts can help.**

At the earlier h = ¼ µm, tracing 2 misses and 18 passes. Their
movement differences on the Narrow maps are both 1.1160 µm.
Reaching agreement requires **g = (1 + 2√3)/8 ≈ 0.558013 µm**,
a span of 1.116025 µm. The underlying tracings and the spacing
allowance differ from the four-shift example.

## When one assignment must explain every match

For movements alone, at h = ¼ µm there are 29 possible matches
between pairs over the ten maps in the spacing study. All 29 can
also match both movements individually at g = ⅛ µm. **Only ten
can hold together there.** A tracing that needs a positive shift
for one match may need a negative shift for another.

On nine maps the same incompatible pair 11 → 19 can match
23 → 0, 23 → 6 or 23 → 12. For the last two matches, the shifts
at 11, 19 and 23 must be the same in both comparisons. Subtract
the two equations and only tracings 6 and 12 remain. Their shifts
must differ by **1 µm**. That requires g of at least **½ µm**.
At exactly ½ µm all 29 matches can hold together. [Assignments
and the exception on Lower](r404/REPLAY.md#why-all-29-need-half-a-micrometre)

Here each row fixes h at the earliest spacing match across maps
for that test. “Together” uses one assignment per map. “Disjoint”
also prohibits reusing a record. Each record is a pair of tracings
or a comparison with the original.

| Reference | Include circulation? | h in µm | First g in µm | Individual at first g | Together | Disjoint | g to recover the R402 joint maximum in µm |
|---|---|---:|---:|---:|---:|---:|---:|
| Pairs | No | 0.2500 | 0 | 10 | 10 | 10 | 0.5000 |
| Pairs | Yes | 0.3333 | 0.1332 | 3 | 3 | 3 | 0.1332 |
| Known original | No | 0.1830 | 0.5915 | 19 | 10 | 10 | 0.7745 |
| Known original | Yes | 0.2500 | 0.5580 | 3 | 3 | 3 | 0.5580 |

The earlier disjoint maximum already holds at the first g in every
row. At **each map's own** first h with circulation, the total
disjoint count grows from seven to ten for pairs and from 13 to 16
with a known original. Only Narrow needs a shift. Neither Upper map
allows a signed circulation match.

[All first ties](r404/contacts.csv) · [Every change in count](r404/aggregate.csv) · [Ten maps](r404/summary.csv) · [Totals](r404/totals.csv)

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt,
circulation and core profiles repeat at a common age. The modeled
area [grows at 9 mm](RING_SENSITIVITY.md) even as its partner slows
that growth. Changing the recorded positions gives no new evidence
on launch repeatability.

**Measuring the slowing.** Keep a fixed reference visible with both
outlines and the velocity map. Record the same fixed outlines several
times and check how far the reference moves between readings. Then
redraw the outlines independently on the same image. A redraw can
also change which velocities enter the estimate. Separating the two
checks would tell us whether the reference moves enough to explain
a discrepancy.

These are finite ambiguities for five positions per side. The 1,831
other pairs and two unresolved original readings remain outside the
groups. Actual registration, tracing and shape errors, sampling,
timing, calibration, noise, optics, tracer slip, launch variability
and duration remain open. A camera tolerance or failure rate in water
would require further evidence.

[Plan](r404/PLAN.md) · [Proof and replay](r404/REPLAY.md) · [Checks](r404/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
