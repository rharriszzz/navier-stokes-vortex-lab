# R365 · Direct readings near the predicted extremes

Check R339–R364 hashes and 352 prerequisite tests before measurement. Keep the [R364](../r364/REPLAY.md) releases, exact references, both known half-circulation outlines, fixed K, grid pitch h = 0.5 mm, orientation and common translations and widths.

## Four cases per gap

For each gap use the two placements from [R364 sectors](../r364/sectors.csv) that attain the signed one-axis predictions at full width. The scale 100K/E is negative, so take each maximum for the lower prediction, each minimum for the upper. The integer pairs, in units of 1/32768 of the pitch, are fixed here.

| Gap | Lower x,z | Upper x,z |
|---|---:|---:|
| 7 mm | 17144, 31758 | 956, 15608 |
| 8 mm | 17113, 32023 | 839, 15849 |
| 9 mm | 17082, 32254 | 752, 16020 |

Add two checks at all three gaps with both phases off knots. Take (10001.5, 26431.25) in the same units at w/h = 3/8, and (31937.75, 16955.5) at w/h = 15/16. These are intermediate widths and new placements. No optimization. No claim about achieving a true maximum.

## Direct path and checks

Compute all node means by tensor Gauss integration of the actual Gaussian velocity. Use order 8 for every source setting and compare orders 4 and 6 on the fine source. Check the final two orders against each other and the order 8 nodes against R360 square means by primitive and direct polynomial integration. Require each of the three maximum vector differences below 10⁻⁸ mm/s. Include all three, the analytic order 8 remainder via [R357 derivative bounds](../r357/REPLAY.md#a-uniform-velocity-approximation-on-each-patch) and the length and weight factors in the node charge. Require that charge below 0.00002 mm²/s per rim. Keep the full [R362](../r362/REPLAY.md) independent moment inversion, cell cuts, signed flux and circulation checks, drift and periodicity, both origins, alternate geometry and all R354 refinements, floors and identity gates.

Independent check by the [R363](../r363/REPLAY.md) signed decomposition on both origins. Retain 8 and 12 points per split arc, independent expansion and Gauss integration of the modes. Require final, alternate and origin differences below 0.00002 mm²/s per term. Charge the floor plus these changes. Check the full-width axis predictions against [R364](../r364/ranges.csv) at matching phases within their numerical and knot allowances. Check mixed and constant terms against R363 and each rebuilt total within combined sensitivity and six floors per rim or twelve times upper K for the estimate. Check full inclusion of every direct interval in the R364 bounds. Preserve signs only under the strict quarter-signal rule. Report the margins relative to 1% and the remaining distance to each limit. Respect [R291 limitations](../r291/PROTOCOL.md).

Save evidence, controls, derivation, tests, figure and replay. Disk scratch, one numerical thread, 1,536 MiB address space and 420 s per command. Stop on failed prerequisites or independent controls, lost identity or resolution, unresolved contradictions or resource limits. No new release, search, noise, outline fitting, time evolution, 3D run, pressure replay, solver change or qualification, hardware, FEM or historical allocation.
