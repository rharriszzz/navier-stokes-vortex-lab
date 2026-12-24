# Does the same velocity grid work for the other releases?

**Scientific R359 · Request R392 · 23 December 2026**

**All eight single changes stayed within 1% at every grid position.** So did the nominal release used for calibration. Changing the gap used the most room. Changing tilt came next. For the changes in circulation and core size the errors stayed below 0.058% of the partner’s initial effect on spreading.

![Point measurements on the same translated grid meet the 1% target in nine modeled releases. Changing gap to 7 or 9 mm brings the result nearest the boundary.](r359/transfer.png)

## What stayed fixed

From a single picture of the water at release, take the flow out through the known outline enclosing half the circulation on the facing side. Subtract the same reading on the far side. Multiply by the [original correction](RING_CALIBRATION.md), about 1.069495. Compare that estimate with the difference in spreading between the pair and an isolated ring.

Use exact point velocities in the symmetry plane on a square grid every 0.5 mm. Slide that grid anywhere, keeping both axes aligned with the laboratory and using the same grid on both sides. Each reading on the outline uses the [nearest four grid lines in each direction](RING_CUBIC.md). No change to the correction or the measurement rule was needed.

| Release | Lower error limit | Upper error limit | Room inside 1% (points) |
|---|---:|---:|---:|
| Nominal | −0.04606% | +0.05594% | 0.94406 |
| Circulation −10% | −0.04585% | +0.05662% | 0.94338 |
| Circulation +10% | −0.04624% | +0.05539% | 0.94461 |
| Core 1.8 mm | −0.04458% | +0.04006% | 0.95542 |
| Core 2.2 mm | +0.00017% | +0.05764% | 0.94236 |
| Gap 7 mm | +0.89627% | +0.97941% | 0.02059 |
| Gap 9 mm | −0.94304% | −0.81922% | 0.05696 |
| Tilt 25° | +0.36222% | +0.47130% | 0.52870 |
| Tilt 35° | −0.57607% | −0.49470% | 0.42393 |

*Positive means overestimating the slowing. Limits include numerical sensitivity and round outward. The room left rounds down. The nominal release has radius 15 mm, circulation 3,600 mm²/s per ring, 2 mm cores, an 8 mm gap and 30° tilt per ring.* [Signed limits and margins](r359/comparison.csv)

The small positive lower limit at 2.2 mm is too close to zero to resolve its sign by the preset rule. Its distance from the 1% target is clear. The table gives conservative limits. It does not locate the exact largest error.

## Why circulation changes so little

Changing both circulations by the same fraction scales the water velocities by that fraction. The outlines enclosing half the circulation stay in the same places. The interpolation, outward flow and corrected estimate all scale together. The reference has an extra contribution from viscosity that stays about 0.000407 mm²/s as circulation changes. This small contribution explains why the percentage errors with [perfect velocity maps](RING_MAP.md) differ slightly. The numerical floors also matter when comparing bounds across releases.

We checked the predictions at fixed grid positions and for the signed changes as the grid slides. All 48 [scaling checks](r359/scaling.csv) agreed within 4.1 × 10⁻¹³ mm²/s. The six new releases also passed 24 [direct measurements](r359/samples.csv) against an independent reconstruction. The largest discrepancy was below 1.56 × 10⁻⁸ mm²/s.

## What could still change the answer

The all-position result uses [mathematical bounds on the represented rims](RING_OFFSETS.md) and numerical checks of geometry, sources and roundoff. These are nine specified releases. Simultaneous changes, intermediate values, rotated grids, uncertain outlines and later times remain open. The earlier [bilinear misses](RING_GRID.md) and the [7 mm miss on the outer outline](RING_MAP.md) stand.

The margin at 7 mm is narrow. A reading averaged over a small patch of water can differ from the velocity at its center. That effect could matter even if we knew the average at every point along the outline.

[Derivation and replay](r359/REPLAY.md) · [Preset comparison](r359/PLAN.md) · [Grid readings](r359/grid_rims.csv) · [One-axis changes](r359/axis_ranges.csv) · [Mixed allowances](r359/joint_rims.csv) · [Checks by side](r359/checks.csv) · [Controls](r359/controls.json) · [Resources](r359/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
