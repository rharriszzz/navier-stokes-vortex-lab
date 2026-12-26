# Can one misplaced outline spoil the measurement?

**Scientific R385 · Request R410 · 26 December 2026**

**Yes.** At a 9 mm gap, moving just one outline by 1 µm put **40 of 80 estimates** outside 1% of the partner ring’s initial slowing of spreading. Even with one outline exactly right, the direction of the error in the other one mattered on all ten modeled velocity maps.

- Moving only the **facing** outline left or down missed on every map. Right or up passed.
- Moving only the **far** outline right or up missed on every map. Left or down passed.

The two outlines surround cross sections of the **same ring**. One faces the partner and the other lies on the far side. We measure net outward flow across each outline, subtract the far reading from the facing reading and apply the [same calibration](RING_CALIBRATION.md). This subtraction explains why moving one trace left has the opposite effect to moving the other left.

![Rows give the facing shift and columns give the far shift, ordered down, left, fixed, right and up. Every cell above the diagonal has ten misses and every cell below has ten passes. Both down and both left each have one unresolved case. A worked example shows how a second error can hide the first.](r385/pairs.png)

## How two wrong positions can give a good estimate

Take the point reading at the grid placement called **Lower**. The partner slows spreading by [8.28126 mm²/s](r349/rates.csv). Even with the original tracings we underestimate this by 0.97719%, close to the 1% limit.

| Facing shift | Far shift | Estimated slowing (mm²/s) | Change in error (points) | Error in slowing | Decision |
|---|---|---:|---:|---:|---|
| Fixed | Fixed | 8.200337 | 0.000000 | −0.977185% | Pass |
| Left | Fixed | 8.166853 | −0.404328 | −1.381514% | Miss |
| Fixed | Down | 8.255241 | +0.662997 | −0.314188% | Pass |
| Left | Down | 8.221758 | +0.258669 | −0.718517% | Pass |
| Right | Down | 8.288721 | +1.067284 | +0.090099% | Pass |

Each move is 1 µm. The table rounds each number separately. [All estimates and numerical intervals](r385/summary.csv) · [Contributions from each trace](r385/cancellation.csv)

**One tracing error can offset the other.** Moving the facing trace left makes the estimate too low. Moving the far trace down as well brings it back inside the limit. Of the 98 passes with both outlines shifted, **58** hide a resolved miss from one of the two moves alone. This includes all 38 passes for equal shifts and 20 passes for shifts on different axes.

**Both shifts can offset the original underestimate.** In the last row both moves increase the estimate. Together they change the error by more than one percentage point, yet the final estimate is only 0.09010% high. **Another 30 of the 98 passes** have a change larger than one point even after allowing four times the uncertainty in that change. Each move alone passes in those 30 cases. A good final estimate gives little assurance that either trace is in the right place.

## Which direction matters more?

On these maps a vertical shift alone changes the error by about **0.66 to 0.69 percentage points** in magnitude. A horizontal shift alone changes it by **0.38 to 0.41 points**. Even allowing four times the numerical uncertainty, every vertical change exceeds 0.655 points and every horizontal change stays below 0.408 points. For **all 80 pairs on different axes**, the verdict matches that of the vertical shift alone.

Across the whole figure, read both axes in the order **down, left, fixed, right, up**. If the facing shift comes earlier in this list than the far shift, all ten estimates miss low. If it comes later, all ten pass. Along the diagonal the two changes mostly cancel. The [two unresolved equal shifts](RING_OUTLINE.md) remain open at Lower with point readings. This ordering describes just the five tested positions on each outline.

| Tracings on the fixed velocity map | Pass | Miss | Unresolved | Total |
|---|---:|---:|---:|---:|
| Both fixed | 10 | 0 | 0 | 10 |
| Facing moves alone | 20 | 20 | 0 | 40 |
| Far moves alone | 20 | 20 | 0 | 40 |
| Different axes | 40 | 40 | 0 | 80 |
| [Equal nonzero shifts](RING_OUTLINE.md) | 38 | 0 | 2 | 40 |
| [Opposite shifts](RING_OPPOSITE.md) | 20 | 20 | 0 | 40 |
| **All pairs** | **148** | **100** | **2** | **250** |

The 160 new comparisons cover the shifts of one trace and the shifts along different axes. The remaining 90 checks recover earlier results, counting the original reading once per map. These are counts of deliberately chosen cases. They give no probability of a measurement error in water.

## How much depends on the numerical uncertainty?

The main calculation uses the same velocity readings before and after each move. It keeps the original uncertainty, charges each changed section separately and allows no reduction of those costs when their effects cancel. The [strict tests](r385/conditions.csv) require more than four times the numerical uncertainty to decide on which side of a limit a result lies.

A second calculation allows unrelated numerical errors in the weights before and after each move. It gives the same central estimates with wider intervals. For one trace moving alone, **31 pass, 17 miss and 32 remain unresolved**. All ten facing-down misses and seven of the far-up misses survive. For all 250 cases this calculation gives 41 passes, 35 misses and 174 unresolved. No resolved decision reverses. [Both calculations by pair](r385/pairs.csv) · [How the uncertainty is carried](r385/REPLAY.md#keeping-the-numerical-uncertainty)

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt, circulation and core size repeat at the same age after launch. In the [9 mm model](RING_SENSITIVITY.md) the half-circulation area grows at 0.499 mm²/s with the partner and 8.780 mm²/s in isolation. The partner slows the growth. Shifting the tracings leaves both rates unchanged.

**Measuring the slowing.** Have two people or methods trace both sections independently on the same images. Keep the velocity map fixed. Compare the signed horizontal and vertical offsets of each trace, their average and their difference. I would check the relative vertical position first for equal-sized errors. Getting just one trace right can still leave a miss. Agreement between tracings can also hide an error they share.

One micrometre is a test displacement, 1/500 of the 0.500 mm grid pitch. These ten measurements at four grid placements establish no continuous tolerance or camera requirement. We still need data on actual tracing errors, shape, calibration, timing, noise, tracer slip, wall optics, launch variation and duration. The calculation covers the instant of release.

[Calculation and replay](r385/REPLAY.md) · [Frozen plan](r385/PLAN.md) · [Checks and timings](r385/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
