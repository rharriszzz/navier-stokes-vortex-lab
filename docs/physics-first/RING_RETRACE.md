# Can two tracings disagree without a warning from circulation?

**Scientific R387 · Request R411, step 2 · 26 December 2026**

**Yes.** On the same modeled velocity map, two tracings can give estimates of slowing nearly **2.70 percentage points apart** with no clear difference in the circulation around either outline. The gap remains above 2.68 points after the numerical allowance. The two estimates cannot both be within 1% of the same effect.

The [previous check](RING_LOOP.md) compared every tracing with the correct one. An observer in water would lack that reference. Here we compare two readings directly. Each tracing includes the facing and far sections of the same ring. We measure flow **around** each outline to check the tracing, and the difference in flow **across** them to estimate how much the other ring slows spreading. Both measurements use the same velocities at release.

![Among 140 comparisons more than two percentage points apart, 85 lack a resolved circulation difference. Every map has at least three such comparisons. The example on the right puts one estimate outside the 1% band and the other inside.](r387/retrace.png)

## The same map, read two ways

Take the point measurements at the grid placement called **Narrow**. Each arrow below represents 1 µm of displacement from the original trace. Only the tracings move.

| Reading | Facing | Far | Estimated slowing (mm²/s) | Error in slowing | Decision |
|---|---|---|---:|---:|---|
| A | ↓ Down | ↑ Up | 8.091385 | −2.2928% | Miss |
| B | ↑ Up | ↓ Down | 8.314964 | +0.4070% | Pass |

The modeled [reference slowing](r349/rates.csv) is 8.281260 mm²/s. From A to B, net outward flow on the facing side decreases by 0.106371 mm²/s. On the far side it increases by 0.102679 mm²/s. We subtract the far flow, so the two changes reinforce each other. After the [fixed calibration](RING_CALIBRATION.md), B gives **0.223578 mm²/s** more slowing than A. Values are rounded separately.

The circulation changes are much smaller. The facing change is **−0.000607 mm²/s** with a fourfold numerical allowance of 0.000793. The far change is **+0.000150 mm²/s** with a fourfold allowance of 0.000802. Neither clears zero. This leaves both changes unresolved. In particular, we cannot infer that the two circulations are equal. [Readings 19 and 23](r387/assignments.csv) · [Section differences](r387/sections.csv) · [All comparisons](r387/comparisons.csv)

## How common is this in the table?

Each outline has five saved positions. The 25 combinations give 300 distinct ways to compare two readings per map, or 3,000 across the ten maps. These are overlapping comparisons of the same data. Their counts give no experimental probabilities.

The main calculation keeps shared velocity data and adds the two uncertainty allowances for each change from the original trace. We require a difference to clear four times its numerical uncertainty. The last three columns count comparisons by how many sections show a clear circulation difference.

| Two estimates of slowing | Comparisons | Neither | One | Both |
|---|---:|---:|---:|---:|
| Both pass | 1,023 | 643 | 320 | 60 |
| One passes and one misses | 1,480 | **829** | 544 | 107 |
| Both miss | 450 | 217 | 197 | 36 |
| At least one open | 47 | 8 | 20 | 19 |
| **Total** | **3,000** | **1,697** | **1,081** | **222** |

In 543 of the 829 pass–miss comparisons with no clear warning, the two tracings differed on both sides. The other 286 kept one outline fixed. A fixed side contributes exactly zero difference. The [first circulation check](RING_LOOP.md) accounts for 36 of the 829 comparisons, those with one original tracing.

**Why two percentage points?** The entire allowed range from −1% to +1% spans two points. Of the 3,000 comparisons, 140 clear that width, 2,850 are below it and ten remain unresolved. All 140 contain a pass and a miss. Among those 140, **85** lack a clear circulation difference on either side, even though the two tracings differed on both. This happened at all four placements and every recorded width there. A smaller gap can still straddle the 1% limit.

**How much depends on uncertainty?** Charging the two endpoint readings separately leaves every circulation difference unresolved. It gives 132 comparisons with a pass and a miss under those wider charges. None of the 3,000 separations clears two points under this calculation, 2,200 are below and 800 remain unresolved. The central readings are unchanged. [Both budgets and all six outcome combinations](r387/summary.csv)

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt, circulation and core size repeat at the same age. At this 9 mm release the partner slows area growth, and the [area still grows](RING_SENSITIVITY.md). These numerical comparisons leave the flow unchanged.

**Measuring the slowing.** When two people trace the same images, keep both outlines and compare their signed positions and net outward flows directly. Look first at opposite vertical differences. A circulation check alone can leave a substantial disagreement unresolved. To turn the observed flow difference into percentage points we used the calibration and reference slowing from the model. In water those would need independent support. Even close agreement could hide a shared error.

The main uncertainty calculation charges an intermediate comparison with the original outline, even when comparing two displaced tracings. Checking the difference directly with its own uncertainty could clarify how much this matters. We still lack measured tracing and shape errors, calibration, noise, timing, tracer slip, wall effects, launch variation and duration. No continuous tolerance or equipment specification follows.

[Calculation and replay](r387/REPLAY.md) · [Frozen plan](r387/PLAN.md) · [Checks and timings](r387/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
