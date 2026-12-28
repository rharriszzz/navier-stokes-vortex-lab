# What could measuring the exact grid offset resolve?

Scientific R425 · Request R426

The [two Narrow records](../r424/REPLAY.md#narrow-examples) can
agree on the sign of the vertical phase difference λ while
using different magnitudes. At half a step they can even have
the same λ. And [witness 7496](../r424/witnesses.csv) uses
−0.0005 µm twice with hidden horizontal alignment. Test how much
the exact value adds. Ruling out a particular witness still
leaves open whether a different one works.

## What stays fixed

Verify 33,257 earlier entries plus the 29 R374 interruption
hashes and reproduce [R424](../r424/REPLAY.md#clean-replay)
in a fresh disk export before new science. Bind this plan and
the inputs. Rebuild all ten R424 tables with 21,008 data rows.
Recover 31,230 order identities, signed links, products, common
numerical assignments, residuals, exclusions and controls.

Keep the ten 9 mm maps, placements, widths, point repeats, both
origins, 0.500 mm pitch and correction, five positions per outline,
traversals, support, decisions and numerical allowances. Preserve
the [two separate problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time).
Keep 1,831 other pairs, two open readings and ten unchanged
originals outside the selected groups. Compare positions on the
same map, then also require both signed changes in circulation.
Reverse the two sides and both signed changes together only for
pairs. Keep identified originals first.

## Calibration and records

Use µm, g = 0, reuse and one stationary grid per explanation.
Round to the nearest index, taking the higher on a tie. Keep
both starting heights and the four signed movements. Spacing δ
is known with 0 < δ ≤ 1. Put h = δ/2. Require one horizontal
phase for the two sides and test both known and hidden alignment.
The centers sit at −s from their local zeros. Calibration reports
a closed interval [a,b] within [−h,h]. Allow the two explanations
to choose their shifts independently inside the same interval.

Require both explanations to use the **same exact value** of
λ = (q − p + h) mod δ − h in [−h,h), where p is the facing
phase and q the far phase. Compare with the [same sign alone](../RING_LAG_SIGN.md)
for every compatible bound |λ| ≤ ν ≤ h. For each sign and ν
also take the union over the exact values of that sign. Check
inclusion in the earlier answer, where it is strict and whether
this affects the least number of counts. Count each comparison
once in a union. Distinguish an impossible report from separation.

Use the same [four choices of reference readings](../r424/REPLAY.md#what-the-record-contains).
Choose no gap counts, lower facing alone, lower facing and upper
far, or all four. Each gap is 1 µm. Do not use unsaved readings,
hidden labels, positions or errors to distinguish records.

## Required checks and stops

Derive necessary and sufficient conditions on δ, a, b and λ.
Include singletons, arbitrarily narrow crossings, both half
shifts, the lag −h, both limits at the wrap and the 0.8 µm
examples. Recover the exact zero shift and zero lag exclusions.
Check where fewer counts suffice and where all four fail.

Independently check the seven geometries, absolute marks, ties,
reversal, feasibility and boundary attainment. Give counts and
disjoint certificates by map and overall, signed and missing
links, worked Narrow examples, a reader, a figure, tables and
tests. Require a clean replay with 2,056 prerequisite tests,
436 earlier products, 13 direct tables and the new evidence.

For production ask whether gap, tilt, circulation and core
profiles repeat across launches at the same age. For measurement
ask what known displacements through the filled tank would
establish near zero and across the half-step wrap. Keep raw
positions. Check drift, horizontal alignment and independent
redrawing separately. Exact λ is a model limit. Infer no
experimental accuracy, probability or equipment tolerance.

Stop at this comparison or earlier at a failed prerequisite or
independent control, lost identity, support or resolution, unresolved
contradiction, resource limit or necessary owner decision. Use disk
scratch, one numerical thread, 1,536 MiB address space and 420 s per
command and phase. No new sample, release, design, placement search,
retuning, added velocity error, noise simulation, outline fit,
evolution, 3D, pressure replay, solver change or qualification,
hardware, FEM or historical allocation. Preserve [R291](../r291/PROTOCOL.md),
the deferred pressure study, volume baseline, full inversion reference,
R323 rejection, both R329 failures and rotating-water stops.
