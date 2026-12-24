# R374 · Interrupted during verification

**The last verified comparison is [R373](../RING_TRUE_WIDTH.md).** Do not use the broader result in these working tables as a conclusion. The original seven-hour window has ended. The next task is to resolve the independent synthetic test below. See the [handoff](../../../SESSION_HANDOFF.md#next-task).

## What is saved

* [Plan](PLAN.md), [41 input hashes](inputs.sha256), [calculation](../../../physics_first/ring_slope_axes.py), [driver](../../../physics_first/ring_slope_axes_check.py), [test](../../../tests/test_ring_slope_axes.py) and [partial archive test](../../../tests/test_ring_slope_axes_archive.py).
* Verified 2,109 R339–R373 checksum entries and 464 targeted prerequisite tests. The [R373 replay](../r373/REPLAY.md) had already matched all 18 generated files. R374 measured once in 65.78 s with peak resident memory 439,444 KiB, exit 0, one numerical thread, 1,536 MiB address-space cap and 420 s timeout. [Measurement log](measurement.txt)
* The driver matched R373, checked the 24 circular controls and 336 phase comparisons and rebuilt all 144 earlier derivative observations. The [slopes](slopes.csv) and [width summary](summary.csv) are provisional. The 19 CSVs and controls are a working snapshot. No figure, full archive verification, R374 replay, final manifest or result publication. [Interruption hashes](partial.sha256) identify the starting snapshot for the next session.

## Independent test failure

The command `python -m unittest tests.test_ring_slope_axes tests.test_ring_slope_axes_archive` under the R373 numerical environment ran five new tests. Four passed. The test `ReferenceSlopeTests.test_non_circular_two_direction_terms_and_complete_derivative` failed at line 64 of the saved test. Its strict comparison requires the complete derivative minus the two direct reference terms to lie between the analytic residual limits.

The velocity in the fixture is the seventh power in one coordinate times a shifted cubic in the other. At zero true width, a cubic has no phase variation in the exact reconstruction. The remaining two-direction variation should vanish in exact polynomial arithmetic. In the binary64 fixture, at phase (0.03125, 0.875), the 12-node independent difference for control 0 exceeded the center by 1.19904087 × 10⁻¹⁴ against a radius of 7.97579875 × 10⁻¹⁵. Control 1 also exceeded its radius. At nonzero widths the same probes were enclosed. A fourth power instead of the cubic gave a nonzero interaction inside the limits at both phases and all three sampled widths.

The [last diagnostic](diagnostic.txt) compared 8, 12 and 16 nodes with both expansions for the cubic fixture at zero true width. Forming the centered products directly gave 6.57568337 × 10⁻¹⁷ at that first control in the independent 12-node calculation. This points to cancellation and quadrature roundoff in the subtraction of order-one terms. It does not establish the cause conclusively. No threshold or model data were changed. Keep this case, verify the exact cancellation independently and distinguish numerical integration error from the analytic bound on the represented polynomial. Require a stable direct test of the same bound and an independently checked complete derivative. Stop if a contradiction remains.

## Time and ownership

UTC observations went from 07:53:39 to 16:00:03 on 24 December 2026 across the last diagnostic call. The target was 13:52:14 UTC. The diagnostic finished at 16:00:06 UTC and the clock was confirmed at 16:00:11 UTC. The elapsed gap is unexplained. No continuous computation is claimed during that interval. No new scientific workload was started after the overrun was detected. There are no active task processes or one-use reservations. Local only on PC/WSL2 daisy, rharris, branch research/water-vortex-limits from 88a5fed. R394 remains open and transfer pending.
