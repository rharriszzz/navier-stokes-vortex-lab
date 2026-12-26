# Does comparing the two tracings directly help?

**Scientific R389 · Request R411, step 4 · 26 December 2026**

**Yes.** The same 145 pairs of tracings still cannot both give estimates of slowing within 1% of any common value. Comparing the outlines directly reveals a change in circulation in **57 more pairs**. It leaves **30 pairs** with no clear change on either side. One of those pairs gives estimates almost 2.70 percentage points apart.

![Of 145 incompatible comparisons the number with no clear circulation warning falls from 87 to 30. The direct check resolves a facing change at Narrow while leaving one at Lower open.](r389/secant.png)

## Why the decision changes

Two tracings use the same velocity readings. To estimate slowing we measure the flow **across** each outline. To check for a tracing difference we also measure circulation **around** it. Both calculations assign a weight to each velocity reading.

The [previous comparison](RING_RETRACE.md) charged for the numerical uncertainty in moving from tracing A back to the original outline and then from the original to B. That can charge twice for an outline neither observer used. Here we calculate how the weights change **from A to B** in a single comparison. We keep the costs of measuring both endpoints, uncertainty in the change of weights, and the earlier checks against independent calculations. The central readings stay exactly the same.

There are 120 ways here to compare two different displaced positions of a single outline. The direct calculation resolves the sign of the circulation change in 55 of them, up from 34. All 120 changes in the flow across the outline were clear under both calculations. [Section results](r389/sections.csv)

## A warning on one map, none on another

Take [readings 19 and 23](RING_AGREEMENT.md#two-examples-from-one-map). Shift the facing outline from 1 µm down to 1 µm up and the far outline from 1 µm up to 1 µm down. Use point readings at two grid placements. The table gives changes in local circulation in **µm²/s**. A change has to exceed four times its numerical allowance in magnitude. The last two columns show those fourfold amounts rounded up.

| Placement | Outline | Change | Through original | Direct |
|---|---|---:|---:|---:|
| Narrow | Facing | **−607** | 793 | **472** |
| Narrow | Far | +150 | 802 | 480 |
| Lower | Facing | −85 | 789 | 469 |
| Lower | Far | −50 | 802 | 480 |

At **Narrow** the facing change now clears zero. At **Lower** neither does. Yet the estimates of slowing at Lower differ by 0.223470 mm²/s, or **2.6985 points** relative to the modeled effect. Allowing for numerical uncertainty still leaves more than 2.69 points. Without knowing the effect, even the best common value would leave at least one reading more than 1.35% out.

## What holds across all ten maps?

The two tests of slowing give exactly the same classifications as before for all 3,000 comparisons. The number of circulation warnings changes in both tests.

| Pairs of tracings | Total | Neither change clear through original | Neither change clear directly |
|---|---:|---:|---:|
| [No possible common 1% band](RING_AGREEMENT.md) | 145 | 87 | 30 |
| [Gap above two points of the modeled effect](RING_RETRACE.md) | 140 | 85 | 28 |
| One estimate passes and one misses against the model | 1,480 | 829 | 545 |
| All comparisons | 3,000 | 1,697 | 1,250 |

These groups overlap. Of the remaining 30 incompatible pairs, 21 occur across the three Narrow maps and nine across the two Lower maps. None occur at Upper or Wide. The earlier calculation found cases at all ten maps. [Transition counts](r389/summary.csv) · [Individual comparisons](r389/comparisons.csv)

The [separate endpoint calculation](r388/summary.csv) still leaves 800 common-value tests open and rules out none. The direct comparison assumes that the two tracings share the same velocity data and reconstruction. The several calculations use different uncertainty assumptions. Their counts are not probabilities.

## What is hardest to do in water?

**Producing the flow.** Both tracings come from the same modeled release. Check how well launches reproduce the gap, tilt, core size and circulation at a common age. A slower increase in area can still mean [the area grows](RING_SENSITIVITY.md).

**Measuring the slowing.** Save both tracings, their signed positions and the original velocity readings. Comparing the two changes directly helps separate numerical uncertainty from a real difference in the readings. A circulation check can still miss a large disagreement. Nor does a clear change identify which tracing is better. Check the flow across the outlines and any shared bias independently.

The same vertical offsets gave similar changes in slowing on the two point maps despite quite different circulation changes. A useful next question is how much of that response follows from the ring's direction of travel, radius and circulation. Actual tracing and shape errors, optics, calibration, noise, timing, slip of tracer particles, wall effects, launch variation and duration are still open.

[Calculation and replay](r389/REPLAY.md) · [Plan](r389/PLAN.md) · [Checks and timings](r389/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
