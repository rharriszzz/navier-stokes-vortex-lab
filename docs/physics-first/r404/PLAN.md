# How steady must the reference be between tracings?

Scientific R404 · Request R418 · 26 December 2026

## Freeze the comparison

At the first [R402 spacing bound](../r402/REPLAY.md) for each
opposite-group comparison, how large a shift of the reference can
make **both** recorded outline movements agree? Test the two
movements alone, then require both signed circulation changes as
well. Keep the [R403 positions and orders](../r403/REPLAY.md).
A record i → j reports two differences, second tracing minus first,
along the direction of flight. For tracing t = 5f + b report

    facing    q_f + u_f + aₜ
    far       q_b + v_b + aₜ

in µm. Reuse each saved coordinate error (magnitude ≤ h/2) every
time its position appears on that side of the map. Add one shift
aₜ with |aₜ| ≤ g to both sides, the same on every use of t within
the map. For a known original set u₀ = v₀, leave this value free,
allow the same bound g on a₀ and always subtract the original first.
For pairs allow reversal of all reported changes together. Neither
labels nor absolute errors are available to the warning. Leave the
actual outlines, flow, readings of velocity, circulation and slowing
fixed. No distribution of errors.

Verify 13,730 earlier entries and the 29 R374 interruption hashes.
Bind this plan and the earlier inputs. From a clean export verify
1,357 targeted tests, 262 R379–R403 products and 13 direct tables.
Recover the R395 groups, R397 signs, R398–R399 assignments and
exclusions and R400–R403 movements, spacing and first matches.
Keep ten 9 mm maps, five positions, placements, widths, both origins,
point repeats, 0.500 mm pitch and correction, traversals, support,
decisions, numerical allowances and residuals. Keep 1,831 other
pairs and two unresolved original readings outside the groups.

## Predictions and checks

A shift on both sides cancels from spacing. No g can give a match
below the first R402 h. At g = 0 recover R403. At h = ⅓ µm on
Narrow the [earlier differences](../r403/REPLAY.md#two-comparisons-on-narrow)
are both √3/2 − ⅓ µm. Four distinct tracings can jointly supply 4g.
Predict first equality for this order at (√3/2 − ⅓)/4 µm.
A common offset across all tracings cannot help. A repeated tracing
might cancel or contribute twice. Check the known original separately.

For each allowed order collect endpoint coefficients before taking
absolute values. At the first h the spacing equality forces every
contributing coordinate to an endpoint. Check whether any remaining
coordinate can change the difference between records on either side.
Bound the shared residual by the available shift and construct an
attaining assignment. Retain all order ties at the first h before
minimizing g, including ties in g. Carry missing links throughout.

At the first R402 h on each map and across maps, give the first g,
all ties and simultaneous and disjoint maxima. Find the least g
recovering each corresponding R402 maximum. Distinguish a common
h across maps from using each map's own first h. Check every subset
of the small lists of first contacts against the full circulation
families and the forced coordinates. Use combinations of shift
equations for lower bounds. Give one shared assignment per feasible
set, allowing interior shifts. Check matching sizes by equal covers.
Retain any certified gap. Use exact arithmetic in 1 and √3.

Independently recover coverage from the original endpoints. Check
corners, shared terms, orders, ties, cancellation, the Narrow example,
closed bounds, witnesses, exclusions and both earlier limits. Verify
the tables, examples and figure. Supply tests and a clean replay.
Separate producing a repeatable launch at matched ages from measuring
the slowing. Compare recording fixed outlines again with redrawing
them. These finite cases set no camera tolerance or probability.

Stop at this comparison or earlier at a failed prerequisite or
independent control, lost identity, support or resolution, unresolved
contradiction, resource limit or necessary owner decision. Disk
scratch, one numerical thread, 1,536 MiB address space and 420 s per
command. No new sample, release, design, placement search, retuning,
added velocity error, noise simulation, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware, FEM or
historical allocation. Keep the [R291 limits](../r291/PROTOCOL.md)
and all earlier stops.
