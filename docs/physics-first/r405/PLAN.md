# Which tracings match first if we halve the reference shift?

Scientific R405 · Request R419 · 26 December 2026

## Question and fixed inputs

Find the smallest allowed reference shift g per tracing at which a
record from one group can look identical to one from the other, as
the allowed error h/2 per saved coordinate varies. Reverse the question
for any specified g. In particular fix g at half the first shift
[P = (3√3 − 2)/24 µm on Narrow](../r404/REPLAY.md#the-narrow-matches).
Which records meet first? A first match concerns one comparison at a
time. Include every tie. Count neither simultaneous nor disjoint maxima.

Keep the [R404 recording rules](../r404/REPLAY.md#the-two-recorded-movements).
At each tracing t = 5f + b the recorded facing and far coordinates in µm are

    q_f + u_f + aₜ       q_b + v_b + aₜ.

The five positions project along flight to 0, −½, ½, −√3/2 and √3/2.
Reuse each u and v within its side of a map, |u|, |v| ≤ h/2. Reuse
a single shift |aₜ| ≤ g for both sides everywhere t appears on that
map. For a known original retain u₀ = v₀ free within the bounds and
a free bounded a₀. Take each movement as the second position minus
the first. Compare both signed movements alone, then also require
both signed circulation changes to agree. Reverse all signs together
only for pairs. The warning sees neither the labels nor the errors.
No error distribution. Hold actual outlines, flow, sampled velocities,
circulation and slowing fixed.

Verify 14,448 earlier entries and the 29 R374 interruption hashes.
Bind this plan and earlier inputs. In a clean export check 1,385
targeted tests and reproduce 272 R379–R404 products and 13 direct
tables. Recover the R395 groups, R397 signs, R398–R399 assignments
and exclusions and R400–R404 spacing, movements, shifts and first
matches. Preserve the ten 9 mm maps, five positions, placements,
widths, point repeats, both origins, 0.500 mm pitch and correction,
traversals, support, decisions, numerical allowances and residuals.
Keep 1,831 other pairs and two unresolved readings outside the groups.

## Predictions and tests

A common shift cancels from spacing. At each first spacing bound
expect R404, and with zero shift expect R403. Expect the first h
for pairs with circulation at g = P/2 to lie between ⅓ and ½ µm.
The two previous answers alone need not identify the winner.

Collect the two movement differences by distinct saved coordinate
and by tracing. Derive necessary and sufficient inequalities by
projecting their allowed errors along each relevant direction.
Handle shared centers, repeated endpoints, absence of a coefficient
and interior errors explicitly. Construct assignments and certify
exclusions with exact arithmetic. Compare all orders without mixing
signs. Derive the least g at each h and the first h at each g.
Find all changes of formula and of the attaining orders, including
at isolated points, jumps, flat portions, coincident limits and
absent links. Include each map and the earliest match anywhere on
one map, for each reference and each test. Do not interpolate the
earlier results.

Independently rebuild the allowed regions from the original positions
and signed records. Check all orders, interval coverage, assignments,
exclusions, endpoints, constant offsets, both earlier limits and the
P/2 example. Retain any certified gap. Supply tables, examples, a
figure, tests and a clean replay. Ask separately about repeating
the launch at matched ages and measuring the slowing. Distinguish
drift of the visible reference, recording a fixed outline and
redrawing it independently. No camera tolerance or failure rate follows.

Stop at this comparison or earlier on a failed prerequisite or
independent control, lost identity, support or resolution, unresolved
contradiction, resource limit or necessary owner decision. Use disk
scratch, one numerical thread, 1,536 MiB address space and 420 s per
command. No new sample, release, design, placement search, retuning,
added velocity error, noise simulation, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware, FEM or
historical allocation. Keep the [R291 limits](../r291/PROTOCOL.md)
and all earlier stops.
