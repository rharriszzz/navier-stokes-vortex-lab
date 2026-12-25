# What would convince me that a water vortex tightened?

*Project retrospective · 24 December 2026 · Through scientific R376*

**I’d bet on measuring slower spreading in a tank. Brief local tightening looks plausible.** In the [animation](STATUS.md#what-the-current-movie-actually-shows) we prescribe the motion. In water, can stretching make a vortex spin faster and pack the same circulation into less area? How much can we achieve with a given launch, how long does it last and what stops it?

## What changed my mind

In our [20 ms simulation of one ring](docs/physics-first/CONCENTRATION_AND_WATER_STEP.md), the effective area fell **0.54%** inside a circle of radius 4 mm. Some circulation had escaped the circle. Across the whole section the effective area **grew 1.46%**.

For two approaching rings we now trace the area enclosing half of one ring’s original circulation, a measure of its swirl. In [nine constant-density model cases](docs/physics-first/RING_SENSITIVITY.md), the partner slowed spreading on the facing side every time. The area started shrinking in six.

| Gap between core centerlines | Initial area rate (mm²/s) | Slowing relative to isolation (mm²/s) |
|---|---:|---:|
| Ring alone | +8.78 | — |
| 8 mm | −1.38 | 10.16 |
| 9 mm | +0.50 | 8.28 |

At both gaps, stretching narrows the cross section of the [same water](docs/physics-first/RING_EXCHANGE.md). At 9 mm viscosity spreads the rotation fast enough to outweigh that squeeze.

## How careful is careful enough?

With exact readings on an aligned 0.5 mm grid, known outlines and the correct averaging width, we estimated the **slowing** within 1% in [all nine cases](docs/physics-first/RING_MEAN_TRANSFER.md). At [7 mm](docs/physics-first/RING_SLOPE_AXES.md) and [9 mm](docs/physics-first/RING_GAP_POINT.md), one correction for full squares worked at every grid position for widths from a point through 0.5 mm.

At 9 mm [ten spot checks passed](docs/physics-first/RING_GAP_WIDTH.md), yet our error bound allowed 1.00533%. It combined extremes from potentially different grid positions. We kept the threshold, [bounded point readings directly](docs/physics-first/r376/REPLAY.md) and independently checked the arithmetic. The bound fell to 0.98574%. Camera noise and tracing errors remain untested.

## What I’d try in water

I’d [fire each submerged nozzle alone, then both together](docs/physics-first/RING_PREPARATION.md), comparing rings of equal age after detachment. I’d use particle images to measure how much the core varies from launch to launch. [Core size varies with launch conditions](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/interaction-regimes-of-a-vortex-ring-and-an-inertial-particle/30ED9E220F7CBF4D3F0BC3AEF32C3B54). At 8 mm, reducing the modeled core scale from 2.0 to 1.8 mm turns shrinkage into growth.

If the [8 mm rates](docs/physics-first/RING_CONTOUR.md) held for 20 ms, the difference from isolation would reach **2.3%** of the starting area. Shrinkage would be just **0.32%**. We know only the initial rates for the pair. Our solver still misses a [rotating-water accuracy target](docs/physics-first/DISK_MASS_BALANCE.md).

I suspect the [circulation loss and splitting seen in underwater collisions](https://thesis.caltech.edu/1471/) would limit the useful interval. I’d claim [sustained contraction](docs/physics-first/r291/PROTOCOL.md) only if one distinct core retained its circulation, narrowed, stretched and spun faster over at least three consecutive observations, with uncertainty below a quarter of each change. For the illustrative shrinkage, that means resolving the area change to about **0.08 percentage points**.

I’m more skeptical about [driving a severalfold contraction from the walls](PROJECT_TRACKS.md#track-b--physical-realizability-and-boundary-control). We still need a [reliable measurement of how the core responds to one actuator](STATUS.md#the-main-numerical-obstacle-and-what-we-learned-from-it).

[Next calculation](SESSION_HANDOFF.md#next-task) · [Illustrated overview](docs/physics-first/OVERVIEW.md)
