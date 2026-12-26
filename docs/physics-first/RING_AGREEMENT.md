# Can two readings rule each other out without the true slowing?

**Scientific R388 · Request R411, step 3 · 26 December 2026**

**Yes, when the readings use the same positive calibration.** In 145 of 3,000 comparisons, at least one estimate of slowing must miss the 1% goal. In **87 of those 145**, neither circulation difference was clear. This happened on every map. The test cannot tell which estimate is wrong.

![Two tracings have disjoint ranges of possible slowing. Two others allow almost the same range but both miss the modeled value.](r388/agreement.png)

## A check that needs only the two readings

Take two tracings of the same velocity map at release. For each one, measure the outward flow through the far outline and subtract the outward flow through the facing outline. Call the results X and Y. Both are positive here. The [fixed conversion](RING_CALIBRATION.md) multiplies each by the same factor K to estimate how much the second ring slows area growth.

For the two estimates to be within 1% of the same positive slowing, **100 times the absolute difference between X and Y must be no greater than their sum.** This check uses neither the true effect nor the size of K. It assumes the same conversion for the two tracings. Different factors or offsets could change the answer.

To see why, picture the bars above. For a reading X the true slowing divided by K must be between X/1.01 and X/0.99. A value in the overlap would work for both readings. If the bars are disjoint, no choice works. We keep numerical uncertainty in both the difference and the sum, and leave ties open.

The midpoint (X+Y)/2 gives each reading the same relative error in magnitude. Moving away from it makes at least one error worse. The smallest possible value of the larger error, in percent, is

    100 × |Y−X| / (X+Y).

## Two examples from one map

On the **Narrow** map with point measurements, readings 19 and 23 reverse the vertical shifts in the [previous example](RING_RETRACE.md#the-same-map-read-two-ways). The two flows are 7.565615 and 7.774666 mm²/s. The first bar ends at 7.642036 and the second begins at 7.697689 mm²/s. The best common value still leaves **1.3628%** error. After allowing for numerical uncertainty the minimum lies between 1.3499% and 1.3757%.

On the same map, readings 9 and 17 give flows of 7.587472 and 7.587264 mm²/s. They allow a common value with less than 0.008% error even under the numerical allowance. But compared with the modeled slowing the two estimates are **2.0106% and 2.0132% low**. A second tracing can repeat the first one's bias. [Readings](r388/readings.csv) · [Modeled errors](r387/assignments.csv)

## What changes when the true effect is hidden?

The [earlier check](RING_RETRACE.md) compared the gap with two percentage points of the modeled effect. This check asks if **any** positive effect could fit. It keeps the same ten maps and all 300 comparisons on each, with the same 1 µm displacements. Each comparison uses two of 25 tracings. The counts describe overlapping cases on saved data.

| Common value within 1% | Comparisons | Neither circulation difference clear | Both accurate in model | One passes, one misses | Both miss | At least one verdict open |
|---|---:|---:|---:|---:|---:|---:|
| Impossible | 145 | 87 | 0 | 145 | 0 | 0 |
| Possible | 2,850 | 1,608 | 1,023 | 1,330 | 450 | 47 |
| Open | 5 | 2 | 0 | 5 | 0 | 0 |

All 140 gaps clearly above two points still rule out a common value. Five of the ten previously open gaps also rule one out. For instance, at **Lower** with 0.500 mm averaging, readings 3 and 19 differ by 1.9978 points of the model effect. Both read low. A smaller common effect would give them a narrower 1% band. Even the best choice leaves more than 1.0022% error after uncertainty.

These counts use the paired differences on the same velocity data. Charging the two endpoints separately makes the differences much less precise. It leaves 2,200 comparisons compatible, 800 open and none clearly incompatible. [All comparisons](r388/comparisons.csv) · [Both sets of counts](r388/summary.csv)

## What is hardest to do in water?

**Producing the flow.** The same release underlies both readings. Their disagreement gives no evidence about repeatability across launches. Check that the gap, tilt, circulation and core size recur at a common age. Here the second ring slows area growth at a 9 mm gap while the area [still grows](RING_SENSITIVITY.md).

**Measuring the slowing.** Keep both signed flows and both tracings. A large disagreement can flag a problem before the calibration magnitude is known. A close match still calls for an independent check of position and shared bias. The uncertainty calculation for each difference currently goes through the original outline. Directly comparing the two displaced outlines would test how much this affects the warning from circulation.

These are model comparisons. Actual tracing and shape errors, calibration, launch variation, optics, timing, tracer slip, noise, wall effects and duration remain open. No equipment tolerance or experimental success probability follows.

[Derivation and replay](r388/REPLAY.md) · [Frozen plan](r388/PLAN.md) · [Checks and timings](r388/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
