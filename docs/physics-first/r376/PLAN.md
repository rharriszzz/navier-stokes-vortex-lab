# R376 · Direct point bound at the 9 mm gap

Keep the [existing release and measurement](../r375/REPLAY.md#keep-the-physical-reference-fixed).
Use actual **point** velocities, the shared aligned 0.500 mm grid, the known
signed half-circulation outlines and the same correction for 0.500 mm
squares. Keep the nominal calibration K, the negative 9 mm effect E and
their full sensitivities. No new positions chosen from the result. The
[R375 transfer](../r375/summary.csv) leaves the lower test open. Bounding
point values directly avoids pairing unrelated extremes of the value and
the derivative. The [four point measurements](../r375/comparison.csv)
are checks, never estimates of a global extremum.

1. Verify the 2,309 R339–R375 checksum entries, 29 R374 interruption
   hashes, 499 prerequisites and immediate inputs. Rebuild the R364 full
   endpoint and check the R375 represented derivative, its sign, charges
   and agreement with the point polynomials before using either.
2. Evaluate [R369 modes](../../../physics_first/ring_width_modes.py) at
   true squared width zero. Use assumed endpoint 1 on **both** axes.
   The first four errors must be 0, 0, −2/75, 0. Check all 32 exact rows
   against R373 after removing the ideal value. Derive the point version
   of the fourth-power error and check the cubic, quartic, mixed, drift,
   affine and seam controls for both orientations.
3. Rebuild the [signed constant and mixed bound](../r369/REPLAY.md),
   [two signed axis responses](../r370/REPLAY.md) and [chord allowance](../r371/REPLAY.md)
   at point width. Use both origins, independent local projections and
   moment inversion, order 32, 16,384 moment samples, 8,192 spectral
   samples, 65,536 angles and 32,768 phase knots. Keep the displaced
   and refined rules. Recompute all slopes, curvatures and seam jumps.
   Check angles near turns and wrap, the eight preset phase pairs and the
   four frozen R365 sites by split integration at orders 8 and 12. Check
   both nearest knots and chords, drift and integer relabeling. Retain
   all final changes, the larger subtotal plus origin shift and each
   0.00002 mm²/s floor. Use outward sums and verify against exact totals.
4. Repeat only the four direct point measurements. Compare node digests,
   original integration records, signed components, both origins, net
   fluxes and percentage intervals. Charge new value discrepancies
   separately. Subtract the sides at common shifts before taking extrema.
   Include the uniform spatial remainder once on each value bound.
5. If justified, apply monotonicity to the **represented polynomial**
   at fixed phases and use the point lower and original full-square upper
   limits with their own sensitivities. Keep the R375 validation charge.
   Check both signed margins with both strict asymmetric quarter tests
   in exact arithmetic. Report a loose limit as inconclusive. Only a
   resolved negative direct margin establishes a measured miss. Keep
   all earlier outcomes and the [R291 restrictions](../r291/PROTOCOL.md).
   Save the evidence, regression tests, figure and byte replay.

Stop after this comparison or on a failed prerequisite or independent
control, lost identity or resolution, unresolved contradiction, resource
refusal or necessary owner decision. Use disk scratch, one numerical
thread, 1,536 MiB address space and 420 seconds per command. No new
release, search, noise, outline fitting, time advance, 3D run, pressure
replay, solver change or qualification, hardware, FEM or historical allocation.
