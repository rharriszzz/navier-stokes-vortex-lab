# Can circulation warn us about a misplaced outline?

**Scientific R386 · Request R411, step 1 · 26 December 2026**

**It misses some large errors and flags some good estimates.** At a 9 mm gap, the previous [250 pairs of tracings](RING_PAIRS.md) included 100 estimates that missed the partner ring’s initial slowing by more than 1%. In **36 of those 100 misses**, neither outline showed a clear change in circulation. This happened even though we had the correct tracings available for comparison.

The two outlines surround cross sections of the same ring. One faces the other ring and one lies on the far side. We estimate the slowing from the difference in net flow **across** the two outlines. To check for a misplaced trace, we also measured the flow **around** each outline, its circulation. We moved the tracings over the same ten modeled velocity maps, keeping the release and the water velocities fixed.

![At least one circulation change clears the strict numerical test in 64 misses, 54 passes and one open estimate. In a point reading the downward shift misses without a clear change and the rightward shift passes with one.](r386/loop.png)

## A miss with no clear warning

At the **Lower** grid placement, leave the far side fixed. Shift only the facing outline by 1 µm. Each row compares with the **same original tracing** on the point velocity map.

| Facing shift | Change in circulation (mm²/s) | Clear change? | Error in slowing | Within 1%? |
|---|---:|---|---:|---|
| None | 0 | Fixed | −0.9772% | Yes |
| Left | +0.000631 | Yes | −1.3815% | No |
| Right | −0.001248 | Yes | −0.5729% | Yes |
| Down | −0.000272 | Unresolved | −1.6634% | No |
| Up | −0.000358 | Unresolved | −0.2909% | Yes |

A downward shift gives a larger error in slowing than a leftward shift. Its circulation change is too small to clear the strict test. The rightward shift gives the largest absolute circulation change in the table, yet its estimate passes. The whiskers in the figure extend four times the numerical uncertainty on each side. A change must clear zero strictly in both tests to count. [Section readings](r386/loops.csv) · [All assignments](r386/pairs.csv)

## Two reasons the check is difficult

**The exact boundary is a special place.** We trace a line of constant local rotation through the plane, the normal vorticity. Translate the area inside it by a tiny distance. To first order, the strip gained on one side has the same area and the same rotation as the strip lost on the other. The net change in ideal circulation has **zero first derivative** in every direction. There can still be a quadratic loss. The sampled velocities need not have this cancellation. [Derivation and controls](r386/REPLAY.md#why-the-first-variation-vanishes)

**The correct trace already reads high or low.** The ideal target is 1,800 mm²/s on each section, following its own swirl. On the original Lower point map we read **1,811.35754 mm²/s** on the facing side. With 0.500 mm square averages at the same placement we read **1,798.30597 mm²/s**. We used the same fixed [correction for averaging](RING_FIXED_TRANSFER.md) throughout. The smallest absolute bias on any original tracing exceeded 0.153 mm²/s. Every 1 µm move changed the reading by less than 0.001248 mm²/s. In all 80 moves the reading stayed on its original side of 1,800. Even knowing the ideal release circulation would leave the sampling bias to determine.

## How often did a change stand out?

The main calculation uses the same velocities and translated copies of each curve. The change is resolved if it clears the numerical uncertainty on at least one section. The three middle columns count the number of sections with a resolved change.

| Estimate of initial slowing | Neither | One | Both | Total |
|---|---:|---:|---:|---:|
| Miss | 36 | 54 | 10 | 100 |
| Pass | 94 | 49 | 5 | 148 |
| Unresolved | 1 | 0 | 1 | 2 |

Of the 94 passes in the first column, ten use the original tracings and 84 involve a move. The two open estimates are the earlier equal shifts left and down at Lower. When just one trace moved, **20 of 40 misses** and **7 of 40 passes** showed a clear change. Among the 80 individual moves, four circulation changes were positive, 23 negative and 53 unresolved. An unresolved change may be nonzero.

A more conservative calculation allows unrelated numerical errors at the two positions. With those charges **none** of the 80 changes clears the test. The corresponding estimates of slowing include 35 misses, 41 passes and 174 unresolved outcomes. These counts describe the selected offsets. They cannot give probabilities for an experiment. [Both budgets](r386/summary.csv) · [Strict tests](r386/conditions.csv)

## What is hardest to do in water?

**Producing the flow.** Check whether the gap, tilt, core size and circulation repeat at the same age after launch. At 9 mm the [paired area grows at 0.499 mm²/s](RING_SENSITIVITY.md). The partner reduces its growth by 8.281 mm²/s relative to isolation. Moving the tracings changes neither rate.

**Measuring the slowing.** Check the two positions independently against the same images, including the difference in their vertical offsets. Circulation alone gives too little assurance. The comparison here uses the correct tracing as a reference, which we would lack in a tank. Even agreement between readers could conceal a shared offset. It would help to know whether two plausible tracings give distinguishable readings around the outlines when only one gives a good estimate across them.

The maps have no added velocity errors. Actual tracing and shape errors, calibration, noise, timing, tracer slip, wall optics, launch variation and duration remain open. This test concerns release only. One micrometre is a probe, with no inferred camera requirement or continuous tolerance.

[Calculation and replay](r386/REPLAY.md) · [Frozen plan](r386/PLAN.md) · [Checks and timings](r386/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
