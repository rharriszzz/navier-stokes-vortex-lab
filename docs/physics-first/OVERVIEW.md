# Can one vortex ring make another tighten?

*Project overview · [What a picture can miss](WHAT_A_MAP_MISSES.md) · Detailed studies through [scientific R440](RING_FINE_VIEW.md) · [Next task](../../SESSION_HANDOFF.md#next-task)*

[Results so far](#what-we-have-learned) · [How far we have to go](#how-far-are-we-from-doing-this-in-water) · [What might go wrong first](#what-might-go-wrong-first) · [Measurement goal](#what-we-want-to-measure-next) · [Long-term goals](#what-would-count-as-success) · [Illustrated studies](#the-same-ring-gave-us-two-answers)

A short pulse of water from a submerged nozzle can form a loop of spinning water, much like a smoke ring in air. Slice across the loop and you can see its **core**, the region where most of the rotation takes place. Viscosity spreads that rotation out. Stretching a length of the loop can pull it into a narrower core and make the water spin faster.

**[What can a picture of a vortex miss?](RING_SQUARE_FLUX.md)** A wave can cancel in every square we measure while it carries water across a core’s outline. In the [9 mm example](RING_VELOCITY.md#which-reading-leaves-the-least-room), a speed difference below 0.898 µm/s on the measured patches can use up the remaining numerical margin. All 220 velocity averages and the circulation stay unchanged. We don’t know whether the tank allows such differences. [See the wave and the local example](r439/square_flux.png).

**[The 2026 literature](../literature/2027-01-01/README.md) adds a warning about measuring a core.** In an idealized inviscid [ring collision](../literature/2027-01-01/WATER.md#a-ring-that-gets-thinner-and-loses-circulation) spin intensifies while the wake takes more of the circulation. Track how much of the original circulation remains in the section, including when its contour first stops closing. To produce the rings, check repeatability at the same age. [The new wall controls](../literature/2027-01-01/WATER.md#which-wall-inputs-do-the-proofs-use) can vary over a whole patch. The papers leave the capabilities of a real port open.

## What we have learned

**A second ring can reverse the initial spreading in our constant-density model.** We have yet to establish how long the effect lasts or demonstrate it in a tank.

The project began with an [animation](../../STATUS.md#what-the-current-movie-actually-shows) in which we prescribed how the water moved. To find out what the water would do on its own, we simulated [one freely moving ring](#the-same-ring-gave-us-two-answers). After 20 milliseconds it looked thinner from one direction, yet its effective cross-sectional area had **grown by 1.46%**. The ring had flattened.

For two rings we asked a more specific question. On the side facing the other ring, how much area does it take to enclose **half the original circulation**, a measure of the swirl? We compared each launch with the same ring released alone.

| Modeled release | Initial change in that area | What happens at first |
|---|---:|---|
| Ring alone | +8.78 mm²/s | Rotation spreads out. |
| Second ring 8 mm away | −1.38 mm²/s | Stretching wins and the area shrinks. |
| Second ring 9 mm away | +0.50 mm²/s | The area still grows, much more slowly. |

The two paired releases differ by just one millimetre in the distance between the core centerlines. At 9 mm the partner reduces the growth rate by **8.28 mm²/s**, leaving **0.50 mm²/s** of growth. That is why measuring a large slowing alone cannot tell us whether the core shrinks. Across [nine launch conditions](RING_SENSITIVITY.md), the partner slowed spreading every time and reversed it in six cases.

## How far are we from doing this in water?

**We know enough to propose a test. We don’t yet know whether we can sustain the effect.** We followed [one simulated ring for 20 milliseconds](RING_EVOLUTION.md). For the pair we have calculated rates at only one instant. We have yet to reproduce the launch in a tank or establish how much the core can tighten and for how long.

We want to see **the same segment of spinning water stretch lengthwise, narrow across its width and spin faster**. In the [proposed experiment](RING_PREPARATION.md), pistons would push water through two submerged nozzles aimed 60° apart, then stop. After the rings detach and the return flow dies away, the water has to do the stretching on its own. The launch speed and energy look plausible. The hard part is getting the desired gap, angle, core size and circulation all at once.

I’d look for three results, in order.

1. **A repeatable difference from one ring alone.** At an 8 mm gap the partner changes the initial area rate by [10.16 mm²/s](RING_CONTOUR.md), from +8.78 to −1.38. The slowing is over seven times as large as the net shrinkage. I’d compare single rings with pairs at both 8 and 9 mm. Seeing slower spreading at both gaps and shrinkage only at the smaller one would be a particularly telling result.
2. **Sustained tightening.** Even at 8 mm, [one width starts growing](#does-a-smaller-area-mean-a-narrower-core-in-both-directions) while the other shrinks. Since [water crosses the outline](RING_EXCHANGE.md), we need to track the same water over time, measure circulation independently and check [both widths and the area](#what-would-count-as-success).
3. **A limit we can explain.** Once we can repeat the effect, vary one launch condition at a time and measure how much further the core narrows and for how long. Compare that with a separate test in which moving walls or balanced pump ports keep supplying energy. Record the work they do. Applying a chosen force at every point inside the water would bypass the very problem we want to solve.

**How much harder would it be to shrink the radius severalfold?** In a [separate calculation for a straight vortex](README.md#dimensional-estimates), the stretching rate needed just to hold the radius of fastest swirl steady is about 0.05 per second at 10 mm, 0.56 at 3 mm and 5 at 1 mm. Holding a tenth of the radius takes [100 times the stretching rate](README.md#reference-b--what-stretching-would-have-to-supply) in that model. These are three hypothetical flows. We have yet to show a way to get from one to the next.

Our [measurement study](#what-we-want-to-measure-next) tackles one measurement problem in the first test. Predicting how long the pair can tighten is a separate challenge. Our [rotating-water calculation](DISK_MASS_BALANCE.md) still misses an accuracy target for the rate of spin. We need to resolve that error and [check one ring in three dimensions](RING_EVOLUTION_DESIGN.md#qualification-before-a-pair-run) before trusting a prediction for two.

## What might go wrong first?

**My first concern in the lab is getting the same rings twice.** If we can do that, I’d expect to see slower spreading. I’m much less confident that we could resolve sustained tightening.

| Possible obstacle | Why it matters | How we could tell |
|---|---|---|
| Variation between launches | At the same 8 mm gap, [reducing the starting core scale from 2.0 to 1.8 mm](#how-much-does-the-release-matter) turns shrinkage into growth. | Compare actual shapes and strengths at the same age, even when the pistons repeat their strokes exactly. |
| Measurement error | If the 8 mm starting rate lasted 20 ms, the area would fall by only [0.316%](RING_CONTOUR.md#how-small-is-the-signal). The [single ring](#a-first-rate-can-overstate-the-final-change) shows how quickly rates can change. | For that illustrative signal we’d require uncertainty below 0.079 percentage points. Check known displacements through the tank, then compare independent views and tracings. |

**If the 8 mm pair does tighten, I’d bet on the core flattening and losing circulation or splitting before its radius falls severalfold.** The opposite changes in the two widths are one reason. Another is that [Schatzle observed circulation loss and splitting](https://thesis.caltech.edu/1471/) in underwater collisions, though the ratio of circulation to kinematic viscosity was about half [our proposed value](RING_PREPARATION.md#from-a-nozzle-setting-to-a-measured-release). If one intact core instead starts widening while retaining its circulation, I’d check whether viscosity has overtaken the stretching.

**I’d put cavitation lower on the list for this launch.** A [straight-core estimate](RING_PREPARATION.md#motion-pressure-and-available-energy) gives a pressure drop of about 57 Pa. At 20 °C it takes about 99,000 Pa to get from one atmosphere down to [water’s vapour pressure](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=4&Type=ANTOINE&Plot=on). We still need the local absolute pressure during the encounter. Even a centimetre of depth changes the reading by about 98 Pa. If we can’t establish that the pressure stays above the local vapour pressure, or if bubbles appear, we stop extrapolating from a [liquid-only model](PHYSICAL_MODEL.md).

**With continued driving, I’d first suspect the apparatus.** Can a wall or pump deliver enough stretching at the core within its limits on motion, power and response time? Compare its measured motion under load with the response of the water on the same clock. Any feedback would have to work with [real camera and sensor delays](../../CONTROL_RESEARCH_ROADMAP.md#10-sensor-model-and-estimator). If the core responds strongly and repeatably, look again at stability, local pressure, sound and heating as the drive increases.

For each test, record the last clear observation of tightening and the first sign of trouble, with elapsed time, core size, circulation, speed, pressure and input energy. If the timing uncertainties overlap, leave the order open. A camera losing sight of the core gives us a measurement limit. A clear reversal in a still-visible core tells us something about the water.

## What we want to measure next

Can we estimate the slowing from **one map of water velocities**? We compare the sides of the ring facing toward and away from its partner. With [known outlines and ideal velocity readings](RING_MEAN_TRANSFER.md), a calibrated estimate came within 1% of the modeled slowing in all nine releases. In a real image, two people might draw the outlines differently.

**Even on agreed outlines**, the [Lower placement with 0.500 mm squares](RING_SQUARE_FLUX.md#what-stays-fixed) leaves 0.05817 percentage points before the strict limit. An independent bound on how quickly the difference between possible fields varies could protect that margin. Sliding the same windows over a wave of exactly their width still averages away a full period. The true slowing could also change.

**What if a second view resolves quarters?** Keep the original estimate. Suppose two possible velocity fields agree on all 220 original vector averages. With [four smaller squares per reading](RING_FINE_VIEW.md), exact agreement on all 880 new averages cuts the upper bound on hidden outward flow roughly in half. We still need an independent limit on how quickly the velocity difference varies. At a spatial slope of at most 0.001 s⁻¹, a difference of at most 0.0814896 µm/s in every finer mean protects the remaining margin. At 0.009 s⁻¹ even exact agreement leaves the question open. One shorter wave disappears within **every quarter**. [See both waves](r440/fine_view.png) · [Next, check variation along each axis](../../SESSION_HANDOFF.md#next-task)

Imagine tracing the same outlines twice. In one pair of drawings both estimates come within 1% of the modeled slowing. In another, no one value of slowing could put both estimates within 1%. If these pairs can leave exactly the same saved measurements, we can’t tell them apart.

The vertical scales on the facing and far sides can be slightly offset. [A reading of zero](RING_LAG_PLAN.md#a-reading-of-zero) can hide tiny offsets in opposite directions. A separate check rules out that explanation if it gives the correct direction all the way down to zero. Other offsets with the same sign can still fit the drawings. The useful question is whether **the same two offsets can explain both observations**.

**What to save.** On ten modeled maps with a 9 mm gap, keep the two starting heights, four signed movements and the changes in circulation on both sides, including their signs. That leaves three comparisons, one on each of the maps called Narrow. On the 0.8 µm grid, count steps in the 1 µm gaps below and above each reference center. Choose which counts to keep before seeing the offset reading. Each center can be displaced by −s from its local zero.

| Range of s (µm) | Largest true offset magnitude | What works for every reading if the sign is reliable? |
|---|---:|---|
| −0.35 to −0.25 | 0.25 µm | Save all four counts and check the sign separately. Reading error may reach **0.025 µm**, including equality. |
| −0.001 to +0.001 | 0.20 µm | Save lower facing and upper far and check the sign. These two counts suffice at every reading error from 0 to 0.4 µm. |

In the first case the sign alone and a reading with any positive error each leave all three comparisons ambiguous. At any radius above the limit, all three comparisons can again match. At 0.0255 µm the reason is easy to see. Two negative offsets, −0.2005 and −0.1495 µm, can both read −0.175 µm. In the second case one count can still match even with an exact reading. With positions alone and unknown horizontal alignment, all four counts can fail in both examples.

**What if the instrument can’t tell which scale leads near zero?** In [both examples](#what-if-the-direction-is-unresolved-near-zero), even the smallest positive reading error can then leave all three comparisons ambiguous. An exact reading preserves the four-count and two-count answers. These are results for the modeled records. We have no measured camera accuracy in water.

There are still useful choices. For any positive bound on the true offset, with both signed changes, a shift range from 0 to +0.2 µm needs no counts. A range from −0.2 to 0 µm needs only lower facing. The [count table](r429/REPLAY.md#all-ten-maps) gives the other ranges.

**What can we conclude from one reading?** In the second example an [unresolved direction](#what-can-one-calibration-report-tell-us) can still come with a reading that rules out every match. Which counts we actually saved matters. The [two edges](#what-if-the-two-edges-are-at-different-distances-from-zero) need not be equally far from zero. [Equal and opposite calibration steps](#what-if-we-can-only-bracket-the-calibration-steps) can settle the question even when we know only a range for each edge. In both original examples [any positive allowance for unequal steps](#how-closely-must-the-two-steps-agree) removes that guarantee. Other calibration readings can give a positive margin.

**Why keep the positions as well as the distances?** When every displacement starts from [one physical zero](#did-the-reference-stay-at-the-same-zero), we can test whether a single position explains all the observations. In one example this reduces the requirement from four saved counts to one. Keep the endpoint positions and the time of every zero check.

**Why keep the order?** A reference can move and return by the last check. In [a five-check example](#could-the-zero-move-and-come-back), the same observations can call for one count or four depending on which comes third.

**Why keep the source of each error?** In [that same record](#what-if-every-zero-reading-shares-one-error), one fixed end check can help us interpret the middle reading if both readings share an unknown scale offset. Let the two offsets vary independently and the number of counts we need rises from one to four.

**Which scale located the endpoints?** A displacement cancels from a difference if both positions use the same scale. But an independent reference may limit where the zero can actually be. In [two examples](#which-scale-located-the-endpoints) that distinction decides whether one count suffices or we need four, even when the possible motions agree exactly.

[Next task](../../SESSION_HANDOFF.md#next-task) · [Reliable sign](#when-do-we-need-both-measurements) · [Unresolved direction](#what-if-the-direction-is-unresolved-near-zero) · [Research milestone](../../PROJECT_DIRECTION.md#when-to-update-main)

## What would count as success?

We want to measure **how small a coherent core gets, how long it stays narrow and what limits it**. To [claim sustained contraction](r291/PROTOCOL.md), we would need to see a segment stretch and spin faster while retaining its circulation. The effective area and the radii enclosing fixed fractions of the starting circulation must fall, and the two widths must support that interpretation. The evidence must persist for at least three consecutive observations, with uncertainty below a quarter of each claimed change. If the core splits, we stop reporting one width for it.

The first experimental goal is to measure slower spreading against a matched single ring. Longer term, we want to compare [freely moving rings](INTERACTING_VORTICES.md) with flows driven by [moving walls, pumps or ports](../../PROJECT_TRACKS.md#track-b--physical-realizability-and-boundary-control). How much further can the core tighten for a measured input of energy?

For ordinary water near 20 °C and atmospheric pressure, we want to identify **which limit comes first and at what size, speed and pressure**. Viscosity may win, the core may break up, or low pressure may allow vapour bubbles to form. The [full water model](PHYSICAL_MODEL.md) must also account for compression, sound and heating. A measured limit would be a useful result even if sustained tightening proves unreachable. We make no claim about a mathematical singularity.

## From the model to the tank

- **Producing the flow.** Can we [repeat a launch](RING_PREPARATION.md)? We would fire each nozzle separately and then both together. Compare tilt, circulation and core profiles at the same age, plus the gap in paired runs. At an 8 mm gap, [reducing the core scale from 2.0 to 1.8 mm](#how-much-does-the-release-matter) reversed the predicted shrinkage.
- **Measuring the flow.** Use known displacements through the filled tank to check the sign separately from the reading. Approach zero and the half-step wrap from both directions and mark where the sign is uncertain. Keep the raw positions and both ends of each calibration interval. Check drift, horizontal alignment and independent tracings separately. [Open questions about the apparatus](../../PROJECT_DIRECTION.md#what-is-hardest-to-do-in-water)
- **Predicting duration.** Our calculations reproduced [sound propagation](LIQUID_IMEX.md) and [viscous slowing between layers](VISCOUS_WATER_2D.md) in simpler tests. In [rotating water](DISK_MASS_BALANCE.md), the error in how quickly the water gained or lost spin exceeded our tolerance. Before following the pair in three dimensions, check one ring against the existing reference and account for pressure, circulation, momentum and energy. Compare the pair and the isolated control at equal ages as grid spacing, time step and launch conditions vary.

The studies below explain how we arrived at these tests. [Why the solver checks matter](#why-we-tested-water-that-moves-in-a-straight-line) · [Earlier project assessment](../../PROJECT_ASSESSMENT.md) · [Repository guide](../../README.md)

## The same ring gave us two answers

![Cutaway of a simulated vortex ring at 20 milliseconds. Its minor width fell 2.94%, its major width grew 6.10% and its effective area grew 1.46%.](../figures/ring-section.png)

*We cut away a quarter of the simulated ring to show its core. Orange marks the strongest local rotation. The ring itself remained intact. The percentages compare the full cross section with its shape at release.* [How the figure was made](#about-the-figure)

We followed one ring for 20 milliseconds in a viscous, constant-density simulation using water properties at 20 °C. The ring started with a radius of 15 mm and a characteristic core radius of 2 mm. Its strongest rotation traveled **1.63 mm**. [Single-ring calculation](RING_EVOLUTION.md)

To tell whether the core tightened, we measured how much area its rotation occupied. The key quantity is *circulation*, a measure of the total swirl through a cross section. If the same circulation packs into less space, the effective area falls.

| Where we measured | Change in effective area after 20 ms |
|---|---:|
| Inside a 4 mm radius following the strongest rotation | −0.54% |
| Across the full section | +1.46% |

Some circulation crossed the edge of the smaller measuring circle. Once we accounted for it, the apparent contraction disappeared. **The ring flattened and spread.** A second useful check was to ask how large a circle we needed to enclose half the original circulation. It grew for every choice of center we tested. [Measurements, uncertainty and the missing circulation](CONCENTRATION_AND_WATER_STEP.md)

## Two rings give us a testable prediction

Picture two submerged nozzles aimed so that the rings approach at a 60° angle. We would observe them after the pistons have stopped and both rings have detached. The near sides of the rings interact first. We can compare them with the far sides and with a single ring of the same age.

In the [proposed experiment](RING_PREPARATION.md), each ring has a 15 mm radius, a 2 mm core scale and circulation of 0.0036 m²/s. The calculation predicts a striking sensitivity to the closest distance between the two core centerlines.

| Initial gap | Initial rate of change of local rotation at the facing peak |
|---|---:|
| 8 mm | +0.142 per second |
| 9 mm | −0.069 per second |

Moving the rings just **one millimetre** farther apart reverses the prediction. These are calculated rates following the water at release. At the smaller gap, even if the initial rate persisted for 20 milliseconds, the increase would be only about **0.28%**. That gives us a concrete accuracy requirement and a reason to measure the actual release geometry. [Local rates](RING_SECTIONS.md) · [Design for the first 20 milliseconds](RING_EVOLUTION_DESIGN.md)

## A circle small enough to separate the rings

Take a circle on the near side of one ring. Carry its center with the water and adjust the radius to keep enclosing half the original circulation. At release the radius is about 1.668 mm. We calculated how fast that radius starts changing.

| Other ring | Initial change in radius |
|---|---:|
| Absent | +0.840 mm/s |
| 8 mm away | −0.123 mm/s |
| 9 mm away | +0.055 mm/s |

Viscosity spreads the rotation at almost the same rate in all three cases. At 8 mm the flow draws rotation inward fast enough to overcome that spreading. At 9 mm it offsets about 93.5% of the spreading. Circles enclosing 25% and 75% of the original swirl agree on the signs. We used a constant-density model at the instant of release. [Rates, figure and uncertainty](RING_RADIUS.md)

## Letting the boundary change shape

We can trace a line through points with the same rotation through the section and adjust that value until the line encloses half the original swirl. This avoids choosing where to center a circle. At release the enclosed area is about 8.73 mm². With the closer partner, the inward flow overcomes viscous spreading. At 9 mm it cancels about 94% of that spreading. [Area rates and checks](RING_CONTOUR.md)

![In the facing plane a white curve encloses half the original circulation around the left peak. The area starts growing in isolation and at 9 mm and shrinking at 8 mm.](r339/area.png)

## Can we compare two sides of the same ring?

The other ring affects both sides. At 8 mm the far side spreads at **8.12 mm²/s**, a little slower than the **8.78 mm²/s** of a ring alone. Comparing the facing and far sides catches 93.50% of the partner’s effect. At 9 mm it catches 92.68%. Keep the isolated ring for a precise comparison. [Where the missing share goes](RING_SIDES.md)

![Overhead view of the two sections and the share of the initial slowing missed by using the far side as a control at 8 and 9 mm.](r351/sides.png)

Multiplying the difference between the facing and far rates by **1.06949** compensates for the missing share at the nominal 8 mm gap. We used the same factor in eight other releases. The largest half-circulation error fell from 7.32% to 0.88% of the partner’s effect. The correction overshot at 7 mm and fell short at 9 mm. [What happens when we change the release](RING_CALIBRATION.md)

## Can we use a single picture of the flow?

Suppose we know the outlines on both sides and the water velocity along each one. Add the flow outward around each outline and subtract the flow inward. Compare the two net flows with the same correction as before. This leaves out a small difference in how fast viscosity spreads rotation on the two sides.

At half circulation the largest error in the eight other releases was **0.938% of the slowing**. On a wider outline enclosing 75%, a 7 mm gap gave too much slowing by **1.356%**. At the nominal far outline the inward and outward flows almost cancel. [One map at release](RING_MAP.md)

![Errors for the eight changes in release conditions. All half-circulation results fall inside 1%. The widest outline at 7 mm falls outside.](r353/map.png)

**Position matters when velocity is sampled on a grid.** At the 7 mm gap, sampling every 0.25 mm and using four nearby points gave 1.008% too much slowing. Moving the grid by half a cell in both directions reduced that error to 0.930%. A 0.125 mm grid met the 1% target for all twelve combinations of gap and placement tested. [The effect of grid spacing](RING_GRID.md)

**The same grid can give a more accurate reading.** With sixteen nearby readings and cubic interpolation, even the 0.5 mm grid met the 1% target at the four placements and three gaps tested. The largest error fell from 1.276% to 0.968%. [When a closer reading removes a cancellation](RING_CUBIC.md)

**Moving the grid by eighths of a cell** gave us 64 placements at each gap. All 180 new comparisons passed. With the grid axes fixed, the effect of moving along both axes was close to the sum of the two separate changes. [Where an offset matters most](RING_PHASE.md)

**Moving both axes together** adds an interaction beyond summing their separate changes. On the 0.5 mm grid our [interaction bound](RING_MIXED.md) at 7 mm uses at most 0.00968 of the 0.03002 percentage points of observed margin, including numerical sensitivity. It covers arbitrary translations on the represented rims.

**The grid can start anywhere** at each of the three gaps. Sampling horizontally and vertically changes the estimate in opposite directions. We [bounded both contributions](RING_OFFSETS.md) including what could happen between samples. The 0.5 mm cubic grid stays within 1% for every translation on these known half-circulation outlines. The least room is at 7 mm, only 0.02059 percentage points.

**The point grid worked across all nine releases.** We kept the calibration fixed and [checked each change separately](RING_TRANSFER.md). The gap changes brought the estimates closest to the 1% boundary. Tilt changes stayed within 0.577%, and changes in strength or core size stayed within 0.058%.

**The area of a reading matters.** When a 0.5 mm square is centered exactly on each point of the outline, [averaging within the square](RING_AVERAGE.md) shifts the reading toward more slowing. At 7 mm the estimated error reaches 0.99394% including sensitivity. At 9 mm that shift helps because the perfect map underestimated the slowing.

**Averaging and interpolation together can miss.** At 7 mm, moving the 0.5 mm grid vertically by half a cell and using averages over a 0.5 mm square at each node gave [1.02176% too much slowing](RING_WINDOWS.md). Each effect passed separately. All 24 tests at the two smaller square widths passed.

**We can account for the area of each reading.** Fit a cubic whose averages over the same sixteen squares match the data. [The previous miss fell to 0.97353%](RING_RECONSTRUCT.md). All 36 tests passed. The correction made six estimates worse and brought every circulation measurement closer to its target.

**The two directions interact weakly.** For the cubic that uses square averages we kept part of the error with each individual direction. The [remaining interaction](RING_MEAN_BOUND.md) at 7 mm can cost at most 0.00414 percentage points at any grid position and square width from zero to a full cell.

**We can slide the grid anywhere.** The corrected method stays within 1% at all three gaps for every size of square up to 0.5 mm. At 7 mm the [upper limit of 0.98215%](RING_MEAN_RANGE.md) leaves very little room for additional error.

**A direct check came close to the bound.** Of [twelve new measurements](RING_MEAN_DIRECT.md), the largest error was +0.97381% at 7 mm. For this check we averaged the original velocity over the squares at each grid node. All twelve measurements fit inside the predicted limits.

**One calibration worked for all nine releases.** When we used the known square width, [each grid position and width](RING_MEAN_TRANSFER.md) gave an estimate within 1%. The largest error bound for the six other changes was 0.57965%, at a tilt of 35°. The smallest margin overall was 0.01785 percentage points at the 7 mm gap. [All thirteen comparisons](r366/RUN.md)

**How much of the width do we need to account for?** We kept the readings from 0.5 mm squares at the 7 mm placement that missed. Assuming a width of 0.25 mm still gave too much slowing. At 0.375 mm the result was too close to call. Using [0.380 mm or more, through 0.500 mm](RING_ASSUMED_WIDTH.md), brought the error within 1% at that placement.

**Moving the grid changes this close call.** With the same true width, assuming 0.380 mm left [one of three grid positions undecided](RING_WIDTH_SITES.md). In 0.001 mm steps the first shared pass was 0.382 mm.

**Part of a width mistake stays the same when the grid moves.** After accounting for that term separately, the [remaining interaction between directions](RING_WIDTH_BOUND.md) costs at most 0.00326 percentage points at 7 mm for every assumed width from zero to 0.500 mm.

**What works at every grid position?** With the true width still 0.500 mm at a 7 mm gap, [0.443 mm through the full width](RING_WIDTH_RANGE.md) suffices. The gap between this result and 0.382 mm at three positions reflects uncertainty about the worst case.

**How far can the grid move between samples?** Only a [short part of each outline](RING_PHASE_CHORD.md) can cross a grid line. Taking that into account brings the sufficient width at the 7 mm gap down to 0.433 mm, with the same numerical requirements.

**How much do the two shifts add together?** Summing [their joint contribution with its signs](RING_JOINT_SHIFTS.md) keeps its allowance below 0.000407 percentage points. At the 7 mm gap, 0.418 to 0.500 mm suffices for the assumed width when the true square fills the grid cell.

**What if we know only a range for the true width?** A correction for 0.500 mm squares covers [actual widths of 0.490 to 0.500 mm](RING_TRUE_WIDTH.md) at every position at the 7 mm gap. We kept the uncertainty in both widths.

**Can we use one correction even if we don’t know that width?** Yes, at the 7 mm gap. [Accounting for cancellation around the outline](RING_SLOPE_AXES.md) shows that a 0.500 mm correction covers everything from point readings to 0.500 mm squares at every grid position. The upper error bound is 0.97674%. We still assume exact square averages and known outlines.

**At 9 mm, point readings leave the least room.** The same 0.500 mm correction now underestimates the slowing. [Ten direct checks](RING_GAP_WIDTH.md) passed, with the largest underestimate reaching 0.97903% including numerical sensitivity. Our first bound reached 1.00533% because it allowed the worst full-square error and the biggest change with reading width to occur together.

**Bounding point readings directly settles the 9 mm case.** In the polynomial model, increasing the reading width makes the underestimate smaller at each fixed grid position. Using point readings for the lower signed limit and full squares for the upper one gives [at most 0.98574% too little slowing](RING_GAP_POINT.md). This covers every translation of the shared 0.500 mm grid and every common width from zero through 0.500 mm, with known signed outlines and exact readings at release.

**Does the fixed correction cover all nine releases?** Yes. The [first calculation](RING_FIXED_TRANSFER.md) covered six and left three open, even though all 47 direct checks passed. A grid shift can increase the apparent outflow on one part of an outline and decrease it on another. Adding those changes with their signs intact tightened the bound for the 1.8 mm core from 1.25098% to 0.12027%. The 25° and 35° tilts also pass.

[One correction now covers all nine](RING_SIGNED_TRANSFER.md) with exact readings and known outlines, even if the common width is unknown. [Using the actual width](RING_MEAN_TRANSFER.md) also works when it is available. Both results concern the estimate of slowing at release. The paired core can still be spreading.

**What if the velocities are slightly wrong?** A uniform offset adds as much flow into each closed outline as it adds out. Errors that vary around the core can reinforce each other. At the [9 mm gap](RING_VELOCITY.md), keeping each component within **35.60 nm/s** of its true reading suffices for all ten estimates to stay within 1% of the initial slowing. The tightest reading already underestimates slowing by 0.9772% with exact velocities. The allowance depends on the pattern of errors and the measurement we start from.

![Opposing weights on the facing and far sides. Across ten readings at four grid placements, sufficient velocity allowances range from 35.60 to 380.24 nm/s.](r379/velocity.png)

**Why calibrate the horizontal and vertical velocities separately?** At the lower point reading, their contributions to the flow difference are −48.07 and +40.40 mm²/s. The estimate depends on what is left after they partly cancel. A scale error of 10 parts per million (ppm) on both axes changes the estimate by 0.00099 percentage points. With opposite signs, the change is 0.01143 points. For [these same ten measurements](RING_GAIN.md), a shared scale error up to **155.32 ppm** or separate errors up to **13.52 ppm per axis** keep the estimated slowing within 1%. We have yet to measure the errors in a tank.

![A shared velocity scale error partly cancels. Opposite errors on the two axes can have about 11.5 times the effect at these four placements.](r380/gain.png)

**What if every velocity arrow turns by the same small angle?** The water swirls in opposite directions on the facing and far sides of one ring. A direction error can make one side appear to gain outward flow and the other to lose it. The two effects add when we subtract. At the lower point reading the combined circulation is about 472 times the magnitude of the outward flow difference. With fixed outlines and grid, [±0.3305 microradians](RING_DIRECTION.md) keeps all ten estimates within 1% of the initial slowing. Rotating the whole measurement together leaves the flows unchanged.

![At a 9 mm gap, turning the velocity arrows alone changes the two outward flows in opposite directions. The lower point reading sets the sufficient bound for the ten measurements.](r381/direction.png)

**Does a skewed image cause the same problem?** Suppose a bead moves straight down along a vertical line. If the line and the bead’s path appear to slant together, the bead still follows the line. A [horizontal shear of the whole measurement](RING_SHEAR.md) preserves the net outward flow. If only the velocities shear, adding up to **±0.6378 parts per million** of vertical speed to horizontal speed keeps the ten estimates within 1%. In a filled tank, I would compare the slant of a reference line with the slant recovered from a known motion along it.

![A velocity that appears to point out of a fixed outline stays tangent when the outline shears with it. The change in the estimated slowing depends on the mismatch.](r382/shear.png)

**What if we trace the outlines a little off center?** Move both outlines down by 1 µm over a fixed velocity map. At the lower point reading the facing and far flows change by 0.05314 and 0.05134 mm²/s. Subtract them and only 0.00180 mm²/s remains. Even that small difference moves the central error from −0.97719% to −1.00045%. The numerical uncertainty straddles the 1% limit. [Of 40 shifts](RING_OUTLINE.md), 38 pass and two remain open. Moving the entire measurement together keeps the original estimate.

![At the lower point reading, shifting both outlines alone down or left leaves the result unresolved. Shifting right or up passes.](r383/outline.png)

**What if the two traces move opposite ways?** Keep the facing outline 1 µm down and move the far one 1 µm up. Subtracting a negative change now adds to the positive one. At the same lower point reading, the difference changes by 0.10447 mm²/s and the estimate is 2.32639% low. Across all ten maps, [opposite shifts](RING_OPPOSITE.md) change the estimate about 37 to 58 times as much as equal shifts. All 20 left and down assignments miss the 1% target. The 20 reversed assignments pass because the unshifted estimates were already low.

![Shifting both outlines down largely cancels in the difference. Moving the far outline up instead makes the changes add. On the ten fixed maps, facing down or left misses and facing up or right passes.](r384/opposite.png)

**Would it help to get one outline exactly right?** A 1 µm shift of the other trace still put [40 of 80 estimates](RING_PAIRS.md) outside the 1% limit. At the lower point reading a leftward shift on the facing side makes the estimate 1.382% low. Add a downward shift on the far side and the estimate is only 0.719% low. In 58 of the 98 passes with both traces shifted, one of those shifts alone would have missed. Compare the two outlines separately when checking a measurement.

![All 25 pairs of the same five outline positions at 9 mm. With the other trace fixed, facing left or down misses on every map, as does far right or up.](r385/pairs.png)

**Could the flow around a trace tell us when it is misplaced?** Moving the trace a little trades one strip of water for another. On the ideal boundary both strips have the same local rotation to first order. This makes the [circulation check](RING_LOOP.md) insensitive to small shifts. On the sampled maps, 36 of 100 misses showed no clear change in circulation, and 54 of 148 passes showed one. Even this comparison assumes we know the correct tracing.

![In 250 modeled estimates, a circulation change accompanies both misses and passes. Moving one trace down misses with no clear change at the Lower point reading.](r386/loop.png)

**What if we lack a correct tracing?** Compare two readings of the same map. In [85 comparisons](RING_RETRACE.md), neither circulation difference cleared the strict test even though the slowing estimates were more than two percentage points apart. Both estimates cannot lie inside the same ±1% band. On one map, reversing two vertical shifts changed the estimate from 8.0914 to 8.3150 mm²/s.

![Large disagreements without clear circulation differences occur on all ten maps. Opposite vertical shifts at Narrow differ by 2.70 percentage points.](r387/retrace.png)

**Can we compare two readings before we know the true slowing?** If both use the same positive calibration, the answer is [yes](RING_AGREEMENT.md). Take the magnitude of the difference between the two positive flow estimates and divide by their sum. This gives the smallest relative error both could meet. Even after numerical uncertainty, 145 comparisons rule out a common 1% band. In 450 others that band is possible but both readings miss the modeled slowing.

![Two readings need more than 1.34% error for any common value. A second pair are almost identical and both about 2% low.](r388/agreement.png)

**How much can we learn by comparing the two tracings directly?** The previous calculation charged for a comparison with the original outline that could enter twice. [Using the two outlines directly](RING_SECANT.md) reveals a circulation change in 57 more of the 145 pairs that cannot share a 1% band. That leaves 30 without a clear change. Two tracings can still give very different estimates of slowing. Conversely, in [518 comparisons](r389/comparisons.csv) a clear circulation change occurs even though both estimates pass.

![Direct comparison reduces the number with no clear circulation warning from 87 to 30. Similar differences in slowing can produce different circulation warnings.](r389/secant.png)

**Why do vertical tracing errors matter more?** A shift of 1 µm up advances the trace 0.866 µm along the ring's flight direction. The same shift right advances it only 0.500 µm. A [circular-core calculation](RING_FLIGHT.md) predicts the right direction for all 2,820 nonzero predictions, without a fit. Charging endpoints separately leaves 1,400 signs open. The prediction misses the difference between the two sides. Even when both tracings move together, their effects may fail to cancel. Where horizontal and vertical shifts nearly canceled, [120 measured changes](r390/comparisons.csv) ranged from 76% to 141% of the predicted magnitude.

![The two sections swirl in opposite directions but share the same flight axis. The facing response is larger than predicted on every single shift, and the far response smaller.](r390/flight.png)

**Why does a common tracing shift matter?** The two sides of the same ring respond differently. Along flight the difference between the responses ranges from 2.35 to 2.42 mm/s across the ten maps. Among the [180 comparisons with fixed relative position](r391/common.csv), the part that reversed with the shift dominated in all 140 clear cases. In the other 40, horizontal and vertical changes partly canceled. [A worked example with both traces moving 1 µm](RING_PARITY.md) shows why it helps to record a common position reference as well as spacing.

All 180 [equal shifts](r390/comparisons.csv) gave central changes below 0.048 percentage points of the modeled slowing. In 133 comparisons both readings passed, in 40 both missed and in seven at least one was open. No equal move took a confirmed pass to a confirmed miss on these maps.

![The two outlines respond differently on each map. Moving both up and then reversing that move changes the sign of most of the response.](r391/parity.png)

**What if the tracing error is extremely small?** The two outlines already have [different responses at zero shift](RING_TANGENT.md). Along flight the relative response exceeds the circular prediction of 60 mm/s on all ten reconstructed maps. The corresponding finite measurement over 1 µm clears 60 on five maps. The local slope predicts a sign for every one of 3,000 changes. It agrees with all 2,960 clear changes. The [40 open measurements](r392/comparisons.csv) still need a separate check of the departure from a straight line over the full move.

Per unit distance along flight, changing separation at fixed midpoint has about 25 times the effect of moving both outlines together. Across all ten maps the ratio lies between 23.8 and 27.0 after allowing for uncertainty in both slopes.

![The relative slope along flight exceeds 60 on all ten maps. A finite measurement consistent with zero has a clear negative local prediction.](r392/tangent.png)

**Can the response bend enough to reverse the sign?** On all 3,000 comparisons the linear contribution stays larger than the entire [departure from the slope](RING_REMAINDER.md), including the cost of checking both terms. This gives a clear sign for the 40 changes where the earlier endpoint comparison was inconclusive. For each individual 1 µm move the main contribution to the departure came from curvature inside cells. The smaller contribution from crossing grid lines depends on how we reconstruct velocity. We still need to check how often a circulation measurement could warn of a misplaced trace.

![The term from curvature within grid cells is larger than the term from crossings. One pair at Narrow has a negative change under the full calculation.](r393/remainder.png)

**Does detecting a smaller circulation change help?** A more precise [calculation around the outlines](RING_SIGNAL.md) finds a change in all 146 pairs where the two estimates cannot both be within 1% of any common slowing. It also finds one in 994 of 1,023 pairs where both estimates are accurate. In the closest of those 146 cases, the warning is about 0.044 parts per million of the nominal circulation. Its numerical resolution depends on using the same velocities for both tracings.

![Circulation changes in nearly all pairs, even when both estimates are accurate. The two downward moves both miss the accuracy goal but only one has a clear change.](r394/signal.png)

**Could we use just the sizes of the circulation changes?** On every map some accurate pairs give larger changes on both outlines than an incompatible pair. Any [warning that stays on as either magnitude grows](RING_ORDER.md) must flag at least 279 of 1,023 accurate pairs to catch all 146 incompatible pairs, even if the rule can differ by map. A common rule has a lower bound of 474. These limits include the numerical costs. Keep both signs and positions.

![Two accurate readings have larger changes on both sides than a pair of incompatible readings. At least 279 accurate pairs must also be flagged if the rule can vary by map.](r395/order.png)

**Do the signs resolve the ambiguity?** Across incompatible and accurate pairs of tracings the [two signed changes](RING_AMBIGUITY.md) never match exactly. But 594 comparisons on the same map have intervals that permit a common input. This prevents a guarantee over the full intervals. The next question is whether the measurements could agree if repeated positions and slopes on one map have the same errors.

![Two pairs with identical circulation magnitudes have different signs. Two other pairs can give the same signed reading within their numerical allowances.](r396/ambiguity.png)

**Can the same error explain both readings?** On a given map, two outline moves with the same displacement use exactly the same linear response. [Identifying those shared terms](RING_CONSISTENT.md) rules out 217 of the 594 signed matches. Individual solutions for the other 377 leave open which matches on a single map could hold at the same time.

![Two apparent matches on the Narrow point map. One is excluded after accounting for common slopes. The other remains possible.](r397/consistent.png)

**Can the same readings give opposite answers on one map?** The [simultaneous comparison](RING_COEXIST.md) permits 66 disjoint matches between incompatible and accurate pairs of tracings, summed over ten maps with one set of numerical terms per map. Three proposed matches on the Wide point map can hold two at a time, yet their combination leaves a strict gap of more than 7.903 µm²/s. At the central values there are no signed matches.

![One map can give three matches that work in pairs and fail together. The disjoint maximum falls from four to three on two maps.](r398/coexist.png)

**Does the ambiguity require the full numerical allowance?** At a quarter of the allowance we can already get 29 disjoint matches. [At half we get 44](RING_ALLOWANCE.md), all on the three maps at the Narrow grid placement. In the first match the far outline starts in different places in the two comparisons. The signed changes in circulation can agree even though only one pair gives two accurate estimates of the slowing.

![Five levels of the numerical allowance permit zero, 29, 44, 59 and 66 disjoint matches across ten maps. Only the Wide maps add to this count in the last quarter.](r399/allowance.png)

**What if we also keep track of where each outline moved?** On the same image, compare the movement of the facing outline along flight with that of the far outline. The largest absolute difference among 1,023 pairs with two accurate estimates is 1.732 µm. The smallest among 146 pairs that cannot share a 1% band is 2.598 µm. Both values are rounded. [This one measurement](RING_SEPARATION.md) separates every one of the 377 possible circulation matches. The result assumes exact positions from five choices. An unchanged spacing still leaves 40 pairs with two misses.

![The extra downward step on the facing side gives 0.866 µm of separation. With a known original, a negative displacement distinguishes the misses from the passes among the resolved cases.](r400/separation.png)

**Could recording error hide that difference?** Each tracing supplies one spacing between the facing and far outlines along flight. Compare two tracings and the two recording errors can add. Compare that change with another and four errors can add. The [first overlap](RING_CONTACT.md) occurs at √3/8 µm per tracing, about 0.2165 µm. At that bound the two groups can give the same spacing change in 96 comparisons. Requiring both signed circulation changes to agree leaves just three, the same four tracings at three widths on the Narrow grid. We changed only the saved numbers. Locating the outlines in water is a separate problem.

![On one modeled map, four errors of about 0.2165 µm make the two recorded changes equal. The first match with circulation occurs later on the Wide and Lower grids and never on Upper.](r401/contact.png)

**What changes if we save each outline once?** [Reusing its coordinate](RING_REUSE.md) means each occurrence carries the same error. In the earlier example both far outlines make the same movement, so its error cancels. A different set of tracings now gives the first match with both signed circulation changes. It needs 1/3 µm of allowed spacing error, or 1/6 µm per coordinate. With the original spacing known, the combined readings still first match at 1/4 µm. The ten maps all represent one modeled release.

![Two recording errors remain in the earlier comparison and six in the new one. Six can hide a larger gap with less error per coordinate.](r402/reuse.png)

**What does subtracting the two movements hide?** In the previous example, the two reported changes in spacing can agree even though the movements differ by 0.533 µm on each side. Those equal differences cancel on subtraction. [Keeping both signed movements](RING_MOVEMENTS.md) along flight distinguishes the records. With both circulation changes required, the first match shifts to Wide at ½ µm of allowed spacing error, or ¼ µm per coordinate. Both far outlines then move from down to right. Their errors cancel on reuse.

![The blue rectangle touches the line for equal spacing changes and misses the point where both movements agree. On the ten maps the first match shifts from Narrow to Wide.](r403/movements.png)

**What if the reference moves between tracings?** Imagine marking the two outlines against a ruler. Slide the ruler and the two marks shift together. Their spacing stays the same. For the two pairs of tracings on Narrow, shifts in opposite directions can hide the 0.533 µm difference on each side. [Four shifts of 0.1332 µm](RING_REGISTRATION.md) suffice when each saved coordinate can be off by ⅙ µm. The two changes in circulation can agree as well. Leaving the ruler in one place throughout would make its offset cancel.

![On Narrow the two pairs give the same readings at a reference shift of 0.1332 µm. In a separate comparison using movements alone, 29 matches are possible individually at 0.125 µm and together at 0.500 µm.](r404/registration.png)

**What if we halve the reference shift?** At ±0.06659 µm per tracing, Narrow now needs about 0.300 µm of error per saved coordinate to hide both differences. [Wide gets there first at 0.250 µm](RING_FRONTIER.md). On Wide, one saved position starts one movement and ends the other. Moving that mark by ¼ µm closes half the 1 µm gap. Moving the other two marks by ¼ µm in the opposite direction closes the rest. The two far movements already agree. Even a perfectly steady ruler leaves this ambiguity, including both changes in circulation.

![The first match moves from Wide to Narrow as the reference allowance rises past about 0.09151 µm. Below that shift, the first error per saved coordinate stays at 0.250 µm.](r405/frontier.png)

**Could rounding alone hide that 1 µm difference?** A ruler marked every ½ µm cannot do it. We would need to round one position down by half a step and the other two up by half a step. Exact ties always go up. [The first possible match](RING_ROUNDING.md) comes just above (1 + √3)/4 µm per step. For example, put one mark at +0.20 µm and space the marks 0.75 µm apart. On Wide, two movements of −1.366 and −0.366 µm now both read −0.750 µm. The far movements and both signed circulation changes can agree too. All four drawings are of the same instant.

![On Wide at a 0.75 µm increment, the two facing movements agree for offsets above 0.125 µm through about 0.259 µm. No offset works at a 0.50 µm increment.](r406/rounding.png)

**Would a camera file give the same answer if it stored the two image coordinates first?** Imagine saving each outline position at the nearest point of a square grid before measuring along flight. At 0.75 µm steps the two facing arrows still have opposite horizontal components. [Every choice of grid offset keeps those movements distinct](RING_COMPONENTS.md). At 1.25 µm steps, put a vertical grid line halfway between the original and the right position. Both now use that line. With zero vertical offset, the two saved arrows point straight down and both read −1.083 µm along flight.

![Two views of the same three tracing positions. With marks 0.75 µm apart the saved arrows differ. At 1.25 µm they can line up and have equal lengths.](r407/components.png)

**How far apart are the closest readings?** At exactly ½ µm between marks, a displacement of 1 µm always gives two steps. Now increase the spacing to 0.501 µm. With the right offsets, one horizontal step can cover the distance from center to right. The vertical scale can still put up two steps above center. On Wide the [facing readings](RING_CLEARANCE.md) change to −0.6844 and −0.6173 µm. The far readings agree and both signed circulation changes can also agree. Only 0.0671 µm separates the two records. We would want to know how much precision survives all the way to the final report.

![At a grid spacing of 0.501 µm, the closest pair of readings requires adjacent horizontal and vertical offset ranges just 0.002 µm wide.](r408/clearance.png)

**What does the final display hide?** At 0.501 µm between marks the Wide facing readings straddle −0.65 µm. They round to −0.7 and −0.6. At 0.540 µm between marks the readings can be **farther apart**, yet [both round to −0.7](RING_DISPLAY.md). The far readings agree. Both circulation changes can agree too. With the same offsets, keeping hundredths gives −0.74 and −0.67 µm. This checks how many digits the software retains. It tells us nothing about the accuracy of a camera.

![The two Wide readings can land in the same rounding interval for three ranges of image increments.](r409/display.png)

**Can we tell the two Wide records apart by eye?** On the facing side one arrow goes down and left and one goes down and right. [Keeping that horizontal direction](RING_ARROWS.md) separates the two even though the displayed movements and signed circulation changes can agree. Direction alone still misses a problem on Narrow. Both facing arrows there point up. The difference is how far they go.

![Arrows showing the change of tracing on Wide and Narrow. On Wide the horizontal directions differ. On Narrow one vertical distance is twice the other.](r410/arrows.png)

**How far did the drawing move?** When both arrows point up, we want to distinguish a 2 µm move from a 1 µm move. [A cutoff halfway between them](RING_VERTICAL.md) can fail in both directions. At 0.7 µm between saved marks, the long move can measure 1.4 µm. At 0.8 µm the short move can measure 1.6 µm. In the model, keeping all four directions and one answer about either side works for every grid through ⅔ µm per step.

![Three cases on Narrow show how grid spacing and offset change which redraw exceeds the midpoint.](r411/vertical.png)

**What do two steps mean on the image?** With marks 0.8 µm apart they can represent either 1 or 2 µm. [Compare two known equal distances](RING_ANCHORS.md) on either side of center. If they still cover the same number of steps, two steps cross the whole span. If the counts differ, two steps cover just the wider saved gap. This check depends on having the same grid alignment for the reference and the drawings.

![Two interpretations of the same count and the different counts when both pairs are on one grid.](r412/anchors.png)

**Could a single movement record come from either group?** If the alignment is missing, [even keeping every signed movement](RING_HIDDEN.md) leaves a conflict on Narrow. Two steps up on one side and one down on the other can fit either pair. These explanations use different vertical offsets. Each keeps its own offset fixed throughout. The two gaps of a reference on the very same grid would tell them apart.

![Six possible conflicts on the Narrow point map touch just three accurate records. One conflict survives the signed circulation test.](r413/hidden.png)

**How precise must an alignment report be?** For marks 0.8 µm apart a vertical offset near 0.6 µm can put one of the three modeled levels right between marks. A small uncertainty can then change which mark we record. [At a report of zero](RING_ALIGNMENT.md) there is room for just under 0.2 µm of uncertainty before two explanations can agree. Keeping the uncertainty with the offset tells us when a record might be ambiguous.

![At spacing 0.8 µm, the three conflicts that fit the circulation readings remain possible for reported offsets above 0.55 through 0.65 µm when the allowed uncertainty is 0.05 µm.](r414/alignment.png)

**Can a stationary reference mislead us?** Even on the same grid, the outline levels and three reference levels can [start at different offsets](RING_ORIGIN.md). With 0.8 µm between marks, a difference of 0.001 µm can make two different patterns both read one step then one step at the reference. At exactly half a step, the reference reverses the answer about equal gaps, so we can recover it.

![At 0.8 µm spacing, saving both gap counts excludes all movement conflicts at zero shift and exactly half a step. The nearby shifts on either side admit all 56 conflicts.](r415/origin.png)

**Where did the movements start?** Count vertical steps from a reference mark on each side of the first drawing. [Facing minus far](RING_BASELINE.md) separates all 56 movement conflicts here. It cancels the shift of the two references if they start at the same offset from their respective zero levels. We would have to establish that condition in water.

![Two sets of arrows have identical changes and reference gaps. Their starting differences of −1 and 0 steps distinguish the incompatible pair from the accurate one on Narrow.](r416/baseline.png)

**Can the two local references be trusted?** If they shift together, the starting height difference still works. With [unequal displacements](RING_UNEQUAL.md), even a tiny mismatch can hide a one-step difference. At 0.8 µm between marks, keeping both gap counts on each side leaves all readings distinct through 0.1 µm of uncertainty per center. This holds only for the modeled choices.

![First possible bounds on each reference shift when keeping the gap readings on both sides. Three conflicts that also match in circulation are in the one-step group.](r417/unequal.png)

**Do the two centers track one another?** With the gap readings saved on each side, a [bound on the difference between the shifts](RING_MISMATCH.md) may resolve every conflict even if each center is poorly located. At 0.8 µm spacing, allowing 0.4 µm per center still works if their shifts differ by at most 0.2 µm. Other spacings change which differences the marks can hide.

![Possible conflicts for the two center bounds at three mark spacings. At 0.8 µm there are 36 if both the bound per center exceeds 0.1 µm and the difference bound exceeds 0.2 µm.](r418/mismatch.png)

**Do the two sides meet the same rounding marks?** Even on [one stationary grid](RING_LAG.md), 1 µm moves on both sides can look like 2 µm moves if the centers lie at different fractions of a step. With exact local reference centers, the difference of starting heights separates every comparison here. If using reference gaps alone with the movements, check whether they are equal on each side.

![A 0.8 µm grid permits 66 conflicts at small negative phase differences and 56 at zero or small positive differences. The ten extra comparisons start at different heights.](r419/lag.png)

**Can two small errors together hide a difference?** If the two local levels sit at different fractions of a step, a common center shift can [take just one reference across a rounding tie](RING_COUPLING.md). With the starting heights and reference gaps saved at 0.8 µm spacing, allowing even a small amount of both uncertainties leaves 36 possible conflicts. Three also agree on the signed circulation changes. Test local alignment and center location together.

![Possible comparisons with the same record. At 0.8 µm spacing, keeping the gap counts reduces the largest count from 66 to 36. At 0.9 µm, 66 can still match if both allowances exceed 0.2 µm.](r420/coupling.png)

**Would it help to know which way the marks shifted?** At 0.8 µm spacing, allow 0.15 µm each for the shift of both centers and the difference in local alignment. Keep all four movements and the four reference gaps. With the horizontal alignment unknown, [knowing both offset directions](RING_SIGNS.md) reduces 36 possible conflicts to 20 if we keep only the difference of the starting heights. **Saving both heights resolves all 20.** In this example the direction of the center shift alone then suffices. Two starts of one step each and two starts of zero steps have the same difference.

![Counts of possible conflicts at 0.8 µm spacing. The marked example gives 36 with neither direction, 20 with both directions and the starting difference, and zero with both directions and both starting heights.](r421/signs.png)

**Which of the four reference gaps matter?** Keep both starting heights, the four movements and the direction of the common shift. At 0.8 µm spacing and up to 0.2 µm of shift, [two counts suffice](RING_GAPS.md). Save the lower count facing the other ring and the upper count on the far side. With both signed changes in circulation, just the lower facing count works. Recording whether the gaps are equal can miss a swap from one and two steps to two and one.

![The lower facing gap and upper far gap separate all comparisons here. Four choices of readings work with positions alone, and ten work with both signed circulation changes.](r422/gaps.png)

**What if calibration gives a range?** Keep the two starting heights and four signed movements. At 0.8 µm spacing the same two reference counts separate the groups when the shift lies anywhere from 0 to 0.2 µm, or anywhere from −0.2 to 0 µm. [Crossing zero](RING_INTERVALS.md) changes the answer. Even with all four counts, a range from −0.001 to +0.001 µm can leave 36 conflicts, three with both signed circulation changes. A range of the same width starting at zero leaves none. Keep both endpoints and test known displacements through the filled tank. [Next task](../../SESSION_HANDOFF.md#next-task)

![Equal widths can leave different numbers of conflicting records. At 0.8 µm spacing, an exact shift of −0.3 µm still leaves three conflicts with both signed circulation changes.](r423/intervals.png)

**Can we tell which vertical grid leads?** Suppose the center shift could be anywhere from −0.001 to +0.001 µm at 0.8 µm spacing. Keep both starting heights, four movements and the two chosen counts. [Saving the sign of the alignment difference](RING_LAG_SIGN.md) rules out all three circulation matches if the difference is at most 0.2 µm. With known horizontal alignment it also rules out every position match. With unknown horizontal alignment, 20 position matches remain even with all four counts and a difference as small as 0.001 µm. Test whether calibration through the filled tank can resolve the sign near zero and the half-step wrap. [Next task](../../SESSION_HANDOFF.md#next-task)

![One record gives one step above the far center and the other gives two. Saving this count, the lower facing count and the sign rules out all three circulation conflicts through a 0.2 µm allowance.](r424/lag_sign.png)

**What would an exact measurement add?** On that same 0.8 µm grid, with the center shift still between −0.001 and +0.001 µm, the [actual offset between the vertical grids](RING_EXACT_LAG.md) can change which records agree. At +0.2005 µm all four counts leave three matches even with circulation. At +0.201 µm two counts resolve every comparison. Both answers are positive. A sign change near a half step can leave the same three matches on either side.

![At 0.8 µm spacing with a small center interval across zero, the three circulation comparisons agree in two narrow positive bands and from the negative half step up to but excluding −0.200 µm.](r425/exact_lag.png)

**What if the reading leaves a range of possible offsets?** Keep the same center interval and both signed changes in circulation. At +0.300 µm the lower facing and upper far counts still distinguish all three Narrow comparisons with a [closed error radius of 0.099 µm](RING_LAG_ARC.md). At +0.201 or +0.399 µm, any positive radius can leave all three unresolved. An exact reading of zero also separates them. A range across zero can admit one explanation on each side, even when no common offset in the range gives a match.

![With circulation, the maximum error radius for separation falls to zero at the edges of each interval. A fixed center shift of −0.300 µm still allows matches with two different offsets.](r426/lag_arc.png)

**Which counts should we save before we know the reading?** Suppose calibration independently bounds the true offset. If one choice must work for [every possible reading](RING_LAG_PLAN.md), a later measurement with any positive error radius leaves the minimum unchanged from using that bound alone. For example, shift the centers by −s with s between −0.35 and −0.25 µm and limit the true offset magnitude to 0.25 µm. Four counts with an exact offset separate the three Narrow comparisons with circulation. Allow even a tiny positive error and two offsets on opposite sides of zero can both give a reading of zero. All four counts can agree.

![On the three Narrow maps, four counts with an exact value work through a bound of 0.25 µm and with the exact sign through 0.20 µm. With positive reading error even four can fail at every positive bound for this center interval.](r427/lag_plan.png)

## When do we need both measurements?

In the [joint test](RING_LAG_JOINT.md) the direction must be the sign of the true offset. The number on the instrument can cross zero or wrap around the end of the scale. The same two explanations must fit both observations, every saved mark and both signed changes in circulation.

![For shifts from −0.35 to −0.25 µm, both observations and four counts separate through 0.025 µm error. Across zero, two counts and a reliable sign suffice. Open circles show the limiting negative offsets.](r428/lag_joint.png)

**A. Why does the boundary work?** With four counts, the closest negative offsets approach −0.200 µm from below and −0.150 µm from above. A tie goes to the higher grid mark, so neither limiting value can close the gap. Positive offsets leave the same gap. The two true offsets must differ by more than 0.050 µm. A single reading within 0.025 µm of each would require a difference of at most 0.050 µm.

**B. Why keep the upper far count?** At a common true offset of +0.0005 µm the two pairs can give count lists (2, 1, 2, 1) and (2, 1, 1, 2), ordered lower and upper facing, then lower and upper far. The first count agrees and the last differs. The [full comparison](r428/REPLAY.md#worked-narrow-records) checks every allowed record, including the boundary where the scale wraps.

[Choose counts on another map](r428/REPLAY.md#reader) · [What this asks of a tank experiment](RING_LAG_JOINT.md#what-is-hardest-to-do-in-water)

## What if the direction is unresolved near zero?

Suppose the calibration tells us exactly where the direction becomes uncertain. Inside a band extending τ to each side of zero, including both edges, the answer is “unresolved.” Outside it the instrument tells us which scale leads. It also gives a numerical reading with error at most η.

![In both Narrow examples, a positive unresolved band leaves the guarantee only at exactly zero reading error. Offsets at opposite edges of the band can give the same report.](r429/lag_band.png)

Take true offsets of +0.0005 and −0.0005 µm. They can both give the [same report](RING_LAG_BAND.md#how-two-offsets-hide-inside-the-band) when τ and η are each 0.0005 µm. Both directions are unresolved and both readings are zero. The starting heights, four movements, four counts and both signed changes in circulation can agree. Bringing the two offsets closer to zero keeps the records identical, so there is no smallest positive band or error that causes the problem.

**What should we check in the tank?** Move a reference by known amounts through the filled tank. Approach zero and both edges from both directions. Repeat at the half-step where the scale wraps. Keep both calibration endpoints, the raw positions, the direction and the numerical reading. Look separately for a shifted zero, drift, horizontal misalignment and differences between independent tracings.

[Choose counts for another shift interval](r429/REPLAY.md#reader) · [Why widening the band cannot improve the guarantee](r429/REPLAY.md#widening-the-band)

## What can one calibration report tell us?

Suppose the instrument says “unresolved” and we also know its numerical reading. In the [two Narrow examples](RING_LAG_REPORT.md), keep both signed circulation changes, the two starting heights and four movements. For illustration let the unresolved band extend 0.05 µm each way and allow 0.025 µm of reading error.

![The two examples share an open interval around zero where four counts can still match. A magnified view shows that in B two counts suffice at +0.025 µm and one at +0.026.](r430/lag_report.png)

In B the center shift lies between −0.001 and +0.001 µm. At a reading of +0.025 µm, true offsets from zero to +0.05 are possible. An accurate and an incompatible pair of drawings can agree on the lower facing count. Keeping the upper far count too would separate them. At +0.026 µm the allowed offsets start at +0.001. That endpoint is just enough to rule out the lower facing match. If we kept only that count, the second tracing can be distinguished and the first remains ambiguous.

These are exact boundaries in the model. The tank check would repeat known displacements through zero, each edge and the wrap from both directions. Compare the raw positions, calibration endpoints and both answers. Check the zero independently before interpreting unequal distances to the two edges.

[Audit a saved record](r430/REPLAY.md#reader) · [Every direction in both examples](RING_LAG_REPORT.md#how-to-use-the-reading) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What if the two edges are at different distances from zero?

An unresolved answer includes both edges of its band. Suppose the instrument also reads +0.35 µm with error at most 0.25 µm. Use the second Narrow example above, with a true offset of magnitude at most 0.20 µm. Keep both signed changes in circulation.

![In example B, with the positive edge at +0.10 µm, moving the negative edge from −0.199 to −0.200 µm raises the minimum from one count to four. In A, only the negative edge matters.](r431/lag_edges.png)

Why can one point matter so much? The reading reaches from +0.10 to +0.60 µm. Each grid step is 0.8 µm, so the upper end gives the same alignment as −0.20 µm. That is the only negative point within the true bound. With the positive edge at +0.10 µm and the negative one at −0.199 µm, only +0.10 µm remains possible. At −0.200 µm the extra point lets two different offsets produce identical starts, movements and two saved counts. Four counts distinguish them.

A tank check would pair known opposite displacements about an independently checked zero. Record the answers at both edges and the wrap from both directions. Repeat later to see whether the boundaries move. The example gives no measured threshold for a camera.

[The saved marks](r431/REPLAY.md#the-two-offsets-in-example-b) · [Check the full edge ranges](r431/REPLAY.md#reader) · [What is hardest to do in water?](RING_LAG_EDGES.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What if we can only bracket the calibration steps?

Start from a checked zero. Move the reference one way, then move it the same distance the other way from zero. In the [Narrow example above](RING_LAG_STEPS.md#b--one-count-can-suffice), suppose both directions are unresolved at exactly 0.10 µm. Each edge must be at least that far from zero.

Now suppose a second pair of steps resolves both signs. The positive reading allows a distance of 0.15 to 0.20 µm. The negative reading allows 0.15 to 0.25 µm. Since the steps have the same magnitude, **neither can exceed 0.20 µm**. Both signs resolved, so each edge must be strictly closer than that. The extra negative point at −0.20 µm drops out. The lower facing count alone suffices.

![Sharing one distance between opposite steps changes what we can conclude. In A two saved counts suffice. In B one suffices and admitting the excluded endpoint would raise the minimum to four.](r432/lag_steps.png)

Checking each reading separately would allow two different distances. That would leave us needing four counts in B. In the other example even four might agree. In water we would need to measure both displacements through the filled tank and keep their raw positions. Matching commands alone cannot establish that the pattern moved the same distance both ways. How closely would the distances have to agree?

[Check a saved record](r432/REPLAY.md#reader) · [When two pairs contradict each other](r432/REPLAY.md#what-separate-bounds-lose) · [What is hardest to do in water?](RING_LAG_STEPS.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## How closely must the two steps agree?

In B above, let the positive step be 0.200 µm and the negative one 0.201 µm. Each fits its own reading. A negative edge exactly 0.20 µm from zero would let the negative step resolve, while the target at −0.20 µm still counts as unresolved. The lone negative point returns and the lower facing count no longer suffices. The same argument works for [any positive mismatch allowance](RING_LAG_MISMATCH.md).

We can keep the target and change the calibration reading. Suppose the positive step can be at most 0.18 µm. If the two distances differ by at most 0.02 µm, the negative step cannot exceed 0.20 µm. Since that step resolved, the edge must be strictly closer. **One count suffices through 0.02 µm**, including equality.

![The original records have no positive margin for unequal steps. Other readings can protect the same count choices through 0.02 µm or strictly below 0.04 µm. A separate example distinguishes when the history, target and a four-count match become possible.](r433/lag_mismatch.png)

Why save the raw positions in the tank? If the zero we use moves to the right, the distance to the right endpoint gets shorter and the distance to the left endpoint gets longer. A zero error can therefore enter the difference twice. Check the zero, both endpoints, the approach direction and changes over time. These examples give no measured camera accuracy.

[Check a record](r433/REPLAY.md#reader) · [Why equality matters](r433/REPLAY.md#isolated-contacts) · [What is hardest to do in water?](RING_LAG_MISMATCH.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Did the reference stay at the same zero?

Keep the unresolved reading in B and both signed changes in circulation. Change the calibration. One forward endpoint is at +0.11 µm and a backward endpoint in another check is at −0.19 µm. Each step moved far enough to resolve its direction. If both started from the same zero, their distances add to 0.30 µm wherever that zero was between them. The two edges have to be closer than those steps, so their distances add to **less than 0.30 µm**.

To match with the lower facing count saved, the two explanations need opposite offsets. One needs the negative edge at least 0.20 µm from zero and the other needs the positive edge at least 0.10 µm away. Their sum would be at least 0.30 µm. That rules out a match. With different zeros the distances can add to more than 0.30 µm and [four counts can be necessary](RING_LAG_ZERO.md).

![The first plot shows the excluded corner where a match needs both edges. In another record the first six and last ten matching orders require zeros on opposite sides of 0.01 µm.](r434/lag_zero.png)

The second plot asks how many comparisons could match at the same setting. With positions alone, hidden horizontal alignment and all four counts, **26 disjoint comparisons are possible but at most 20 together**. Six need a zero below 0.01 µm. Ten others need one above it. Counting every possibility together would overstate what could happen at one setting.

We can check whether one zero fits the raw endpoints. To establish how stable it really was, repeat the zero check through the filled tank, keep the times and directions of approach, and compare the readings. The examples give no measured accuracy in water.

[Check a record](r434/REPLAY.md#reader) · [Which shortcuts survive](r434/REPLAY.md#which-shortcuts-survive) · [What is hardest to do in water?](RING_LAG_ZERO.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Could the zero move and come back?

In the two checks above, a match with the lower count needs the first zero below +0.01 µm and the second above +0.01 µm. They can be as close as we like on opposite sides of that point. [Any positive allowance for motion](r435/REPLAY.md#the-narrow-b-corner) can therefore change the decision from one count to four.

A different calibration of the same Narrow B reading has a margin we can calculate. Keep both signed changes in circulation. Make five checks, fixing the zero exactly at the beginning and end. One of the three interior checks tells us how far the negative edge can be from zero. The other two leave room for motion.

Suppose the zero can move by at most 0.015 µm between checks. At the second check it can be at most 0.015 µm from the starting position. At the fourth it has to be within that same distance to get back in time. **At the middle check it can be twice as far away.**

![Two orders of the same five observations. The allowed zero reaches 0.015 µm at check two and 0.030 µm at check three. Moving the informative check from second to third changes the minimum from one count to four.](r435/lag_sequence.png)

The informative check ends the backward step at −0.18 µm. For a misleading match, that step must have traveled **more than** 0.20 µm. Its starting position must therefore be above +0.02 µm. Only the middle check can reach it. At exactly +0.02 µm the step would be too short to resolve against the required edge.

That gives us a question to ask of the tank measurements. Did independent zero readings, taken through the filled tank at each check, constrain the motion closely enough? Keep the readings, their uncertainties and times. A fit shows that a particular sequence could have happened. Returning to the start alone leaves the middle in doubt.

[Worked example](RING_LAG_SEQUENCE.md) · [Follow one match](r435/REPLAY.md#follow-one-match-from-the-raw-record) · [Check a record](r435/REPLAY.md#reader) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Which zero reading matters most?

Keep the informative check in the middle. Now let each of the five checks have its own independent reading of the physical zero. Keep positions and both signed changes in circulation. Suppose every zero reading is **0 ± 0.010 µm**.

One fit keeps the zero stationary. Another goes from +0.010 to −0.010 µm in a single step. Both give the same answer for the record. The middle zero cannot exceed +0.020 µm, so **one count suffices**.

![Two sequences of five zero positions. The larger change stays inside all the reading intervals. A smaller change can reach a position that permits a match only after the individual readings are discarded. The lower plot shows the error limits protecting one count.](r436/lag_readings.png)

What if we kept only the largest possible change, 0.020 µm? The red sequence changes by at most 0.015 µm per step but reaches +0.0275 µm in the middle. A misleading match then becomes possible. Four counts are needed under that weaker description of the calibration.

**The middle reading alone protects one count through an error of 0.020 µm.** Exact readings at all four other checks cannot do that if the middle one is missing. This gives a practical reason to keep the readings and their uncertainties alongside the raw positions and times. It leaves open whether the same physical zero can be located that closely through water, or whether one error might affect all the readings.

[Worked example](RING_LAG_READINGS.md) · [Why equality matters](r436/REPLAY.md#why-contact-matters) · [Check a record](r436/REPLAY.md#reader) · [What is hardest to do in water?](RING_LAG_READINGS.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What if every zero reading shares one error?

Suppose the same scale is used to read the zero at all five checks. We know its offset only to **±0.015 µm**. Each reading still has a separate allowance of **±0.010 µm**. Could a true middle position above +0.020 µm now appear to be 0?

The raw endpoint positions independently fix the zero at the first and last checks. The scale also reads 0 there. So the shared correction has to fit inside ±0.010 µm. Otherwise the individual error at an end would have to exceed its allowance. Add the middle reading’s own allowance and the middle zero can just reach +0.020 µm. The misleading match needs it to go farther. **One saved count still suffices.**

![A sequence with the middle zero at +0.02375 µm fits separate corrections. The correction needed there falls outside the interval allowed by the end checks. The bottom plot shows when the minimum increases from one to four saved counts.](r437/lag_bias.png)

If each reading can take a separate correction, the middle zero can reach +0.025 µm and we need four counts. We also need four if the correction is shared but both end checks locate the zero only to ±0.010 µm. In that last case the largest possible change between consecutive checks stays at 0.020 µm. A shared shift can move both ends of a difference together.

**Which readings would we keep?** At these allowances, keep the middle reading and a reading at either fixed end. The [test of all 32 subsets](r437/REPLAY.md#which-readings-to-keep) also explains why the middle reading on its own no longer suffices. For a tank record, keep the raw positions and how each was measured. If the endpoints and zero are read on the same scale, its offset may affect both.

[Worked example](RING_LAG_BIAS.md) · [Why the sign of a change matters](r437/REPLAY.md#the-same-absolute-changes) · [Check a record](r437/REPLAY.md#reader) · [What is hardest to do in water?](RING_LAG_BIAS.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Which scale located the endpoints?

Suppose we read both ends of a calibration step on the same scale as the zero. If the scale shifts, all three readings shift together. The difference between an endpoint and the zero stays the same. In the five-check example above the middle reading now suffices on its own. It tells us how far the zero can lie from the two indicated endpoints.

There is a catch. The physical zero still has to fit inside an interval located independently of that scale. To see why this matters, take two checks that both read 0. Keep both signed changes in circulation. In these examples we need four counts if the first zero can fall strictly below a threshold and the second strictly above it. Otherwise one count suffices.

![Two plots of possible physical zero positions against the common correction. On the left the fixed threshold alone can be crossed. On the right the threshold that moves with the scale alone can be crossed.](r438/lag_reference.png)

Choose one correction along the horizontal axis. The two checks can use any heights in the same shaded vertical slice. The solid blue line applies when another reference located the endpoints. The dashed line applies when the same scale located them.

On the left the zero can rise from +0.005 to +0.015 µm. That crosses the blue line. A correction of +0.010 µm puts the dashed line beyond reach. On the right the physical zero can never rise above +0.010 µm. It can only touch the blue line. But the correction can bring the dashed line down to +0.005 µm, where the zero can cross it.

Within each plot the two interpretations agree on **every possible physical path and correction** before the record is tested. Even a perfect list of possible movements would leave out which scale the endpoints came from. For a tank check, record the reference for each position, including how we established the physical limit.

[Worked examples](RING_LAG_REFERENCE.md) · [Missing readings](r438/REPLAY.md#an-unread-middle) · [Check a record](r438/REPLAY.md#reader) · [What is hardest to do in water?](RING_LAG_REFERENCE.md#what-is-hardest-to-do-in-water) · [Next task](../../SESSION_HANDOFF.md#next-task)

## How much does the release matter?

Keep the 8 mm gap but reduce the initial core scale from 2 to 1.8 mm. The area containing half the starting circulation now **grows by 0.56 mm²/s** at release. That ring on its own would spread at **8.77 mm²/s**. The partner still makes a large difference.

We checked nine releases, changing circulation, core size, gap or tilt one at a time. The partner slowed spreading in all nine and reversed it in six. The other two cases with positive area growth were a 9 mm gap and a 25° tilt per ring. [The nine comparisons](RING_SENSITIVITY.md)

![All nine arrows from the single ring to the pair point toward slower spreading. Six cross zero into the shaded region where the area starts shrinking.](r349/preparation.png)

## What a weakening peak can hide

A weaker peak can go with a smaller area. At a **9 mm gap**, the model predicts that the area enclosing half the original circulation starts shrinking above **3,817 mm²/s** per ring. The peak needs about **3,865 mm²/s** to start strengthening. In between, the mean rotation inside the contour rises while the strongest rotation falls.

We found this ordering at [all seven geometries](RING_ONSET.md). The nine archived releases each fell outside their own interval of disagreement. The intervals come from scaling both rings together at fixed geometry.

![Thresholds for area loss and peak growth at seven geometries. The 9 mm gap example shows where a shrinking area and a fading peak coexist.](r350/onset.png)

## A first rate can overstate the final change

If the isolated ring kept spreading at its initial rate, the area enclosing half its original swirl would grow 2.01% in 20 milliseconds. In [41 saved views of the ring](RING_SNAPSHOTS.md) it grew **1.30%**. The inner quarter spread less than the outer region. The core also changed shape. We could measure the half-area change to within 0.00166 percentage points on those fields. A second ring could complicate the measurement as the cores approach each other.

![The isolated ring's half-circulation contour changes shape. The area enclosing half the original circulation grows 1.30% in 20 milliseconds.](r340/area.png)

## What slowed the spread?

Stretch a short part of the ring and the same water fits into a smaller cross section. In the isolated ring, some parts of the core stretch and others shorten. At release those effects balance across the area holding half the original swirl. As the ring moves, more water flows inward through that perimeter than outward.

Over 20 milliseconds this inward flow took **0.741 percentage points** off the predicted growth. Viscosity continued to spread the rotation and added back **0.030 points** beyond the initial prediction. That accounts for the drop from 2.011% to 1.300%. To measure the partner's effect we need a single ring of the same age for comparison. [How we separated the two contributions](RING_BALANCE.md)

![Inward flow increasingly offsets viscous spreading. Together they account for the observed growth over 20 milliseconds.](r341/balance.png)

## What happened to the original water?

Imagine marking all the water inside the half-circulation boundary at release. After 20 milliseconds that water occupied **0.515% more area** and held **98.621% of its starting circulation**. Viscosity carried rotation across its edge. To capture the original amount of circulation we needed **1.300% more area** than at release. [Following the water](RING_MATERIAL.md)

![The boundary following the water and the contour enclosing half the original circulation separate. The area of the marked water grows and its circulation falls.](r342/material.png)

## How much water do the outlines share?

At 20 milliseconds **92.50% of the marked water** lay inside the half-circulation contour. Of the water inside at that instant, **9.30%** had started outside. Those percentages use different totals. The contour enclosed 0.8191 mL at release and 0.8353 mL at the end. The orange and teal areas nearly cancel when we subtract one from the other. The teal area lies farther from the axis on average, so it sweeps out more water per square millimetre. [Measuring the overlap](RING_OVERLAP.md)

![Orange marks original water outside the contour. Teal marks water that started outside and is now inside. Both are visible at 20 ms.](r343/overlap.png)

## Does water still enter a shrinking contour?

Yes. At the **8 mm gap**, mark the water inside the half-circulation contour at release. As the marked section shrinks, the contour takes in outside water on one side and leaves marked water behind on the other. The two rates differ by **8.78 mm²/s**. The marked section shrinks by **10.16 mm²/s**, so the contour shrinks by **1.38 mm²/s** overall. At **9 mm** the same balance tips the other way. The marked section shrinks by only 8.28 mm²/s. [Where water enters and leaves](RING_EXCHANGE.md)

![At 8 mm, arrows show where the contour overtakes the water and where it falls behind. The marked section shrinks faster than the net rate of entry.](r344/exchange.png)

## Can the peak weaken while the water spins faster on average?

Yes. At 9 mm the marked water loses some circulation through viscosity, but its cross section shrinks faster in proportion. Its mean rotation starts rising at **0.252 per second**, even as the strongest rotation falls. At 8 mm the marked mean rises at **0.467 per second**. In isolation it falls at **0.697 per second**. These rates tell us what happens at release. How long the effect lasts remains open. [Following the same water at release](RING_SPIN.md)

![At 9 mm the marked mean rises while the peak and the mean inside the fixed-circulation contour fall.](r345/spin.png)

## How much of the water starts spinning faster?

At **9 mm**, local rotation increases over **50.78%** of the marked area. That part carries **50.66%** of the marked circulation. The dividing line curves around the peak, which lies just on the weakening side. At **8 mm** the gaining side covers **51.66%** of the area, compared with **46.54%** in isolation. Both pairs have a narrow majority gaining rotation, even though only the closer pair starts packing half the original circulation into less area. [Map, signed rates and uncertainty](RING_PARTITION.md)

![Facing sections with stronger rotation in teal and weaker rotation in rust. The enlarged views show the line separating them and the peak.](r346/partition.png)

## Does a smaller area mean a narrower core in both directions?

At **8 mm**, the boundary enclosing half the original circulation starts flattening. Its shorter semiaxis shrinks at 8.96 mm/s and its longer one grows at 8.72 mm/s. At **9 mm** the shorter one shrinks at 6.54 mm/s and the longer one grows at 6.65 mm/s. The area falls at the smaller gap and rises at the larger one. Following the same water, we find the two widths moving in opposite directions at both gaps even though the marked area shrinks in both cases. [How we measured the two widths](RING_WIDTH.md)

![Equivalent ellipses for the facing sections. In isolation both semiaxes grow. The partner makes the shorter one shrink and the longer one grow faster.](r347/width.png)

## How quickly can one ring flatten on its own?

In the first saved view after release, just **0.5 milliseconds** later, the isolated ring had already flattened. The long direction of its half-circulation section had turned through 29°. By 20 milliseconds the shorter axis had shrunk **4.16%** and the longer one had grown **5.70%**. The area grew **1.30%**. The same water we marked at release also flattened and occupied more area. We need a single ring of the same age to tell how much of the flattening comes from the partner. [How both widths changed](RING_SHAPE.md)

![Changes of both widths and area for the marked water and the fixed-circulation section. The long axis of the latter turns through 73 degrees in 20 milliseconds.](r348/shape.png)

## Why we tested water that moves in a straight line

Before we trust a small change in rotation, we need to know how much rotation the numerical method can introduce on its own. Our liquid-water solver reproduced [the speed of sound](LIQUID_IMEX.md) and [viscous slowing between parallel layers](VISCOUS_WATER_2D.md) on resolved tests. Rotating water has been harder. An earlier [rotating test](DISK_MASS_BALANCE.md) missed its local accuracy target. A later [test on a moving vortex](ELLIPTIC_GRADIENT.md) cut the number of patches with the wrong sign of circulation change from 22 to 10 out of 5,212, while increasing the largest acceleration error.

We stripped the problem down to a cooler patch of water drifting with its surroundings. With uniform pressure and velocity and no heat exchange, it should simply travel with the water. Two plausible ways of moving mass and energy across the grid failed in different ways.

- **Moving mass at the average density** carried the patch at the right speed in this test. For some temperature patterns, keeping pressure constant would then require [more energy than the system has available](ISOBAR_BUDGET.md).
- **Moving mass and energy together to preserve pressure** kept pressure steady at the initial instant. It also moved the excess mass in the cooler patch too fast and [added a turning effect](ISOBAR_MOMENTS.md) with no applied torque. At 0.5 mm spacing, the speed errors were 3.74 and 7.47 micrometres per second along the two axes. Halving the spacing had cut those errors about fourfold. [Smooth patch and grid checks](SMOOTH_MOMENTS.md)

That second rule remains a diagnostic. A calculation intended to tell us what makes water spin faster must account for where its angular momentum comes from.

**A cell can report the wrong pressure before anything moves.** Water at several temperatures can share one pressure. Treating the [average mass and energy](WATER_AVERAGES.md) in a square as one uniform state gave a [false acceleration](WATER_FORCE.md) of 1.17 m/s² RMS at 0.39 mm spacing. Sampling the pressure slope once added another 7.01 m/s² RMS of error. [Two samples](WATER_GAUSS.md) cut that extra error to 0.000033 m/s². With full pressure inversion, [using the four neighbors](WATER_COVARIANCE.md) to estimate the variation inside each square reduced the original 1.17 m/s² error to 0.000792 m/s².

**Moving the water between cells still changes the pressure reading.** With exact motion, using the neighbors cut the [false rate of pressure change](WATER_COVARIANCE_RATE.md) from 65.31 to 0.0442 Pa/s. With the usual centered rule for moving mass and energy it fell from 261.10 to 195.84 Pa/s. Using [four cells to move mass and energy](WATER_FOURTH.md) across each face brought the remaining error down to **0.445 Pa/s**. The cooler patch moved at the correct speed with no false torque in the two-cell check.

The [remaining pressure test](../../SESSION_HANDOFF.md#deferred-translation) is on hold. [Return to the next measurement](#what-we-want-to-measure-next) · [What a tank experiment would require](#from-the-model-to-the-tank)

## About the figure

The [plotting script](../../physics_first/plot_ring_overview.py) sweeps the [saved axisymmetric section](ring-evolution/n16_L80_s4_fields.npz) through 270°. The surface shows 10% of the sampled peak vorticity, the local measure of rotation. The cut faces also mark 40% and 70%. The surface helps locate the core. The numbers come from separate [whole-section measurements](r291/sections/n16_L80_s4.csv), checked against the [published sensitivity study](r291/ring_summary.json). The widths describe the two principal directions of the vorticity distribution. Effective area weights the strength of rotation throughout the section, so its percentage change differs from that of the product of the widths.

To reproduce the figure from the repository root with NumPy and Matplotlib, run `python3 -m physics_first.plot_ring_overview ring-section.png`. Add `--preview` for a 400 × 250 version. The [research index](README.md) links to the individual studies. The repository also preserves an [earlier tracer animation](../../README.md#earlier-visualization-and-boundary-control-work) made by prescribing the motion.
