# Project direction — physics and engineering first

**[Can one vortex ring make another tighten?](docs/physics-first/OVERVIEW.md)**

The [illustrated overview](docs/physics-first/OVERVIEW.md) explains [how far we are from doing this in water](docs/physics-first/OVERVIEW.md#how-far-are-we-from-doing-this-in-water) and [what might go wrong first](docs/physics-first/OVERVIEW.md#what-might-go-wrong-first). [Next calculation](SESSION_HANDOFF.md#next-task) · [Water experiment questions](#what-is-hardest-to-do-in-water)

## When to update main

**Publication preference · 28 December 2026 · R440.** The owner wants future strategy and highlights of past research on `main`, where readers find the [README](README.md) and [overview](docs/physics-first/OVERVIEW.md). This update covers those documents and their navigation and project records. Ordinary `Continue` work stays on `research/water-vortex-limits`. When publishing a summary, check which commits would go with it. The preference for public summaries does not authorize moving unrelated work or a backlog of research commits onto `main`.

R437 advanced both branches to `5a203a3`. The following record preserves the decision for that milestone.

**Recording milestone · 28 December 2026 · R437.** The [scientific R428 result](docs/physics-first/RING_LAG_JOINT.md) answers the question set in R435. At the [previous main tip](docs/physics-first/RING_SIDES.md) (`f502a37`), comparing the two sides of one ring captured most of the slowing caused by its partner. The subsequent studies ask how to measure that slowing from one velocity map and how to recognize misleading tracings.

1. **What should we save?** Keep the two starting heights, four signed movements and both signed changes in circulation. Require the same two offsets to fit the sign and reading together. At center shifts from −0.35 to −0.25 µm and true offset magnitude at most 0.25 µm, save all four counts. A reliable sign permits reading error through **0.025 µm**. Above it all three Narrow comparisons can still match. At shifts from −0.001 to +0.001 µm and a 0.20 µm bound, the lower facing and upper far counts and sign suffice throughout. The [overview](docs/physics-first/OVERVIEW.md#what-we-want-to-measure-next) gives both examples. The [complete rule](docs/physics-first/r428/REPLAY.md#the-least-number-of-counts) covers zero, one, two and four counts, positions alone, horizontal alignment, and failure even with four.
2. **Can we reproduce it?** Yes. The [independent calculation](docs/physics-first/r428/REPLAY.md#independent-proof-over-the-continuum) and direct method agree on all 90,188 thresholds and 279,076 decisions. Both the R427 baseline and [R428 clean replay](docs/physics-first/r428/resources.txt) passed. R428 reproduced 490 files and 13 direct tables, the R405 audit, 2,211 prerequisite and 2,263 targeted tests, extended checks and 21 reader commands. The [README](README.md) links the evidence. Tank calibration and launch repeatability remain open.
3. **Is the branch ready?** The scientific checks support a fast-forward. The [review](REQUEST_LOG.md#r437--2026-12-28--joint-offset-measurements-and-conditional-update-of-main) covers all changes from `f502a37`, including earlier studies, workflow records, private material and links. The R437 authorization applies only to this verified candidate. Publish the research commit, verify the live research tip, recheck both histories, then advance `main` only if all checks still pass. Verify both branches and the README links afterward. Report the exact commit in the delivery message.

Keep `research/water-vortex-limits` checked out for the [next task](SESSION_HANDOFF.md#next-task). R437 authorized only its verified research commit. Any later research milestone needs its own authorization to advance `main`. Preserve both histories if they diverge.

### Original criteria from R435

The [planned step](SESSION_HANDOFF.md#historical-scientific-r428-task) combined one calculation, independent verification, a fresh replay, practical guidance and a review since the live main tip. A verified finding of no improvement also met the scientific criterion. A failed control, unresolved discrepancy or incomplete replay would leave the milestone open. The scope stopped at the joint observation on the 0.8 µm grid.

## Research record

**Scientific R434 · 30 December 2026 UTC.** [Can one checked zero change what we need to save?](docs/physics-first/RING_LAG_ZERO.md) In the new calibration of Narrow B, keep both signed changes in circulation and allow ±0.02 µm uncertainty in the zero position. One saved count suffices if both checks use the same zero. Separate zeros require four. Keeping only the range of each edge loses that distinction. In another modeled record, 26 disjoint comparisons can match across settings, at most 20 at one setting. [Figure](docs/physics-first/r434/lag_zero.png) · [Reader and thresholds](docs/physics-first/r434/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R433 · 30 December 2026 UTC.** [How closely must opposite calibration steps agree?](docs/physics-first/RING_LAG_MISMATCH.md) With the original Narrow readings and both signed circulation changes, any positive allowance for mismatch removes the guarantee. In A even four counts can agree. In B the minimum rises from one to four. With other readings, the same targets retain the smaller choices through 0.02 µm in one test and strictly below 0.04 µm in another. [Figure](docs/physics-first/r433/lag_mismatch.png) · [Reader and thresholds](docs/physics-first/r433/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R432 · 30 December 2026 UTC.** [Can paired calibration steps settle a saved record?](docs/physics-first/RING_LAG_STEPS.md) In two modeled Narrow examples with both signed circulation changes, equal and opposite steps narrow the possible edges of the unresolved band. In A two saved counts suffice where even four could otherwise agree. In B one suffices where four would otherwise be needed. The actual step magnitudes must be checked through the filled tank. [Figure](docs/physics-first/r432/lag_steps.png) · [Reader and examples](docs/physics-first/r432/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R431 · 29 December 2026 UTC.** [Can unequal edges change which saved counts suffice?](docs/physics-first/RING_LAG_EDGES.md) Yes. In a modeled Narrow example with both signed changes in circulation, keep the unresolved reading +0.35 µm, error at most 0.25 µm and the positive edge at +0.10 µm. At a negative edge of −0.199 µm one count suffices. At −0.200 µm four are needed because one extra true offset becomes possible at the wrap. [Figure](docs/physics-first/r431/lag_edges.png) · [Edge pairs and reading ranges](docs/physics-first/r431/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R430 · 29 December 2026 UTC.** [What can one calibration report tell us?](docs/physics-first/RING_LAG_REPORT.md) An unresolved direction can still come with a decisive reading. In one modeled Narrow example with both signed circulation changes, a band of ±0.05 µm and reading error up to 0.025 µm, all four counts can match at zero. At +0.025 µm two counts suffice. At +0.026 µm one suffices. The audit uses only the fields actually saved. [Figure](docs/physics-first/r430/lag_report.png) · [Reading ranges and examples](docs/physics-first/r430/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R429 · 28 December 2026.** [What if the direction is unresolved near zero?](docs/physics-first/RING_LAG_BAND.md) Two offsets on opposite sides of zero can both give an unresolved direction and a reading of zero. In both Narrow examples, any positive band and any positive reading error can leave all three signed comparisons ambiguous even with four counts. Across the ten modeled maps the least counts for every report then depend only on the true offset bound and the shift interval. [Figure](docs/physics-first/r429/lag_band.png) · [Rule and reader](docs/physics-first/r429/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R428 · 28 December 2026.** [When does knowing the sign help?](docs/physics-first/RING_LAG_JOINT.md) With signed circulation changes, a separate sign and four counts distinguish the three Narrow comparisons through **0.025 µm** of reading error for center shifts from −0.35 to −0.25 µm and true offsets bounded by 0.25 µm. Near zero, for shifts from −0.001 to +0.001 µm and a 0.20 µm bound, two counts and the sign suffice at every error radius. These are model limits on a 0.8 µm grid. [Figure](docs/physics-first/r428/lag_joint.png) · [Rule and reader](docs/physics-first/r428/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R427 · 28 December 2026.** [Which counts will work before the offset is read?](docs/physics-first/RING_LAG_PLAN.md) On the 0.8 µm grid, choose counts using the independent bound alone if one choice must work for **every reading** and the error radius is positive. For center shifts in [−0.35,−0.25] µm and true offsets of magnitude at most 0.25 µm, four counts with an exact offset separate all three Narrow comparisons with signed circulation changes. With any positive error, two different offsets can both report zero and leave all three unresolved. These are limits on the modeled records. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R426 · 28 December 2026.** [How much error can the offset reading tolerate?](docs/physics-first/RING_LAG_ARC.md) On the 0.8 µm grid with the center shift in [−0.001,0.001] µm, two counts separate all three Narrow comparisons with signed circulation changes at **+0.300 ± 0.099 µm**. At +0.201 and +0.399 µm any positive error radius can leave all three unresolved even with four counts. Two different true offsets can explain the same record. These are model limits. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R425 · 28 December 2026.** [The exact offset between the vertical grids can matter even when we know its sign](docs/physics-first/RING_EXACT_LAG.md). At 0.8 µm spacing and a center shift in [−0.001,0.001] µm, **three** comparisons still match at +0.2005 µm even with both signed circulation changes and all four reference counts. At +0.201 µm, saving the lower facing and upper far counts separates all three. Both results keep the starting heights and four signed movements. These are model limits. · [Next task](SESSION_HANDOFF.md#next-task)

**[Project retrospective · 24 December 2026](PROJECT_ASSESSMENT.md)** — What it takes to tell slower spreading from actual contraction, and what we could measure in a tank.

**[What is hardest to do in water?](#what-is-hardest-to-do-in-water)** Keep this question open as the evidence accumulates.

**Scientific R424 · 27 December 2026.** [Save the sign of the difference between the vertical grids](docs/physics-first/RING_LAG_SIGN.md). At 0.8 µm spacing, with both starting heights and four movements, the lower facing count and upper far count now handle center shifts throughout **[−0.2, 0.2] µm** if the grids differ by at most 0.2 µm. This requires known horizontal alignment or both signed circulation changes. With positions alone and unknown horizontal alignment, even a tiny crossing of zero can leave **20 conflicts** on the ten modeled maps. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R423 · 27 December 2026.** [Keep both calibration endpoints](docs/physics-first/RING_INTERVALS.md). At 0.8 µm spacing the lower facing count and upper far count separate the tested pairs throughout **[−0.2, 0] or [0, 0.2] µm** with both starting heights and four movements saved. Yet [−0.001, 0.001] µm can leave **36 conflicts**, three even with both signed circulation changes and all four counts. These are possibilities on ten modeled maps with uncertain alignment. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R422 · 27 December 2026.** [Save the lower reference count on the facing side and the upper count on the far side](docs/physics-first/RING_GAPS.md). With both starting heights, four signed movements and the direction of the common center shift, these **two counts** separate every tested pair through 0.2 µm of shift at 0.8 µm spacing. With both signed changes in circulation, the lower facing count alone suffices. These limits apply to the ten modeled maps. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R421 · 27 December 2026.** [Knowing which way both reference centers shifted](docs/physics-first/RING_SIGNS.md) can separate all the tested pairs at 0.8 µm spacing. Keep both starting heights, the four signed movements and all four reference gap counts. A center shift of **at most 0.2 µm** then works even with half a step of uncertainty in local alignment. Omit the gaps and even knowing both directions can leave 36 possible conflicts. These are model results. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R420 · 27 December 2026.** [Two uncertainties together](docs/physics-first/RING_COUPLING.md) can leave **36 possible conflicts** even with both starting heights and four reference gap counts saved. At any spacing strictly between ⅔ and 1 µm, arbitrarily small positive allowances on local phase difference and common reference displacement suffice. Either zero allowance resolves all. Three conflicts also fit both signed circulation changes on Narrow. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R419 · 27 December 2026.** [Different local phases](docs/physics-first/RING_LAG.md) can raise the possible conflicts on movements alone **from 56 to 66**, even for a tiny known difference. With exact reference centers, the starting height difference still resolves every conflict. Saving whether the two reference gaps are equal on each side also works. With signed circulation, the facing answer alone suffices. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R418 · 27 December 2026.** At 0.8 µm spacing a [bound on the difference of the two center shifts](docs/physics-first/RING_MISMATCH.md) of **0.2 µm** separates all 56 comparisons even with up to 0.4 µm of uncertainty per center. Keep both gap readings per side with the starting heights and four movements. At 0.201 µm of allowed difference three signed conflicts can return. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R417 · 27 December 2026.** [Different displacements of the two reference centers](docs/physics-first/RING_UNEQUAL.md) can restore **36 conflicts at arbitrarily small offsets**, even when both starting heights are saved. Keep both gap counts per side. At 0.8 µm between marks, this separates all cases for a known pair of shifts. With only a bound on each shift, three signed conflicts return just above 0.1 µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R416 · 27 December 2026.** [Keeping the starting height difference](docs/physics-first/RING_BASELINE.md) with all four movements **resolves all 56 conflicts** when the two local center references have a common offset. The difference between explanations is one step in 36 cases and two in 20. A common shift cancels, even if the alignment is unknown. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R415 · 27 December 2026.** [A fixed reference](docs/physics-first/RING_ORIGIN.md) can give identical gap counts for two different outline patterns. Even a **known 0.001 µm difference of origins** leaves three conflicts with signed circulation on the 0.8 µm grid. At exactly half a step the reference works again. It always reverses the answer to whether the two gaps are equal. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R414 · 27 December 2026.** For 0.8 µm between marks, [reporting the vertical offset](docs/physics-first/RING_ALIGNMENT.md) as 0.6 µm with **any positive uncertainty** leaves three conflicts that also fit the signed circulation changes. Reporting zero with uncertainty below 0.2 µm rules them out. The grid stays fixed during both drawings. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R413 · 27 December 2026.** With a [missing image offset](docs/physics-first/RING_HIDDEN.md), **all four signed movement counts can still leave 56 conflicts** strictly between ⅔ and 1 µm per step. Three also agree in signed circulation. Their explanations require different vertical alignments. Keeping the upper reference gap resolves all three. Keeping whether the two gaps are equal resolves all 56. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R412 · 27 December 2026.** [Two saved steps](docs/physics-first/RING_ANCHORS.md) can mean a true vertical movement of 1 or 2 µm. **Knowing whether the two reference gaps take equal numbers of steps** resolves the distance throughout the five-position model. Without that reference, keeping “uncertain” as a third answer alongside the directions distinguishes the two groups on any one grid. An isolated reading can still be ambiguous. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R411 · 27 December 2026.** [Did either outline move vertically by more than 1.5 µm?](docs/physics-first/RING_VERTICAL.md) With all four directions, one answer separates the two groups for **every offset through ⅔ µm between saved marks**. A match is possible at every spacing above ⅔ and below 1 µm. At exactly 1 µm the five modeled positions align again. Both signed circulation changes can agree in three Narrow examples. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R410 · 27 December 2026.** With [both movement displays saved to tenths](docs/physics-first/RING_ARROWS.md), **keeping left, still or right on both sides** resolves all 19 remaining matches between pairs. With signed circulation the facing side suffices. Without sizes even all four directions leave 66 matches, three with circulation. In every one a 2 µm vertical change can look like a 1 µm change. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R409 · 27 December 2026.** [Keeping one decimal place](docs/physics-first/RING_DISPLAY.md) can give **the same movement reports for incompatible and accurate pairs**. At 0.54 µm between image marks, two pairs on Wide both report −0.7 and +0.7 µm. Their signed circulation changes can also agree. Saving hundredths keeps all opposite groups distinct on the ten maps for increments through 1 µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R408 · 27 December 2026.** With both signed circulation changes required, **the closest gap between two movement records drops from 0.8660 to 0.0671 µm** when the marks move from 0.500 to 0.501 µm apart. The [Wide comparison](docs/physics-first/RING_CLEARANCE.md) approaches (2 − √3)/4 µm from above. Against a known original the gap stays above √3/4 µm. Both limits depend on keeping the final movements at full precision. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R407 · 27 December 2026.** [Saving x and z before projection](docs/physics-first/RING_COMPONENTS.md) keeps **opposite groups distinguishable through 1 µm per step**. Two pairs on Wide that agreed at ¾ µm when rounded along flight now differ by at least 0.10048 µm on the facing side. Just above 1 µm, 106 comparisons can match on both movements and both signed circulation changes. Sixteen still report movement on both sides. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R406 · 26 December 2026.** [With one ruler marked every ½ µm](docs/physics-first/RING_ROUNDING.md), **no two pairs of drawings from opposite groups give the same movements** on any of the ten maps. A match becomes possible just above (1 + √3)/4 µm per step, about 0.683013 µm. The exact limit fails. When both signed circulation changes must also agree, only 13 → 17 against 23 → 12 approaches that limit. It does so on all three Wide maps. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R405 · 26 December 2026.** [Halving the reference shift](docs/physics-first/RING_FRONTIER.md) to ±0.06659 µm per tracing puts the first match on **Wide at ¼ µm of error per saved coordinate**. Two pairs of tracings can give the same movements and signed circulation changes even with a perfectly steady reference. Narrow needs 0.29984 µm per coordinate at half shift. They tie at a reference allowance of (√3 − 1)/8 ≈ 0.09151 µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R404 · 26 December 2026.** A [reference shift between tracings](docs/physics-first/RING_REGISTRATION.md) of **±0.1332 µm** can hide both movement differences on Narrow when each saved coordinate can be off by ⅙ µm. The signed circulation changes can agree too. A constant offset cancels. Keeping the original spacing known leaves only two shifts to close the gap. The first match then needs ±0.5580 µm at a coordinate allowance of ⅛ µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R403 · 26 December 2026.** [Keeping both outline movements](docs/physics-first/RING_MOVEMENTS.md) raises the first ambiguous match from **⅓ to ½ µm of allowed spacing error** when both signed circulation changes must agree. At the earlier bound the two changes in spacing can agree even while the movements differ by 0.533 µm on each side. The first match now occurs on Wide. With a known original the combined bound rises from 0.2500 to 0.8660 µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R402 · 26 December 2026.** [Reusing saved outline coordinates](docs/physics-first/RING_REUSE.md) raises the first spacing bound from **0.2165 µm to 1/3 µm**. At that error an incompatible pair of tracings and a pair with two accurate estimates can show the same changes in spacing and circulation on each of the three modeled Narrow maps. With a known original the earliest combined match stays at 0.2500 µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R401 · 26 December 2026.** An [error in recorded spacing](docs/physics-first/RING_CONTACT.md) of about **0.2165 µm per tracing** can hide the difference between incompatible and accurate pairs. At this first overlap, requiring both circulation changes to agree cuts 96 possible matches to three on the ten modeled maps. With a known original the combined readings first match at 0.2500 µm. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R400 · 26 December 2026.** [The change in outline spacing along flight](docs/physics-first/RING_SEPARATION.md) distinguishes all **377 possible circulation matches** between incompatible and accurate pairs. The closest gap is 0.866 µm on the ten modeled maps. This result assumes exact positions from five choices. Two estimates can still be wrong together. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R399 · 26 December 2026.** [Half the numerical allowance](docs/physics-first/RING_ALLOWANCE.md) permits **44 disjoint matches** between incompatible and accurate pairs of tracings. All 44 come from the Narrow grid placement. Across the ten modeled maps the first match appears just above 11.09% of the allowance. Reaching 66 disjoint matches takes just over 91.61%. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R398 · 26 December 2026.** [Checking all tracings together](docs/physics-first/RING_COEXIST.md) gives a maximum of 66 disjoint matches between incompatible and accurate pairs, summed over the ten maps. The same numerical values must work for every match on a map. Two Wide maps show why agreement two at a time is insufficient. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R397 · 26 December 2026.** [Reusing the same numerical terms](docs/physics-first/RING_CONSISTENT.md) rules out 217 of 594 apparent matches between incompatible and accurate pairs of tracings. The remaining 377 have exact solutions one comparison at a time. Keep the signed displacement and common velocity data with each reading. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R396 · 26 December 2026.** [Keeping the signs](docs/physics-first/RING_AMBIGUITY.md) separates all 71 exact matches in circulation magnitudes between incompatible and accurate pairs. Allowing for numerical uncertainty still leaves 594 same-map overlaps. A rule based only on the two changes cannot guarantee the correct decision over each entire interval. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R395 · 26 December 2026.** [Large circulation changes](docs/physics-first/RING_ORDER.md) can accompany two accurate tracings. Any warning based on the two magnitudes that stays on as either grows must flag **at least 279 accurate pairs** to catch all 146 incompatible pairs. A common rule for all ten maps raises the lower bound to 474. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R394 · 26 December 2026.** [Circulation changes](docs/physics-first/RING_SIGNAL.md) in all 146 pairs of tracings that cannot both meet the 1% goal. It also changes in **994 of 1,023 pairs where both estimates are accurate**. Resolving a tiny difference on one map says little about which tracing to trust. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R393 · 26 December 2026.** The local slope gives the sign of the change in all **3,000 comparisons** of two tracings. [Integrating the full remainder](docs/physics-first/RING_REMAINDER.md) resolves the 40 signs that were unclear from the endpoint calculation. This holds for the recorded 1 µm moves on the ten reconstructed maps. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R392 · 26 December 2026.** The [difference between the two sides](docs/physics-first/RING_TANGENT.md) persists as the tracing error tends to zero. The slope at the original outlines predicts the sign of all 2,960 clear changes. Another 40 moves have clear local predictions while the measured changes stay uncertain. · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R391 · 26 December 2026.** Even a tracing error shared by both outlines can change the estimate of slowing. On all ten velocity maps the facing outline responded more strongly than the far outline. In **140 of 180 comparisons** with unchanged spacing, the part that reversed with the move was clearly larger than the part that stayed the same. [Why the two sides do not cancel](docs/physics-first/RING_PARITY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R390 · 26 December 2026.** A tracing shift along the ring's direction of flight changes the flow across the outline. A circular approximation predicts the sign of the change in slowing in **all 2,820 comparisons where it predicts a change**. It underestimates the response on the facing side and overestimates it on the far side for each single move. [Why vertical shifts matter more](docs/physics-first/RING_FLIGHT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R389 · 26 December 2026.** Comparing two displaced outlines directly revealed a circulation change in **57 more pairs of tracings**. Of 145 pairs whose slowing estimates cannot both meet the 1% goal, 30 still showed no clear circulation change. One of those pairs gave estimates nearly 2.70 percentage points apart. [Why the decision changes](docs/physics-first/RING_SECANT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R388 · 26 December 2026.** Two tracings of a single map can show that **at least one must miss the 1% goal**, even without the true slowing or the size of a common calibration. This happened in 145 of 3,000 comparisons at 9 mm. In another 450 the estimates could agree and both missed the modeled effect. [How to check the two readings](docs/physics-first/RING_AGREEMENT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R387 · 26 December 2026.** Two tracings of the same modeled velocity map at 9 mm gave estimates of slowing more than two percentage points apart in 140 comparisons. **85 of those** showed no clear circulation difference on either side. The estimates cannot both meet the 1% goal. [Example and figure](docs/physics-first/RING_RETRACE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R386 · 26 December 2026.** A circulation check gave **no clear warning in 36 of 100 misses** at the 9 mm gap. A clear change also accompanied 54 of 148 good estimates of initial slowing. This comparison uses the correct tracing on the same modeled velocity map, a reference we would need to establish in water. [Report and figure](docs/physics-first/RING_LOOP.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R385 · 26 December 2026.** Moving just one outline by 1 µm put **40 of 80 estimates** outside 1% of the partner’s initial slowing at a 9 mm gap. On every modeled map, facing left or down missed with the far side fixed. Far right or up missed with the facing side fixed. A second error could bring the estimate back inside the limit. [All 25 pairs and figure](docs/physics-first/RING_PAIRS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R384 · 26 December 2026.** At a 9 mm gap, moving the two outlines 1 µm each in opposite directions pushed **20 of 40 estimates** outside 1% of the partner’s initial slowing. Moving the facing outline left or down and the far outline the other way gave all 20 misses. Reversing both directions gave 20 passes. The tracings moved over the same velocity maps at release. [Report and figure](docs/physics-first/RING_OPPOSITE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R383 · 25 December 2026.** At the 9 mm gap, moving both outlines by 1 µm on a fixed velocity map leaves **38 of 40 shifts** within 1% of the partner’s initial slowing. Moving left or down at the lower point reading leaves the result unresolved. Moving the whole measurement together preserves every reading. [Report and figure](docs/physics-first/RING_OUTLINE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R382 · 25 December 2026.** A horizontal shear of the grid, sampling windows, outlines and velocities together preserves the net outward flow across each outline. With fixed positions, adding up to **±0.6378 parts per million** of vertical velocity to horizontal velocity keeps all ten modeled estimates at 9 mm within 1% of the initial slowing at release. [Report and figure](docs/physics-first/RING_SHEAR.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R381 · 25 December 2026.** At the 9 mm gap, turning only the reported velocities mixes both circulations into the difference in outward flow. A bound of **±0.3305 microradians** keeps all ten modeled estimates within 1% of the initial slowing on known outlines at release. Rotating the whole measurement together preserves the result. [Report and figure](docs/physics-first/RING_DIRECTION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R380 · 24 December 2026.** At the 9 mm gap, opposite scale errors on the two velocity axes can change the estimated initial slowing about **11.5 times as much** as the same error on both axes. For the ten modeled readings, **155.32 ppm shared** or **13.52 ppm per axis** suffices to stay within 1% on known outlines at release. [Report and figure](docs/physics-first/RING_GAIN.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R379 · 24 December 2026.** At the 9 mm gap, a uniform velocity offset cancels. If errors can vary at every grid point, **35.60 nm/s per component** suffices to keep all ten estimates within 1% of the initial slowing. This worst case uses four recorded grid placements and known outlines at release. [Report and figure](docs/physics-first/RING_VELOCITY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R378 · 24 December 2026.** One correction for 0.500 mm squares keeps the error in the estimated initial slowing **below 1% for all nine modeled releases**. The result covers every shift of the aligned 0.500 mm grid and any common averaging width from a point to a full square. It assumes exact velocities and known outlines at release. The 9 mm gap leaves the smallest margin. [Report and figure](docs/physics-first/RING_SIGNED_TRANSFER.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R377 · 24 December 2026.** Without knowing the true averaging width, the fixed 0.500 mm correction keeps the error in estimated slowing below 1% for **six of nine modeled releases** across every grid shift and width from a point to a full square. All 47 direct checks passed. This first calculation left the 1.8 mm core and the 25° and 35° tilts open. R378 resolved all three. This assumes exact readings and known outlines at release. [Report and figure](docs/physics-first/RING_FIXED_TRANSFER.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R376 · 24 December 2026.** At a 9 mm gap, the fixed correction for 0.500 mm squares underestimates the partner ring’s initial slowing by **at most 0.98574%**. Bounding point readings directly settles the earlier 1% question for every position of the aligned 0.500 mm grid and every common reading width from zero to 0.500 mm. This assumes exact readings and known outlines at release. [Report and figure](docs/physics-first/RING_GAP_POINT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R375 · 24 December 2026.** At a 9 mm gap, all ten direct checks with a 0.500 mm correction passed. The largest underestimate of the slowing reached 0.97903% including sensitivity. The initial bound for every position and width reached 1.00533%, leaving the 1% question open until R376. [Report and figure](docs/physics-first/RING_GAP_WIDTH.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R374 · 24 December 2026.** At the 7 mm gap, a 0.500 mm correction keeps the error in estimated slowing below 0.97674% for every actual square width from zero to 0.500 mm and every grid placement. The earlier synthetic test is resolved. [Report and figure](docs/physics-first/RING_SLOPE_AXES.md) · [Verification](docs/physics-first/r374/REPLAY.md#resolving-the-zero-width-test) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R373 · 24 December 2026.** At the 7 mm gap, a correction for 0.500 mm squares also covers actual widths from 0.490 through 0.500 mm at every grid position. Both widths can vary independently in two other sufficient ranges. [Report and figure](docs/physics-first/RING_TRUE_WIDTH.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R372 · 24 December 2026.** At the 7 mm gap, adding the two-direction interaction with its signs makes 0.418–0.500 mm sufficient for every grid position with true 0.500 mm squares. The interaction costs at most 0.000407 percentage points including sensitivity. [Report and figure](docs/physics-first/RING_JOINT_SHIFTS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R371 · 24 December 2026.** At a 7 mm gap, accounting for the short arcs that can cross grid lines brings the sufficient correction down to 0.433 mm at every grid position for a true 0.500 mm square. [Report and figure](docs/physics-first/RING_PHASE_CHORD.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R370 · 24 December 2026.** At a 7 mm gap, 0.443–0.500 mm is sufficient for every position of the aligned grid when the square is truly 0.500 mm wide. Three selected positions already passed at 0.382 mm. [Report and figure](docs/physics-first/RING_WIDTH_RANGE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R369 · 24 December 2026.** At the 7 mm gap the part that depends on both grid shifts can cost at most 0.00326 percentage points. This covers every assumed width up to the true 0.500 mm square. The two individual shifts still need checking. [Report and figure](docs/physics-first/RING_WIDTH_BOUND.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R368 · 24 December 2026.** With a true 0.500 mm square at a 7 mm gap, assuming 0.380 mm works at two positions and is undecided at a third. All three pass from 0.382 mm in steps of 0.001 mm. [Report and figure](docs/physics-first/RING_WIDTH_SITES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R367 · 24 December 2026.** At the 7 mm gap and the grid position that previously missed, using 0.380 mm for a true 0.500 mm square gives a resolved pass. At 0.375 mm the result remains undecided. Treating the averages as points still misses. [Report and figure](docs/physics-first/RING_ASSUMED_WIDTH.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R366 · 23 December 2026.** Accounting for the known width of each square keeps the error below 1% for all grid positions across nine modeled releases. Gap changes leave the least room. The largest bound is 0.98215% at 7 mm. [Report and figure](docs/physics-first/RING_MEAN_TRANSFER.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R365 · 23 December 2026.** Directly averaging the Gaussian velocity at 2,706 nodes confirms twelve new measurements within the predicted limits. At 7 mm the largest observed error was +0.97381%, below +0.97532% with sensitivity. [Report and figure](docs/physics-first/RING_MEAN_DIRECT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R364 · 23 December 2026.** Accounting for the known width of the squares keeps the error below 1% at every grid position for the three gaps. This covers any width between a point and 0.5 mm. At 7 mm the upper bound is 0.98215%. [Report and figure](docs/physics-first/RING_MEAN_RANGE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R363 · 23 December 2026.** For the corrected 0.5 mm grid, the remaining interaction between directions costs at most 0.00414 percentage points at 7 mm. The bound covers every translation and square width up to a full cell. Both individual directions still need a bound. [Report and figure](docs/physics-first/RING_MEAN_BOUND.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R362 · 23 December 2026.** A cubic matched to the same sixteen square averages brings the previous miss down from 1.02176% to 0.97353%. All 36 finite cases meet the 1% test, although six individual estimates have larger errors than before. [Report and figure](docs/physics-first/RING_RECONSTRUCT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R361 · 23 December 2026.** Averaging and interpolation each passed alone. Together, 0.5 mm squares on a 0.5 mm grid missed at a vertical half-cell shift at 7 mm, giving 1.02176% too much slowing. The other 35 tested cases passed. [Report and figure](docs/physics-first/RING_WINDOWS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R360 · 23 December 2026.** An average over a 0.5 mm square at each point on a known outline brings the 7 mm gap to 0.99394% error including sensitivity. Only 0.00606 percentage points remain before accounting for grid positioning. [Report and figure](docs/physics-first/RING_AVERAGE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R359 · 23 December 2026.** All eight single changes and the nominal calibration passed for every translation of the aligned 0.5 mm point grid. The two gap changes left the least room. Tilt came next. Strength and core changes stayed within 0.058%. [Report and figure](docs/physics-first/RING_TRANSFER.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R358 · 23 December 2026.** At the three modeled gaps any translation of the 0.5 mm cubic grid meets the 1% target on known half-circulation outlines. At 7 mm the error can cost up to 0.97941% of the partner’s effect including numerical sensitivity. [Report and figure](docs/physics-first/RING_OFFSETS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R357 · 23 December 2026.** At 7 mm the interaction between horizontal and vertical grid shifts can cost at most 0.00968 percentage points in the modeled measurement. The observed margin was over 0.03002 points. Changes along each individual axis still need a bound. [Report and figure](docs/physics-first/RING_MIXED.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R356 · 23 December 2026.** Moving the 0.5 mm grid by eighths of a cell added 180 tests of cubic sampling. All passed at the three gaps. The largest error remained below 0.9700% including numerical sensitivity. The fixed set leaves positions between samples open. [Report and figure](docs/physics-first/RING_PHASE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R355 · 23 December 2026.** Using sixteen nearby velocity readings instead of four cut the largest error on the 0.5 mm grid from 1.276% to 0.968% of the partner’s effect. All 36 cubic measurements passed the 1% test. In five cases better sampling removed an error cancellation. [Report and figure](docs/physics-first/RING_CUBIC.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R354 · 23 December 2026.** A 0.125 mm grid passed the 1% test for measuring the partner’s slowing at every tested gap and placement. At 7 mm, shifting the 0.25 mm grid by half a cell on both axes changed a miss into a pass. [Report and figure](docs/physics-first/RING_GRID.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R353 · 23 December 2026.** A single ideal velocity map on known outlines recovered the partner’s initial slowing to within 1% in all eight other releases at half circulation. The largest error was 0.938%. At three quarters and a 7 mm gap the map overstated the slowing by 1.356%. [Report and figure](docs/physics-first/RING_MAP.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R352 · 23 December 2026.** A single correction to the difference between opposite sides of a ring reduced the largest error in the partner’s effect from 7.32% to 0.88% at half circulation. It helped in all eight other releases. The 7 mm gap gave too much slowing after correction and the 9 mm gap too little. [Report and figure](docs/physics-first/RING_CALIBRATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R351 · 23 December 2026.** Comparing opposite sides of a ring captures 93.50% of the partner’s initial effect on spreading at an 8 mm gap and 92.68% at 9 mm. The far side also spreads more slowly than an isolated ring. [Report and figure](docs/physics-first/RING_SIDES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R350 · 23 December 2026.** In seven geometries the facing section starts shrinking at a lower circulation than the peak needs to strengthen. At a 9 mm gap the two thresholds are 3,817 and 3,865 mm²/s per ring. Between them the area shrinks while the peak weakens. [Report and figure](docs/physics-first/RING_ONSET.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R349 · 23 December 2026.** A second ring reduced the initial rate of spreading in all nine releases. The area enclosing half the original circulation shrank in six. It grew with a 1.8 mm core, a 9 mm gap or 25° tilt per ring. [Report and figure](docs/physics-first/RING_SENSITIVITY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R348 · 23 December 2026.** A single ring already flattened by 0.5 ms. After 20 ms its half-circulation section was 4.16% narrower along one axis and 5.70% wider along the other. Its area grew 1.30%. [Report and figure](docs/physics-first/RING_SHAPE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R347 · 23 December 2026.** At an 8 mm gap the facing section enclosing half the original circulation shrinks in area while its shorter semiaxis narrows at 8.96 mm/s and its longer one grows at 8.72 mm/s. At 9 mm the area grows slightly. Both pairs flatten at release. [Report and figure](docs/physics-first/RING_WIDTH.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R346 · 23 December 2026.** At 9 mm the peak weakens while rotation increases over 50.78% of the marked half-circulation area. At 8 mm the share is 51.66%. In isolation it is 46.54%. The area needed to enclose half the original circulation starts shrinking only at 8 mm. [Report and map](docs/physics-first/RING_PARTITION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R345 · 23 December 2026.** At 9 mm the facing peak weakens while the water marked inside the half-circulation contour starts spinning faster on average. Its mean vorticity rises at a fractional rate of 0.252 per second. At 8 mm it rises at 0.467 per second. In isolation it falls at 0.697 per second. [Report and figure](docs/physics-first/RING_SPIN.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R344 · 23 December 2026.** At an 8 mm gap the half-circulation contour starts taking in outside water at 52.07 mm²/s and leaving marked water behind at 43.29 mm²/s. The marked section shrinks by 10.16 mm²/s, so the contour still shrinks by 1.38 mm²/s. At 9 mm it grows by 0.50 mm²/s. [Report and figure](docs/physics-first/RING_EXCHANGE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R343 · 23 December 2026.** After 20 ms the isolated ring's half-circulation contour still enclosed 92.50% of the water it enclosed at release. Of the water inside at 20 ms, 9.30% had started outside. The enclosed volume increased. [Report and figure](docs/physics-first/RING_OVERLAP.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R342 · 23 December 2026.** After 20 ms the water that started with half the isolated ring's circulation retained 98.621% of its own starting value. Its cross section grew 0.515%. Enclosing the original circulation required 1.300% more area than at release. The [overlap measurement](docs/physics-first/RING_OVERLAP.md) follows the volume of water inside. [Report and figure](docs/physics-first/RING_MATERIAL.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R341 · 23 December 2026.** Inward flow explains why the isolated ring's half-circulation area grew 1.300% in 20 ms against 2.011% at the initial rate. Flow reduced growth by 0.741 percentage points. Stronger viscous spreading added back 0.030 points. [Report and figure](docs/physics-first/RING_BALANCE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R340 · 23 December 2026.** Over 20 ms the area enclosing half the original circulation of the isolated ring grew 1.300%. Holding the release rate constant would predict 2.011%. The measurement uncertainty stayed below 0.00166 percentage points on 41 saved sections. Both proposed signal scales clear that sampling limit. Duration for the pair and solver accuracy remain open. [Report and figure](docs/physics-first/RING_SNAPSHOTS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R339 · 23 December 2026.** At the facing section the area containing half the original circulation starts shrinking at 1.380 mm²/s at an 8 mm gap. At 9 mm it grows at 0.499 mm²/s, compared with 8.780 mm²/s in isolation. Letting the boundary follow the core shape confirms the signs of the circular measurements. Duration remains open. [Report and figure](docs/physics-first/RING_CONTOUR.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R338 · 19 December 2026.** At the facing section the radius enclosing half the original circulation starts shrinking at 0.123 mm/s for an 8 mm gap. At 9 mm it spreads at 0.055 mm/s, compared with 0.840 mm/s in isolation. All three fractions and both centers agree on the signs in this constant-density reference. Persistence and area change remain open. [Result and figure](docs/physics-first/RING_RADIUS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R337 · 19 December 2026.** On 256² cells fourth-order transport cut the false pressure rate from 195.84 to 0.445 Pa/s RMS with the same four neighbors. In the two-cell water test the excess mass moved at the correct speed with zero torque. These checks used uniform velocity at one instant. Both production failures remain. [Result and figure](docs/physics-first/WATER_FOURTH.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R336 · 19 December 2026.** On 256² water cells the four-neighbor estimate cut the false pressure rate from 65.31 to 0.0442 Pa/s RMS under exact motion. With centered transport the rate fell from 261.10 to 195.84 Pa/s. The transport error itself grew slightly. Both production failures remain. [Result and figure](docs/physics-first/WATER_COVARIANCE_RATE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R335 · 19 December 2026.** Using four neighboring cells to estimate pressure variation cut the false acceleration from 1.17008 to 0.000792 m/s² RMS on 256² cells. Halving the cell width reduced the remaining acceleration about sixteenfold and the curl about 64-fold. This check used full inversion at one instant. The two production failures remain. [Result and figure](docs/physics-first/WATER_COVARIANCE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R334 · 19 December 2026.** On 256² cells two pressure samples cut the extra acceleration from 7.011 to 0.0000329 m/s² RMS. The error from treating a cell as uniform was 1.170 m/s². Two samples stayed below that error on all three grids, though a small residual survives refinement. The two production failures remain. [Result and figure](docs/physics-first/WATER_GAUSS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R333 · 19 December 2026.** Sampling the pressure slope once at the correct midpoint added 7.011 m/s² RMS on 256² cells. Estimating the temperature partly canceled that force on all 510 resolved faces, leaving 5.680 m/s² RMS. Using the correct temperature alone would increase the error by 23.44%. Production still fails at two 128² phases. [Result and figure](docs/physics-first/WATER_ATTRIBUTION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R332 · 19 December 2026.** Refinement alone cannot remove the extra pressure force in translating water. On 256² cells the midpoint formula added 5.680 m/s² RMS, close to the 5.684 m/s² prediction. Halving the spacing cut the added curl about fourfold. Offline pressure checks passed. Production still fails at two 128² phases. [Result and figure](docs/physics-first/WATER_MIDPOINT_FORCE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R331 · 19 December 2026.** On 128² water cells, rounding before subtraction changed pressure by up to 12.390 µPa. Computing four derivatives independently cut that maximum to 0.241 µPa. All 128 phases met the 10 µPa limit offline. The unchanged production routine still fails at two phases. [Result and figure](docs/physics-first/WATER_DERIVATIVES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R330 · 18 December 2026.** Two of 128 phases exceeded the 10 µPa pressure limit. At both, the midpoint density rounded one binary64 step lower. The returned derivatives accounted for −12.375 µPa of the −12.390 µPa change. The same inputs changed the high-precision reading by only −0.017 µPa. Keep the R329 failure. [Diagnosis and figure](docs/physics-first/WATER_REPACKING.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R329 · 18 December 2026 · Stopped at a failed pressure check.** On 64² water cells the midpoint formula added a false acceleration of 5.61 m/s² RMS. On 128² cells rounding absolute density and energy before subtraction changed a pressure reading by 12.39 µPa, above the fixed 10 µPa limit. The finer force comparison remains open. [Result and failure](docs/physics-first/WATER_MIDPOINT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R328 · 18 December 2026.** On 256² cells, pressure inferred from exact water cell averages would give a false initial acceleration of 1.17 m/s² RMS. The pressure differences around each square canceled exactly. Dividing by the varying face density left a circulation rate per area of 8.67 × 10⁻⁶ s⁻² RMS. Halving the spacing cut the two errors about fourfold and sixteenfold. Stopped at one instant. [Result and figure](docs/physics-first/WATER_FORCE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R327 · 18 December 2026.** Carrying energy with mass reduced the added pressure rate error by 0.400% and the energy rate error by just 0.0017% on 256² cells. In 122 of 256 positions pressure improved while energy transport got worse. Keep the volume rule as the baseline. Stopped at one instant. [Result and figure](docs/physics-first/WATER_ENERGY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R326 · 18 December 2026.** Physical pressure stayed constant. On 256² cells, exact motion of the averages gave an inferred rate of 65.31 Pa/s RMS. Centered transport added 195.78 Pa/s RMS in the same direction at every resolved phase. It accounted for about three quarters of the total signal. Stopped at one instant. [Result and figure](docs/physics-first/WATER_TRANSPORT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R325 · 18 December 2026.** The physical pressure stayed constant. On 256² cells, inferring pressure from the exact mean density and energy gave readings up to 11.76 Pa too low and a rate of 65.31 Pa/s RMS. Halving the spacing cut both errors about fourfold. Use the exact motion of cell averages as the transport reference. Stopped at one instant. [Result and figure](docs/physics-first/WATER_AVERAGES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R324 · 18 December 2026.** On a smooth patch in translating water at 0.5 mm spacing, the excess mass moved 3.74 µm/s too fast horizontally and 7.47 µm/s too fast vertically. The false clockwise torque per unit depth was 0.109 nN. The last refinement cut all three errors about fourfold. Keep the R323 rejection for exact conservation. Stopped at one instant. [Result and figure](docs/physics-first/SMOOTH_MOMENTS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R323 · 18 December 2026.** Two cooler cells in translating water kept constant pressure and velocity, but the excess mass moved 5.71% too fast horizontally and 9.48% too fast vertically. The false clockwise torque per unit depth was 9.28 nN. Reject the R322 pair with R294 storage for general transport. Stopped at the static compatibility decision. [Proof and figure](docs/physics-first/ISOBAR_MOMENTS.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R322 · 18 December 2026.** Moving mass and energy together kept pressure and velocity fixed at one instant in translating water. In the three-column example the 952.15 W/m energy shortfall vanished. The new mass flux differs from the stored momentum. Using the old mass for momentum alone gave a false acceleration of 2.12 × 10⁻⁶ m/s². Stopped at feasibility. [Derivation and figure](docs/physics-first/ISOBAR_PAIR.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R321 · 18 December 2026.** With centered mass transport, no conservative energy flux can keep pressure fixed for every translating water state. Three columns at 18, 20 and 22 °C would need an extra 952.15 W per metre of depth. Conserving energy forces an initial pressure drop of at least 10.245 kPa/s somewhere in this example. Retain the mass flux as a baseline only. Stopped at the compatibility decision. [Proof and figure](docs/physics-first/ISOBAR_BUDGET.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R320 · 18 December 2026.** Water moving uniformly at 18–22 °C should keep constant pressure. On 256² cells all three energy fluxes gave false initial pressure rates of about 195–196 Pa/s RMS. The main error came from the curved relation between density and energy at constant pressure. Halving the spacing cut it about fourfold. Stopped at one instant. [Result and figure](docs/physics-first/WATER_TRANSLATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R319 · 18 December 2026.** A column twice as dense as its neighbors moved at uniform pressure and velocity. The original enthalpy flux carried 12.5% too much pressure energy across both density jumps. One neighbor lost exactly what the other gained. With the same internal energy advection, face speed times mean pressure gave the correct compression work in every cell. Stopped at one instant with manufactured inputs. [Result and figure](docs/physics-first/PRESSURE_WORK.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R318 · 18 December 2026.** The energy flux falsely cooled one side of a moving column and heated the other. The errors canceled over the grid. On 256² smooth waves the momentum correction alone raised the RMS error by 52%. Matching kinetic energy transport to momentum removed the error to roundoff for both rules. Stopped at one instant with uniform initial density and pressure. [Result and figure](docs/physics-first/CELL_ENERGY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R317 · 18 December 2026.** Local transfers reproduce the fixed correction exactly. Horizontal and vertical motion exchange kinetic energy. Summing both components gives the correct change on every patch. The two turning effects cancel at each corner. Momentum flux reaches 1½ grid spacings and kinetic flux reaches two at uniform initial density. Stopped at the local construction. [Proof and four-cell example](docs/physics-first/LOCAL_TRANSFER.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R316 · 18 December 2026.** At 0.3125 mm the fixed momentum correction reduced wrong signs of reconstructed circulation change from 22 to 10 among 5,212 moving water patches. RMS acceleration error fell 6%, peak error rose 13% and three of 10,778 face components reversed. Torque balanced to roundoff on the complete stationary vortex. Stopped at the instantaneous comparison. [Result and figure](docs/physics-first/ELLIPTIC_GRADIENT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R315 · 18 December 2026.** A compact momentum correction preserves force, torque and kinetic work exactly at uniform initial density. On smooth waves each halving of the spacing cut curl error about sixteenfold and acceleration error fourfold. On one curved flow every solution in this family gives a face acceleration of −h²/8 where the true mean is +h²/24. Stopped at feasibility. [Proof and figure](docs/physics-first/GRADIENT_MOMENTUM.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R314 · 18 December 2026.** No square-symmetric quadratic correction within two spacings of each face can preserve the exact force, torque and kinetic work balances on arbitrary inputs and give fourth-order acceleration on smooth divergence-free flows. Conservation requires a weighted sum of six responses to equal zero. Accuracy requires one. Stopped at the exact contradiction. [Proof and six responses](docs/physics-first/COMPACT_MOMENTUM.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R313 · 18 December 2026.** At +22.5° and 0.3125 mm, curvature contributed −48.16 nN and covariance +24.08 nN of torque per depth. Removing curvature alone would reverse the leading torque. Removing both errors is compatible with kinetic work and angular momentum through order h². Exact sampled wave rates changed stored energy at order h⁴. Stopped before transfer design. [Derivation and figure](docs/physics-first/TRANSPORT_BALANCES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R312 · 18 December 2026.** At 0.3125 mm the leading momentum error identified all 20 wrong signs of circulation change on 5,212 stationary vortex patches, with six false alarms. At 0.15625 mm it found all 14 with no false alarms. At 0.625 mm it missed 12 of 26. Curvature was the larger contribution on 14 of the original 20 reversals. Stopped at the instantaneous attribution. [Derivation and figure](docs/physics-first/ELLIPTIC_TRANSPORT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R311 · 18 December 2026.** Reconstructing circulation corrected all 63 wrong signs on 5,212 moving water patches at 0.3125 mm with exact face rates. With two intervals of momentum transfer, wrong signs fell from 73 to 22. Reversing travel changed eight signs, down from 106. The largest remaining errors came from momentum transfer. Stopped at the instantaneous comparison. [Results and figure](docs/physics-first/ELLIPTIC_RECONSTRUCTION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R310 · 18 December 2026.** On a 64² wave test with pressure acceleration 10,000 times the rotational acceleration, reconstructing circulation from the total reversed 2,010 signs. The original loop missed six. Keeping the pressure force separate recovered all 4,096 signs. Two reversals remained on 32². The proof explains why face values alone cannot give fourth-order accuracy for arbitrary fields and cancel every discrete pressure gradient. Stopped before the water-vortex comparison. [Proof and figure](docs/physics-first/PRESSURE_CIRCULATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R309 · 18 December 2026.** Even with exact rates of change for the stored face velocities, the grid gave 63 wrong signs of circulation change among 5,212 moving water patches at 0.3125 mm. Reversing travel changed 94 signs. With two intervals, the RMS error in measuring the effect of travel was 44 times the error in evolving the face means. Stopped at the instantaneous comparison. [Derivation and figure](docs/physics-first/ELLIPTIC_FACE_RATES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R308 · 18 December 2026.** Reversing the travel of the water vortex changed the predicted sign of circulation change on 106 of 5,212 patches at 0.3125 mm with two intervals of momentum transfer. At either speed the grid reversed 73 signs, up from 62 without translation. All 4,168 strong signs were correct. The error due to travel fell about fourfold on halving the spacing. Stopped at the instantaneous comparison. [Derivation and map](docs/physics-first/ELLIPTIC_TRANSLATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R307 · 18 December 2026.** At 0.3125 mm, two intervals of momentum transfer reduced wrong signs of circulation change from 394 to 62 among 5,212 patches of water. All 4,168 strong diffusion signals had the correct sign with two intervals. On the coarse grid 14 strong signals still reversed. Stopped at the instantaneous comparison using exact boundary fluxes. [Derivation and map](docs/physics-first/ELLIPTIC_CIRCULATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R306 · 17 December 2026.** Enstrophy decreased in all 24 tilted vortex cases. At ±22.5° and 0.3125 mm, the false change from transport was 0.753% of the true viscous loss with one interval and 0.194% with two. Reversing the tilt reversed the error. The grid underestimated the viscous loss by 0.381% at either tilt. Stopped at the static comparison. [Derivation and figure](docs/physics-first/ELLIPTIC_ENSTROPHY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R305 · 17 December 2026.** The grid added angular momentum to a smooth water vortex at −22.5° and removed it at +22.5°. At 0.3125 mm the two-interval rule gave a false fractional rate of magnitude 0.000230 s⁻¹, or 1.82% of the Gaussian diffusion scale. Halving the spacing cut the error nearly fourfold. The one-interval rule gave zero torque within roundoff. Stopped at the static comparison. [Derivation and figure](docs/physics-first/ELLIPTIC_TORQUE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R304 · 17 December 2026.** R302 changes angular momentum without applied torque. Two unequal loops with zero divergence gave an exact dimensionless torque of −1/12. Reflection gave +1/12. Linear momentum and kinetic energy balanced exactly. The one-interval rule gave zero torque. Stopped at the counterexample. [Derivation and figure](docs/physics-first/ISOLATED_TORQUE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R303 · 17 December 2026.** On the circular vortex, R302 with face averages corrected 400 of the original 476 wrong signs of vorticity change and introduced none. All 76 remaining errors lie near the transition from viscous decay to growth. Radial acceleration RMS was 0.000148 m/s². The curl error decreased at second order. Stopped at the static comparison. [Derivation and figure](docs/physics-first/CIRCULAR_TRANSFER.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R302 · 17 December 2026.** Moving a signed share of momentum across two intervals reduced false acceleration 187-fold and false vorticity change 170-fold on the 512² mixed shear relative to R301. Net kinetic power balanced to roundoff on all 72 inputs. Stopped before the circular vortex. [Derivation and figure](docs/physics-first/TWO_INTERVAL.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R301 · 17 December 2026.** R294 balanced kinetic energy to roundoff on all 72 inputs. At uniform density it gives exactly the R297 acceleration on identical interior velocities. The 512² mixed shear had 104 times the false vorticity rate of the R300 split. Stopped at the static comparison. [Derivation and figure](docs/physics-first/FLUX_WORK.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R300 · 17 December 2026.** The new force reduced false acceleration 452-fold on the 512² mixed shear. A small disturbance exposed an energy error of either sign, as predicted. The matched control balanced energy but produced larger false acceleration than R298. Stopped at the static comparison. [Report and figure](docs/physics-first/SPLIT_WORK.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R307 literature review · 17 December 2026.** A perfectly parallel shear can hide an energy error. The review proposed opposite disturbances and predicted the resulting work. Scientific R300 confirmed the prediction. [Evidence and derivation](docs/physics-first/FORCE_ENERGY_REVIEW.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R299 · 17 December 2026.** With the R298 mass and rotation fixed, a single local potential cannot cancel the leading sideways force for every tilted shear and also sum to the required energy. A motionless region proves the conflict. A second sine exposes two predicted force harmonics. [Proof and figure](docs/physics-first/TILTED_SHEAR.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R298 · 17 December 2026.** The corrected force cancels exactly for parallel layers aligned with the grid. Tilt the layers and the false acceleration at 512² is 5.14 times R297’s, even though its curl is 266 times smaller. The leading error acts like a pressure gradient. Stopped after the static comparison. [Report and figure](docs/physics-first/DISK_KINETIC.md) · [Next task](SESSION_HANDOFF.md#next-task)

**Literature review · 17 December 2026.** The proposed filter gives a false sideways force in parallel flow even when circulation and work close. The next test pairs the rotational force with a consistent kinetic-energy calculation. [Review and example](docs/physics-first/CIRCULATION_REVIEW.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R297 · 17 December 2026.** The Cartesian pressure loop closed exactly on the alternating wave. Radial acceleration RMS was 0.000261 m/s². Wrong signs of vorticity change fell from 820 to 476 of 3,560 cells. A formula for the advection error predicted every remaining reversal. Stopped at the smooth interior comparison before the wall, water release or any time step. [Report and figure](docs/physics-first/DISK_CIRCULATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R296 · 17 December 2026.** Constraining the spokes reduced smooth radial acceleration RMS from 0.005518 to 0.000405 m/s². Pressure produced spurious circulation around square cells, and the smooth calculation predicted the wrong sign of vorticity change in 820 of 3,560 strong cells. Advection dominated the rate error. Stopped at the failed control before the archived water release or any time step. [Report and map](docs/physics-first/DISK_SPOKES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R295 · 17 December 2026.** The rotating disk failed at release. Radial RMS was 0.000472 m/s² after nodal averaging and 0.005537 m/s² at the momentum points against a 0.001 m/s² limit. Spokes from cell centers to corners contributed 99.59% of the squared error. Solid rotation reproduces the imbalance analytically. No time step ran. [Report and figure](docs/physics-first/DISK_STAGGERED_RELEASE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R294 · 21 November 2026.** The staggered pressure-based water solver passed the two-phase transverse shear benchmark. At 128 cells the amplitude fell 2.114715% against 2.115135% predicted. The measured cross-strip and aligned pressure errors were zero, including at the historical failed SU2 step. Integrated stress work accounted for the resolved kinetic loss. Review the 12 ns curved-wall disk qualification next. [Report and measurements](docs/physics-first/VISCOUS_WATER_2D.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R293 · 21 November 2026.** The conservative pressure-based water solver passed all 36 resolved 1D acoustic cases. At 10 Pa the finest wave traveled at 1481.73 m/s and closed shifted energy to 1.57 × 10⁻²¹ J/m² per quarter period. Four steps per crossing kept the wave bounded but missed phase speed by 15.26%. Review the two-phase transverse shear experiment next. [Report and measurements](docs/physics-first/LIQUID_IMEX.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R292 · 21 November 2026.** Balancing the initial SU2 mass flux reduced the core residual 34,674-fold. All four 12 ns runs passed radial acceleration. The full and half-step local vorticity-rate discrepancies of 0.0942 and 0.0725 s⁻¹ both exceeded 0.02 s⁻¹. Recovered pressure differences dominate the discrepancy between endpoint spatial forces at the worst cell. Slow-time rotating water remains unqualified. [Report and decision](docs/physics-first/DISK_MASS_BALANCE.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R291 · 21 November 2026.** In 20 ms the isolated ring’s whole-section effective area grew 1.463%, and all three fixed-circulation radii grew. The corrected liquid-water face matrix passed its independent finest-perturbation check. At 12 ns the relocated disk passed pressure but missed radial acceleration and local vorticity-rate targets. Decision B calls for a 2D release mass-flux balance test after review. [Report and decision](docs/physics-first/CONCENTRATION_AND_WATER_STEP.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R290 · 21 November 2026.** The unforced incompressible isolated ring traveled 1.631 mm in 20 ms. Its core flattened and its half-circulation radius grew 1.317%. The nominal area change was −0.460% with a ±1.936 percentage-point envelope across aperture, centering and numerical choices. Core contraction remains unresolved. [Measured history and decision](docs/physics-first/RING_EVOLUTION.md) · [Figure](docs/physics-first/ring-evolution/history.png) · [Next task](SESSION_HANDOFF.md#next-task)

**R289 · 21 November 2026.** The full-disk SU2 release force passes on the two finer meshes. Moving the mesh junction outside the core cuts the 12 ns inner pressure disturbance from 1.29 to 0.0446 Pa. The 25 µs dual-time trial diverges. Rotating time evolution and 3D water remain unqualified. [Scientific decision](docs/physics-first/ROTATING_DECISION.md) · [Disk measurements and figure](docs/physics-first/ROTATING_DISK.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R288 · 21 November 2026.** The 8 mm gap still gives centerline decay at the original circulation. At Γ = 0.0036 m²/s and a = 2 mm, the facing peak gains vorticity at +0.142 s⁻¹. Strong radial shoulders retain a positive sign across the one-factor variations, while the peak sign changes with width, gap or tilt. Decision A supports a 20 ms pair and isolated-ring comparison after rotating-water and slow-time qualification. [Thresholds](docs/physics-first/RING_THRESHOLDS.md) · [Core sections](docs/physics-first/RING_SECTIONS.md) · [Preparation](docs/physics-first/RING_PREPARATION.md) · [Evolution design](docs/physics-first/RING_EVOLUTION_DESIGN.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R287 · 21 November 2026.** Both water rings stretch along every sampled centerline arc at release. At the facing points the partner supplies +0.27530 s⁻¹ against −1.00677 s⁻¹ from viscosity. The net is −0.73147 s⁻¹ there, and more negative everywhere else sampled. The isolated ring loses vorticity at −1.00677 s⁻¹. [Budget, figure and checks](docs/physics-first/RING_STRAIN.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R286 · 21 November 2026.** Removing fourth-order JST dissipation corrected the phase-dependent seam error at 64 cells. Viscosity converged under axial refinement. At 128 cells and the original step, the largest cross-strip pressure error grew to 0.07090 Pa against a 0.001 Pa limit. Halving the step restored both phases below 0.00060 Pa. The fixed-step qualification remains failed. The preferred physical experiment is a pair of detached water vortex rings on obliquely converging paths. [Qualification and raw measurements](docs/physics-first/SHEAR_QUALIFICATION.md) · [Physical design and release geometry](docs/physics-first/INTERACTING_VORTICES.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R285 · 21 November 2026.** A 16-cell shift left the cross-strip pressure disturbance at the periodic seam. Its peak fell from 23.95 to 5.12 Pa, and viscosity excess fell from 15.64% to 4.73%. R286 completed the proposed corner-dissipation test. [Translation control and evidence](docs/physics-first/SHEAR_TRANSLATION.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R284 · 21 November 2026.** The 10 µm transverse shear wave decayed too quickly. Effective viscosity exceeded the physical value by 95.51% on the coarse grid and 15.64% on the fine grid. Halving the time step preserved the excess. The fine-grid pressure field also developed a 23.95 Pa difference across the strip. R285 completed the proposed translation control. [Results, plot and reproduction](docs/physics-first/SHEAR_DECAY.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R275 · 2026-11-21.** The owner selected the physical limits of vortex concentration in ordinary water. Study unforced dynamics and physically plausible boundary motion using compressible viscous mass, momentum and energy conservation. The first round establishes an interpretable viscous-spreading benchmark and the strain needed to oppose it. The limiting mechanism and attainable radius remain open. [Research plan](docs/physics-first/README.md)

R277 completed the [finite-cylinder spreading reference](docs/physics-first/SPREADING_RESULT.md). R280 installed SU2 with a liquid-water EOS and [qualified acoustic phase and amplitude](docs/physics-first/ACOUSTIC_RESULT.md). The [100 Pa precision control](docs/physics-first/ACOUSTIC_100PA.md) supports a storage-precision explanation for the 10 Pa total-energy discrepancy. R283 established the time-zero pressure and conservative state. The radial-stencil acceleration meets the magnitude target, with a finest-grid precision limit after EOS recovery. [Initial state and force balance](docs/physics-first/VORTEX_EQUILIBRIUM.md)

R272 is historical and requires an explicit choice to resume. [Next task](SESSION_HANDOFF.md#next-task)

## What is hardest to do in water?

**What could stop us from producing the flow? What could stop us from knowing we produced it?** The answer may differ for two rings moving freely after launch and for a vortex we try to drive continuously from the walls.

| Possible obstacle | Question to keep asking | What would help distinguish it? |
|---|---|---|
| Actuators | Can the hardware deliver the requested motion and timing under load? | Compare the command with the measured stroke and nozzle flow over repeated launches. |
| Flow control | If the strokes repeat, do the rings reach the right gap, tilt, core size and circulation together? | Compare [releases at the same age](docs/physics-first/RING_PREPARATION.md#from-a-nozzle-setting-to-a-measured-release). For a driven vortex, check how strongly and how quickly the core responds to one wall motion. |
| Sensors | Can the cameras resolve the change before it ends? Can pressure readings corroborate it? | Compare noise, spatial averaging and timing uncertainty with the size and duration of the signal. |
| Tracer beads | Can we see enough particles, and do they follow the water as it turns? | Would the inferred velocity change with [particle size, density or concentration](docs/realizability/BOUNDARY_HARDWARE_FEASIBILITY_R185.md#what-beads-and-cameras-can-establish)? |
| Transparent walls | Could refraction, reflections or wall motion make the core appear to narrow? | In a [filled-tank optical test](EXPERIMENT.md#experiment-a-static-optical-test), compare views of a reference pattern at several depths. |
| Water itself | Does viscosity overcome stretching, or does the core split before it can tighten? | Compare [paired and isolated rings](docs/physics-first/RING_EXCHANGE.md) at equal ages while each core is still distinct. |
| Something else | Could timing, a lingering wake or the way we trace the core explain the result? | Would two independent ways of locating the core give the same answer on the same images? Add other candidates as they emerge. |

### What the evidence changes

**24 December 2026 · R401 · Model evidence.** I would check launch repeatability first. At an 8 mm gap, [changing only the core scale from 2.0 to 1.8 mm](docs/physics-first/RING_SENSITIVITY.md) turns initial shrinkage into growth. We do not know how much real launches vary. If repeated launches produce nearly identical cores, I would look next at whether we can [resolve the small change in area](PROJECT_ASSESSMENT.md#what-id-try-in-water).

For measuring the initial slowing of spreading, one correction for 0.5 mm squares keeps the error below 1% at [7 mm](docs/physics-first/RING_SLOPE_AXES.md) and [9 mm](docs/physics-first/RING_GAP_POINT.md) with exact readings and known outlines. The 1% refers to the slowing. Physical measurement errors remain unranked.

**24 December 2026 · R402 · Model evidence.** Launch repeatability is still the first thing I would check when producing the flow. At a 1.8 mm core scale the partner slows spreading by 8.211 mm²/s while the area still grows at 0.561 mm²/s. A successful estimate of slowing cannot establish shrinkage.

For measurement, [one fixed correction](docs/physics-first/RING_FIXED_TRANSFER.md) now covers every common width and grid shift for six releases under the exact-reading assumptions. All 47 direct checks passed. The limits for the 1.8 mm core and the 25° and 35° tilts remain open. Tighter limits there would weaken the case for prioritizing averaging width. If the width can be established independently, [using it already covers all nine](docs/physics-first/RING_MEAN_TRANSFER.md). Repeated launches and measurements in water could change which obstacle to check first. We still lack a comparison with camera noise, timing, tracer slip and wall distortion.

**24 December 2026 · R403 · Model evidence.** I would still check launch repeatability first. At fixed gap and core scale, changing the tilt from 25° to 35° changes the paired area rate from growth of 0.366 mm²/s to shrinkage of 3.159 mm²/s. The partner slows spreading in both cases. Measurements of the variation in actual releases could change that priority.

For measurement, the [same full-square correction now covers all nine releases](docs/physics-first/RING_SIGNED_TRANSFER.md#what-is-hardest-to-do-in-water) to within 1% of the initial slowing. Knowing the exact averaging width looks less important if all readings act like uniform squares on one aligned grid. I would check velocity accuracy and the location of the outlines next. A different averaging pattern, noise, timing, tracer slip or wall distortion could change that judgment.

**24 December 2026 · R404 · Model evidence.** For production, the [opposite signs at 8 and 9 mm](docs/physics-first/RING_CONTOUR.md) still make repeatability at the same age the first check. This comparison held the release fixed.

For measurement, I would check the spatial pattern of velocity errors. [A constant offset cancels](docs/physics-first/RING_VELOCITY.md#what-is-hardest-to-do-in-water). If errors can reinforce one another across the outlines, 35.60 nm/s per component suffices for the ten readings at 9 mm. More than ten times that amount suffices for one reading. A real calibration map could show which patterns matter. Outline location, timing, actual noise, tracer slip, wall optics and launch variability remain open.

**24 December 2026 · R405 · Model evidence.** For production, I would still check repeatability at the same age. At 9 mm the [paired area grows](docs/physics-first/RING_SENSITIVITY.md) even though the partner slows spreading. This study held the release fixed.

For measurement, check the velocity scales in both directions. [Opposite scale errors](docs/physics-first/RING_GAIN.md#what-is-hardest-to-do-in-water) can have about 11.5 times the effect of a shared error of the same magnitude. For the ten readings at 9 mm, 155.32 ppm shared or 13.52 ppm per axis suffices under the model assumptions. Measuring known motions in each direction through the filled tank would show whether a mismatch is important. Actual calibration, noise, timing, tracer slip, wall distortion, the outline positions and launch variation remain open.

**25 December 2026 · R406 · Model evidence.** For production, I would still check whether the same gap, tilt, circulation and core size recur at the same age. This comparison kept the release fixed.

For measurement, I would check whether known displacements through the filled tank point in the expected direction relative to a fixed pattern. In the [direction comparison](docs/physics-first/RING_DIRECTION.md#what-is-hardest-to-do-in-water), a common turn of at most 0.3305 µrad either way keeps the ten modeled estimates at 9 mm within 1% of the initial slowing. Rotating positions and velocities together leaves the result unchanged. A shared image distortion could change which error matters. We still need measurements to rank calibration, noise, timing, tracer slip, outline location and wall optics.

**25 December 2026 · R407 · Model evidence.** For production, check whether the gap, tilt, core size and circulation repeat at the same age. The [paired area still grows at 9 mm](docs/physics-first/RING_SENSITIVITY.md). This comparison kept the release fixed.

For measurement, compare the apparent slant of a vertical reference line through the filled tank with the slant recovered from a known motion along it. [Shearing everything together](docs/physics-first/RING_SHEAR.md#what-is-hardest-to-do-in-water) preserves the net outward flow. With positions fixed, ±0.6378 ppm of vertical speed added to horizontal speed suffices for the ten estimates. Finding the outlines from the distorted data could change that conclusion. A measured calibration map and evidence on outline placement, timing, tracer slip, noise, wall effects and launch variability could change which check comes first.

**25 December 2026 · R408 · Model evidence.** For production, I would still check whether the gap, tilt, core size and circulation repeat at the same age. This study held the launch fixed.

For measurement, I would compare two independent tracings on the same images. Check whether the facing and far outlines move together relative to the velocity map. [Moving them together by 1 µm](docs/physics-first/RING_OUTLINE.md#what-is-hardest-to-do-in-water) gives 38 passes and two unresolved shifts. Moving the whole measurement preserves the result. Much of the change cancels when both outlines move alike. Errors that change their separation could matter more. We still need data to rank locating the outlines, calibration, timing, noise, tracer slip, wall optics, launch variation and duration. One micrometre is a probe, with no implied camera requirement.

**26 December 2026 · R409 · Model evidence.** For production, I would still check repeatability of the gap, tilt, circulation and core size at the same age. Moving the tracings left the release unchanged. At 9 mm the area still grows.

For measurement, I would record the horizontal and vertical offsets of each tracing separately on repeated readings of the same images. Check their difference as well as their average. [Opposite shifts of 1 µm](docs/physics-first/RING_OPPOSITE.md#what-is-hardest-to-do-in-water) leave the average shift at zero. They changed the estimate about 37 to 58 times as much as equal shifts, with 20 misses in 40 assignments. A downward shift of the facing outline with the far one up missed even with the larger numerical allowance on every map. Actual tracing errors and their correlation, outline shape, calibration, noise, timing, tracer slip, wall effects, launch variation and duration could change which obstacle matters most. The shifts give no continuous or experimental tolerance.

**26 December 2026 · R410 · Model evidence.** For production, I would still check repeatability of gap, tilt, circulation and core size at the same age. At the 9 mm release the area grows despite the partner slowing its growth. Moving a trace changes no physical rate.

For measurement, check both tracings on the same velocity map. A [single 1 µm error](docs/physics-first/RING_PAIRS.md#what-is-hardest-to-do-in-water) spoiled 40 of 80 estimates. In the 80 cases with shifts along different axes, the vertical shift determined the decision every time. I would compare the relative vertical position first for equal-sized errors, recording the average shift too. In 58 passes a second shift hid a miss from the first one alone. Agreement can also hide shared bias. Independent evidence on locating the outlines, shape, calibration, noise, timing, tracer slip, walls, launch variation and duration could change the priority. These finite probes set no continuous or equipment tolerance.

**26 December 2026 · R411, step 1 · Model evidence.** For production, I would still check whether gap, tilt, core size and circulation repeat at the same age. The paired area continues to grow at 9 mm in this release calculation.

For measurement, verify the two traces independently. [Circulation around a trace](docs/physics-first/RING_LOOP.md#what-is-hardest-to-do-in-water) gave no clear warning for 36 of 100 misses even with a known correct tracing on the same map. The ideal integral has zero first derivative under translation. On the sampled maps the original bias exceeds every shift response in magnitude. I would still compare relative vertical placements. Actual tracing and shape errors, calibration, timing, noise, tracer slip, optics, launch variation and duration could change that priority.

**26 December 2026 · R411, step 2 · Model evidence.** For production, check repeatability at the same age. Reading a map twice tells us nothing new about how consistently the nozzles can produce the release.

For measurement, keep the signed positions and the flow across the two outlines when comparing tracings. In [85 comparisons](docs/physics-first/RING_RETRACE.md#what-is-hardest-to-do-in-water) the gap in slowing cleared two percentage points with neither circulation difference resolved. This happened on every map. The percentage scale assumes a known effect. Keep the possibility of shared bias open. We still lack measured tracing and shape errors, calibration, timing, noise, optics, tracer slip, launch variation and duration.

**26 December 2026 · R411, step 3 · Model evidence.** Repeat the release at the same age to test production. Reading the same images twice still gives no evidence on launch repeatability.

For measurement, [145 comparisons](docs/physics-first/RING_AGREEMENT.md#what-is-hardest-to-do-in-water) rule out both tracings being within 1% of any common slowing with a shared positive calibration. Neither circulation difference cleared the tests in 87 of these. Agreement leaves room for shared bias. Two readings on one map were both about 2% low and nearly identical. Keep independent checks of position and calibration. Tracing and shape errors, optics, timing, noise, tracer slip, launch variation and duration remain open.

**26 December 2026 · R411, step 4 · Model evidence.** Check release repeatability at a common age. The two readings of each map use one release and leave launch control untested.

For measurement, compare the two outlines directly while keeping both endpoint uncertainties. [This revealed a circulation change](docs/physics-first/RING_SECANT.md#what-is-hardest-to-do-in-water) in 57 more of the 145 comparisons that cannot share any 1% band. In 30, neither circulation change was clear. Two estimates still differed by nearly 2.70 percentage points in one such case. Check signed position and flow across the traces as well. We lack measured shape and tracing errors, optics, calibration, timing, noise, slip, wall effects and duration.

**26 December 2026 · R411, step 5 · Model evidence.** In preparing the two rings, keep the ring radius and tilt as well as gap, circulation, core size and age in the release checks. They set the geometry of the [leading response to tracing](docs/physics-first/RING_FLIGHT.md#what-is-hardest-to-do-in-water).

For measurement, compare the signed positions along the flight direction. It predicted the sign of all 2,820 nonzero changes it forecast. Every single shift on the facing side gave a larger response than predicted and every far shift a smaller one. The difference matters even for equal shifts. Check the common displacement too. Partner influence, curvature variation, shape, sampling, actual tracing errors, launch repeatability, calibration, timing, noise, tracer slip, wall distortion and duration remain open.

**26 December 2026 · R411, step 6 · Model evidence.** A [difference between the two responses](docs/physics-first/RING_PARITY.md#what-is-hardest-to-do-in-water) appears even with a fixed release. To interpret such a difference in water, compare geometry, circulation and core profiles at matched ages and positions across launches.

For measurement, retain a common reference for both tracings as well as the distance between them. In 140 of 180 comparisons with unchanged relative position, the part that reversed with the displacement dominated after numerical allowances. Shared bias could remain hidden in repeated tracings. The finite displacements alone do not identify why the sections respond differently or how reliably the experiment can measure them.

**26 December 2026 · R411, step 7 · Model evidence.** The [unequal local slopes](docs/physics-first/RING_TANGENT.md#what-is-hardest-to-do-in-water) persist at a fixed release. We still need matched ages, geometry, core profiles and circulation to measure production repeatability.

For measurement, compare common and differential shifts in a fixed laboratory frame. Per unit distance along flight, changing separation at fixed midpoint has about 25 times the effect of moving both outlines together. Across all ten maps the ratio lies between 23.8 and 27.0 after allowing for uncertainty in both slopes. Positions, calibration and velocity readings need independent checks. The derivative gives a clear sign even for 40 comparisons where the finite measurement remains open. Extrapolating over a finite move requires checking how much the response bends.

**26 December 2026 · R411, step 8 · Model evidence.** Launch repeatability remains the production question. Do the intended gap, tilt, core size and circulation recur together at a common age? This comparison held the release fixed.

For measurement the local response survived [the full 1 µm calculation](docs/physics-first/RING_REMAINDER.md#what-is-hardest-to-do-in-water) on the ten maps. In all 3,000 comparisons the linear contribution outweighed the remainder even with numerical allowances. Treat the change of slope at a grid line as a feature of the reconstruction. Keep a common position reference and measure relative position along flight. Different frames may also differ in tracer locations, velocity, timing and optical distortion.

**26 December 2026 · R411, step 9 · Model evidence.** A change in circulation on one velocity map gives no test of whether the next launch reproduces the same gap, tilt, circulation and core profile at the same age. Keep measuring those jointly across releases.

For measurement, [the full change around each outline](docs/physics-first/RING_SIGNAL.md#what-is-hardest-to-do-in-water) is discernible on at least one side in all 146 incompatible pairs, and in 994 of 1,023 pairs with two accurate answers. The weakest such warning was about 0.044 parts per million of the reference circulation. Both tracings use the same velocity readings. Verify position and the flow across the sections separately. Sampling, noise, timing, optics, tracer slip, shape changes and duration remain open.

**26 December 2026 · R411, step 10 · Model evidence.** Reproducing the gap, tilt, circulation and core profiles together at a common age remains the launch question. An ordering of differences measured on a single velocity map does not test launch variability.

For measurement, [using circulation magnitudes](docs/physics-first/RING_ORDER.md#what-is-hardest-to-do-in-water) alone can give the wrong priority. Any rule that retains a warning as either size grows and catches all 146 incompatible pairs must flag at least 279 of the 1,023 accurate pairs. A common rule must flag at least 474. Preserve the signs, outline positions and flows across the outlines. The counts are bounds on these recorded cases, with no experimental probability or sensor requirement.

**26 December 2026 · R411, step 11 · Model evidence.** Check gap, tilt, circulation and core profile at matched ages on repeated launches. The continuation still uses one fixed release.

[Keeping both signs](docs/physics-first/RING_AMBIGUITY.md#what-is-hardest-to-do-in-water) eliminates exact coincidences between the incompatible pairs and the pairs with two good estimates. Separate numerical allowances still leave 594 overlaps on the same map. An overlap precludes a guarantee everywhere in both intervals. It does not prove that one physical map error can give both answers. Keep the common velocity data and tracing positions with the signed readings.

**26 December 2026 · R411, step 12 · Model evidence.** Verify gap, tilt, circulation and core profiles at the same age across launches. Repeating a calculation on one map gives no launch data.

[The same displacement](docs/physics-first/RING_CONSISTENT.md#what-is-hardest-to-do-in-water) carries the same numerical slope discrepancy on each use. Keep both displacement vectors with the velocity map. Sharing the numerical terms separates 217 of 594 apparent matches. The remaining 377 can be explained individually by the allowances. They have no demonstrated experimental frequency or simultaneous realization.

**26 December 2026 · R411, step 13 · Model evidence.** Match the gap, tilt, circulation and core profiles at the same age over repeated launches. This calculation still uses one modeled release.

[Jointly checking the tracings](docs/physics-first/RING_COEXIST.md#what-is-hardest-to-do-in-water) rules out some combinations that work two at a time. The numerical model still allows 66 disjoint matches between incompatible and accurate pairs, summed over ten maps. Keep the signed position and common velocity data for all tracings. Neither the simultaneous maximum nor the absence of central coincidences gives a tank error rate.

**26 December 2026 · R412 · Model evidence.** To produce the flow, check whether gap, tilt, circulation and core profiles repeat at matched ages. One modeled release still gives no estimate of launch variability.

For measurement, I would keep the two outline positions in the image as well as the velocity map. With [half the numerical allowance](docs/physics-first/RING_ALLOWANCE.md#what-is-hardest-to-do-in-water) the three Narrow maps already permit 44 disjoint matches between incompatible and accurate comparisons. The first match needs just over 11.09% and involves different starting positions on the far side. Independent measurements of actual tracing and shape errors, calibration, timing, sampling, wall optics, noise, tracer slip and duration could change that priority. These counts give no frequency in a tank.

**26 December 2026 · R413 · Model evidence.** For production, check whether repeated launches give the same gap, tilt, circulation and core profiles at a common age. The ten velocity maps still represent one modeled release.

For measurement, keep a common position reference as well as the [change in spacing along flight](docs/physics-first/RING_SEPARATION.md#what-is-hardest-to-do-in-water). That change separated all 377 possible circulation matches between incompatible and accurate pairs on the five exact positions. At unchanged spacing both readings still missed in 40 pairs. I would first compare signed positions from independent tracings of the same image. Actual position and shape errors, launch variability, calibration, timing, sampling, optics, noise, tracer slip and duration could change that priority. The 0.866 µm gap between groups gives no equipment tolerance.

**26 December 2026 · R414 · Model evidence.** For production, I would still check whether the gap, tilt, circulation and core profiles recur at a common age. The area grows at the fixed 9 mm release even though its partner slows the growth.

For measurement, save the two coordinates separately with the velocity map and keep track of reused outlines. [Four spacing errors of about 0.2165 µm](docs/physics-first/RING_CONTACT.md#what-is-hardest-to-do-in-water) can erase a gap of 0.866 µm between incompatible and accurate pairs. The same gap needs twice that bound when a common endpoint cancels. I would check the stored numbers against the same fixed outlines before comparing independent retracings. This models recording alone. Actual tracing and shape errors, calibration, sampling, timing, noise, optics, slip, launch variation and duration could change the priority. These thresholds establish no camera tolerance or failure rate.

**26 December 2026 · R415 · Model evidence.** For production, repeat the launches and compare the gap, tilt, circulation and core profiles at the same age. Saving a coordinate once changes no physical rate at the 9 mm release.

For measurement, retain each outline's identity and both signed positions with the velocity data. [Reusing a coordinate](docs/physics-first/RING_REUSE.md#what-is-hardest-to-do-in-water) raises the first spacing bound for matching both circulation changes from 0.2165 to 0.3333 µm between incompatible and accurate pairs. The same far movement cancels in the earlier example. I would compare repeated recordings of fixed outlines separately from independent redrawings and retain the movement of each outline. Actual recording and shape errors, calibration, noise, timing, sampling, optics, tracer slip, launch variability and duration could change the priority. These finite bounds set no camera tolerance or experimental failure rate.

**26 December 2026 · R417 · Model evidence.** For production, I would compare the gap, tilt, circulation and core profiles across launches at a common age. The area still grows at 9 mm. This new reading of the same modeled data gives no evidence of better launch repeatability.

For measurement, save the [two signed movements](docs/physics-first/RING_MOVEMENTS.md#what-is-hardest-to-do-in-water) in the same frame with the outline identities and velocities. In an earlier ambiguous comparison the two movements differ by 0.533 µm on each side. Those differences cancel on subtraction. With both circulation changes required, keeping both movements raises the first spacing bound from ⅓ to ½ µm. A reference shift between tracings can change both movements together. Check registration and repeat recordings of fixed outlines separately from redrawing. Shape, calibration, sampling, timing, wall optics, noise, tracer slip, launch variation and duration could change the priority. This gives no equipment tolerance or failure rate.

**26 December 2026 · R418 · Model evidence.** For production, compare gap, tilt, circulation and core profiles across launches at the same age. The modeled area at 9 mm still grows. Reinterpreting these tracings tells us nothing new about repeating the launch.

For measurement, keep a fixed reference visible beside both outlines on the velocity map. With up to ⅙ µm of error per saved coordinate, a [reference span of 0.266346 µm](docs/physics-first/RING_REGISTRATION.md#what-is-hardest-to-do-in-water) across four tracings can hide both movement differences on Narrow even with both signed circulation changes. A constant offset cancels. I would record fixed outlines repeatedly to measure movement of the reference and then redraw independently to check how the selected velocities change. Shape, calibration, sampling, timing, optics, noise, tracer slip, launch variability and duration could change this priority. No camera tolerance or error rate follows.

**26 December 2026 · R419 · Model evidence.** For production, check gap, tilt, circulation and core profiles at the same age across launches. The modeled partner slows spreading by 8.281 mm²/s at 9 mm and the area still grows by 0.499 mm²/s. Recording the same outlines again gives no evidence about repeatability of the launch.

For measurement, [even a perfectly steady reference](docs/physics-first/RING_FRONTIER.md#what-is-hardest-to-do-in-water) leaves a possible match on Wide at ¼ µm of error per saved coordinate. Track a calibrated mark in the filled tank to measure the reference span. After removing that common motion, check saved positions against independently known outlines to expose biases that repeated readings can miss. Then redraw independently to see how the sampled velocities change. The rule for saving positions, calibration, optics, timing, noise, sampling, tracer slip, launch variability and duration could change this priority. No equipment tolerance or failure rate follows.

**26 December 2026 · R420 · Model evidence.** For production, compare gap, tilt, circulation and core profiles at a common age across launches. At the 9 mm gap the modeled area still grows at 0.499 mm²/s even with the partner slowing spreading by 8.281 mm²/s. Changing how the same drawings are saved tells us nothing new about launch repeatability or sustained contraction.

For measurement, [one ruler with ½ µm steps](docs/physics-first/RING_ROUNDING.md#what-is-hardest-to-do-in-water) cannot produce the Wide match, although allowing ¼ µm of error separately for each saved position can. At ¾ µm the match depends on the offset. Keep the unrounded coordinates and check known displacements just below, at and just above a rounding boundary through the filled tank. Test both the coordinates on the image and the projection along flight. Track a fixed mark for drift and redraw independently to check which velocities enter the estimates. The actual saving rule, calibration, optics, sampling, timing, noise, tracer slip, launch variability and duration could change the priorities. No camera tolerance or failure rate follows.

**27 December 2026 · R421, step 1 · Model evidence.** For production, repeat the launch at a common age and compare gap, tilt, circulation and core profiles. The 9 mm case still grows at 0.499 mm²/s despite a slowing of 8.281 mm²/s. Changing a recording rule cannot establish repeatability.

For measurement, I would keep the unrounded image coordinates and the steps used to turn them into movements along flight. At a ¾ µm increment [rounding x and z separately](docs/physics-first/RING_COMPONENTS.md#what-is-hardest-to-do-in-water) keeps the two Wide readings at least 0.10048 µm apart. Rounding along flight can make them equal. Check the order of operations with known displacements across a rounding boundary. Track a fixed reference for drift and redraw separately to see which velocities are sampled. Output precision, physical shape and tracing errors, calibration, optics, timing, sampling, noise, tracer slip, launch variability and duration remain open. No camera tolerance or failure rate follows.

**27 December 2026 · R421, step 2 · Model evidence.** Production still calls for comparing gap, tilt, circulation and core profiles across launches at one age. The response to initial core size makes this worth testing independently of the image analysis.

For measurement, check the final movements as well as the stored coordinates against known displacements. At an image increment of 0.501 µm, the [closest facing movements](docs/physics-first/RING_CLEARANCE.md#what-is-hardest-to-do-in-water) can differ by 0.0671 µm even with both circulation changes required. The allowed horizontal and vertical offsets then occupy adjacent intervals each just 0.002 µm wide. Keep both offsets in the calibration record. Check independent redrawing and drift separately. The model gives no actual camera requirement or frequency of mistakes.

**27 December 2026 · R421, step 3 · Model evidence.** For production, compare core profiles and circulation as well as tilt and gap across launches at a common age. The initial core size can affect whether an area grows or shrinks. Display precision supplies no evidence about the launch.

For measurement, [the final decimal can conceal a difference](docs/physics-first/RING_DISPLAY.md#what-is-hardest-to-do-in-water). With 0.54 µm between image marks and offsets 0.23 and 0.31 µm, both Wide facing movements can report −0.7 µm. Keeping hundredths gives −0.74 and −0.67 µm. Keep raw coordinates before projection. Check unequal offsets on known displacements in the filled tank. Test drift and redrawing separately. Storage resolution establishes no optical accuracy or probability of error.

**27 December 2026 · R421, step 4 · Model evidence.** Producing the flow still depends on how the gap, tilt, circulation and core profiles repeat across launches at one age. Comparing redraws cannot establish that.

For measurement, [save the directions as well as sizes](docs/physics-first/RING_ARROWS.md#what-is-hardest-to-do-in-water) of the two changes between drawings. Horizontal direction resolves the three remaining Wide matches at tenths with circulation required. Directions alone leave three Narrow cases that differ in whether the facing side moved 1 or 2 µm vertically. Check whether the storage process keeps that distinction. Follow a fixed reference for drift and vary the outlines independently. This five-position comparison gives no camera tolerance or failure probability.

**27 December 2026 · R421, step 5 · Model evidence.** For production, compare gap, tilt, circulation and core profiles across launches at the same age. No launch changed in this test.

For measurement, [a single midpoint check](docs/physics-first/RING_VERTICAL.md#what-is-hardest-to-do-in-water) on either side of the ring works with the four movement directions through ⅔ µm between marks. On a coarser grid one 1 µm move can span twice as many steps as another. Check a known displacement on each side of center and retain actual coordinates. Track reference drift separately from independent redrawing. The modeled positions give no equipment tolerance or failure rate.

**27 December 2026 · R421, step 6 · Model evidence.** For production the unknown remains whether gap, tilt, circulation and core profiles repeat at one age. This calculation leaves all launch conditions fixed.

For measurement, [compare the step counts in two equal reference gaps](docs/physics-first/RING_ANCHORS.md#what-is-hardest-to-do-in-water) on the exact image grid. Equality resolves a distance that one gap alone can leave uncertain. Even without such a reference, retaining “uncertain” as a separate answer alongside directions distinguishes the modeled groups on one shared grid. A lone record from an unreported alignment can still belong to either group. Check alignment, drift and independent redrawing separately. No tolerance or experimental rate follows.

**27 December 2026 · R421, step 7 · Model evidence.** For production, keep asking whether gap, tilt, circulation and core profiles repeat at matched ages. No release changed in this comparison.

For measurement, [an unreported vertical offset](docs/physics-first/RING_HIDDEN.md#what-is-hardest-to-do-in-water) can leave a single record ambiguous even with all four signed movement counts. Every one of the 56 conflicts requires two different vertical alignments. Three survive the signed circulation comparison. Record alignment and compare the reference gaps on the same grid. Check drift and independent redrawing separately. Perfect stability alone does not establish the alignment. These conditional model results imply no equipment tolerance or failure rate.

**27 December 2026 · R421, step 8 · Model evidence.** For production, the launch repeatability question is unchanged. Compare gap, tilt, circulation and core profiles at a common age.

For measurement, preserve [the alignment and its uncertainty](docs/physics-first/RING_ALIGNMENT.md#what-is-hardest-to-do-in-water) together. Even a small uncertainty can admit two explanations when it straddles a rounding boundary. At 0.8 µm spacing a report of 0.6 µm admits three signed conflicts at any positive uncertainty. A zero report rules them out below 0.2 µm uncertainty. Check drift and redrawing separately from uncertainty in one fixed offset. No experimental probability or equipment tolerance follows.

**27 December 2026 · R421, step 9 · Model evidence.** Producing the flow still calls for repeated launches with gap, tilt, circulation and core profiles checked together at a common age. The reference comparison changes no flow.

For measurement, [reference levels that stay fixed](docs/physics-first/RING_ORIGIN.md#what-is-hardest-to-do-in-water) can still give the wrong pattern if they start at another offset on the same grid. At 0.8 µm between marks, a 0.001 µm origin difference can leave three conflicts that also fit circulation. Exact half-step reversal can resolve them. Check origin, drift and independent redrawing separately. The shifts are modeled recording variables, with no equipment tolerance or frequency implied.

**27 December 2026 · R421, step 10 · Model evidence.** For production continue comparing gap, tilt, circulation and core profiles at matched ages. Nothing about the recording test changes the modeled releases.

For measurement keep [the two starting heights relative to their references](docs/physics-first/RING_BASELINE.md#what-is-hardest-to-do-in-water). Their difference resolves all 56 conflicts with the four movements if the two local origins share a common offset. The nearest separation is one step. Check that baseline separately from drift and independent redrawing. Neither a physical tolerance nor a failure rate follows.

**27 December 2026 · R421, step 11 · Model evidence.** For production compare gap, tilt, circulation and core profiles at the same age. The two reference centers enter only the record of the drawings.

For measurement I would check how the facing and far zero levels are established, in addition to checking drift. [A small difference in their displacements](docs/physics-first/RING_UNEQUAL.md#what-is-hardest-to-do-in-water) can restore 36 conflicts. At 0.8 µm between marks, reading both local gaps on each side protects the modeled comparison through 0.1 µm of uncertainty per center. Establish how well one center tracks the other. The calculation supplies no equipment tolerance or failure rate.

**27 December 2026 · R421, step 12 · Model evidence.** To produce the intended flow, compare gap, tilt, circulation and core profiles over launches at matched ages. The partner slows spreading at 9 mm while the area still increases.

For measurement compare reference shifts on both sides, as well as locating each zero level. With starting heights, movements and both reference gaps per side on a 0.8 µm grid, [a difference bound of 0.2 µm](docs/physics-first/RING_MISMATCH.md#what-is-hardest-to-do-in-water) protects the comparison through the full half-step range of absolute shifts. The outlines here use the same mark alignment. Check that separately from comparing the reference centers, drift and independent redrawing. A physical tolerance is still open.

**27 December 2026 · R421, step 13 · Model evidence.** For production check gap, tilt, circulation and core profiles across launches at the same age. No change to the release enters this calculation.

For measurement retain each starting height relative to its local zero. [A small phase difference](docs/physics-first/RING_LAG.md#what-is-hardest-to-do-in-water) raises the possible conflicts from 56 to 66 on movements alone. The starting difference still resolves them if both centers are exact. Check where each zero falls between the marks separately from locating its reference, checking drift and independently redrawing. The joint effect of uncertain alignment and center location is open.

**27 December 2026 · R421, step 14 · Model evidence.** For production I would still compare gap, tilt, circulation and core profiles across repeated launches at the same age. These records say nothing new about the repeatability of the flow.

For measurement test how the two sets of levels meet the grid together with the locations of both center references. [Two uncertainties together](docs/physics-first/RING_COUPLING.md#what-is-hardest-to-do-in-water) can leave 36 possible conflicts even with both starting heights and all four reference gaps recorded. Either exact alignment or exact centers suffices here. In the Narrow example both signed offsets reverse between explanations. Establishing their directions could help. Check drift and independent redrawing separately. No physical tolerance follows.

**27 December 2026 · R422 · Model evidence.** For production, compare gap, tilt, circulation and core profiles at the same age across launches. The new comparison uses the same ten maps and gives no new evidence about repeatability. Slower spreading can still leave the area growing.

For measurement I would save the two starting heights separately, with the four movements and all four reference gap counts. At 0.8 µm spacing, [knowing the direction of the common center shift](docs/physics-first/RING_SIGNS.md#what-is-hardest-to-do-in-water) resolves all tested pairs through 0.2 µm of shift, even with half a step of uncertain alignment. Without the gaps, knowing both directions can still leave 36 conflicts. Whether calibration can reliably distinguish the sign near zero remains open. Treat an uncertain sign as unknown. Check drift and independent redrawing separately. No equipment tolerance follows.

**27 December 2026 · R423 · Model evidence.** For production, check whether the gap, tilt, circulation and core profiles repeat across launches at the same age. The ten maps are unchanged. At 9 mm the area still grows even as the partner slows spreading.

For measurement [which counts we keep](docs/physics-first/RING_GAPS.md#what-is-hardest-to-do-in-water) matters. Keep both starting heights, four signed movements and the direction of the common center shift. At 0.8 µm spacing the lower facing count and upper far count suffice through 0.2 µm of shift. With both signed circulation changes the lower facing count alone suffices. The Narrow example shows why two unequal gaps can conceal a swap. I would keep the raw positions and test how tightly calibration through the filled tank can bound the shift, especially when the possible values straddle zero. Check drift and independent redrawing separately. No hardware tolerance follows.

**27 December 2026 · R424 · Model evidence.** For production, compare gap, tilt, circulation and core profiles at the same age across repeated launches. We used the same ten maps. Whether we can reproduce the flow in water is still open.

For measurement, save the raw positions and [both endpoints of the calibration interval](docs/physics-first/RING_INTERVALS.md#what-is-hardest-to-do-in-water). At 0.8 µm spacing a range from 0 to 0.002 µm gives zero conflicts with the two chosen gap counts. Moving the range so it straddles zero leaves 36 possible matches even with all four counts and three with both signed circulation changes. Try recovering known displacements through the filled tank on either side of zero and the rounding boundaries. Can calibration also resolve which set of local marks leads the other? Keep drift and independent redrawing separate. The model sets no hardware tolerance.

**27 December 2026 · R425 · Model evidence.** For production, I would still check the gap, tilt, circulation and core profiles across launches at the same age. The ten maps did not change. At 9 mm the area can grow even while the partner slows spreading.

For measurement, keep raw positions, the center interval and horizontal alignment. At 0.8 µm spacing, [recording which vertical grid leads](docs/physics-first/RING_LAG_SIGN.md#what-is-hardest-to-do-in-water) can remove all three circulation matches across zero with two counts. With unknown horizontal alignment, 20 position matches remain even with four. Can known displacements through the filled tank recover the direction on both sides of zero and near the half-step wrap? An uncertain sign leaves those conflicts open. Check drift and independent redrawing separately. Real calibration data could change this priority. No equipment tolerance follows.

**28 December 2026 · R426 · Model evidence.** For production I would still check whether the gap, tilt, circulation and core profiles repeat at the same age. Even perfect knowledge of the grid offset cannot establish launch repeatability or turn slower spreading into evidence of contraction.

For measurement, [the offset itself can change the result](docs/physics-first/RING_EXACT_LAG.md#what-is-hardest-to-do-in-water). At 0.8 µm spacing and s in [−0.001,0.001] µm, all four counts leave three circulation matches at +0.2005 µm. Two counts separate them at +0.201 µm. Both sides of the half-step wrap can leave all three even though the sign changes. I would compare raw positions with known displacements in the filled tank, including near zero and the wrap. Keep drift, horizontal alignment and independent redrawing separate. A measured range or evidence that another error dominates could change this priority. The model gives no equipment tolerance.

**28 December 2026 · R427 · Model evidence.** For production I would compare repeated launches at the same age first. Check gap, tilt, circulation and core profiles. The modeled area at 9 mm can still grow while the partner slows spreading. Offset calibration cannot establish that the launch conditions repeat.

For measurement, I would check where the [whole calibrated range](docs/physics-first/RING_LAG_ARC.md#what-is-hardest-to-do-in-water) lies. At 0.8 µm spacing with s in [−0.001,0.001] µm, +0.300 ± 0.099 µm still separates three Narrow comparisons using two counts with both signed circulation changes. A range crossing zero can instead allow two different true offsets to give identical records even with four counts. Use known displacements through the filled tank near zero and the half-step wrap. Retain raw positions and both endpoints. Drift, horizontal alignment or independent redrawing tests could change this priority. These modeled limits establish no equipment tolerance.

**28 December 2026 · R428 · Model evidence.** For production I would first check whether the gap, tilt, circulation and core profiles repeat at the same age. At 9 mm the modeled area can grow despite slower spreading. A calibration comparison on the same ten maps supplies no test of launch repeatability.

For measurement, I would establish the [independent bound on the true offset](docs/physics-first/RING_LAG_PLAN.md#what-is-hardest-to-do-in-water) separately from the possible error of a later reading. On the 0.8 µm grid, if the count choice must cover every reading, any positive error gives the same minimum as the bound alone. With center shifts from −0.001 to +0.001 µm and offsets bounded by 0.2 µm, even four counts can leave all three Narrow matches with circulation. A reliable sign allows two counts. Test known displacements through the filled tank on both sides of zero and across the wrap. Keep raw positions and both endpoints. Drift, horizontal alignment, independent redrawing or evidence that the sign cannot be resolved could change this priority. No equipment tolerance follows.

**28 December 2026 · R437 · Model evidence.** For production, compare repeated launches at a common age for gap, tilt, circulation and core profiles. A second ring can slow spreading at 9 mm while the area still grows. The new recording calculation leaves the difficulty of reproducing this flow open.

For measurement, I would check **where we can determine the offset direction independently**. With both signed circulation changes on the [three Narrow comparisons](docs/physics-first/RING_LAG_JOINT.md#why-the-two-measurements-work-together), either the sign alone or a reading with any positive error can leave every comparison ambiguous in the first example. Together they allow four counts through 0.025 µm. In the small crossing even a full-circle reading leaves the benefit of two counts and the sign. Move a known reference through the filled tank on both sides of zero and the wrap. Save raw positions and both ends of each range. Record where the direction is unresolved. Drift, horizontal alignment, redrawing differences or a common bias in both instruments could change this priority. No experimental tolerance follows.

**28 December 2026 · R439–R440 · Working hypotheses.** For production I would still test whether the two rings reach the right geometry and strength together. For measurement I would compare independent views and tracings on repeated releases. The [8 mm model](docs/physics-first/RING_CONTOUR.md) predicts a change in area rate from +8.78 to −1.38 mm²/s. A partner effect of 10.16 mm²/s is a larger target than resolving shrinkage itself. The [two widths](docs/physics-first/RING_WIDTH.md) already move in opposite directions, so measuring just one could mislead us.

If the launch and measurements hold up, I would look for renewed spreading while the core is intact, or loss of circulation and splitting during the encounter. For sustained driving, measure how much stretching reaches the core for the work done at the boundary. The [forecast and tests](docs/physics-first/OVERVIEW.md#what-might-go-wrong-first) explain what could change that order. The project has no new tank data or paired time history.

**28 December 2026 · R429 · Model evidence.** For production, compare the gap, tilt, circulation and core profiles across launches at the same age. The ten 9 mm maps still concern initial slowing while the area grows. They add no evidence about launch repeatability.

For measurement, the [two Narrow examples](docs/physics-first/r429/REPLAY.md#worked-narrow-records) make the behavior near zero decisive. Offsets of opposite sign can agree on an unresolved direction, a zero reading, every saved mark and both signed changes in circulation. This works however small the positive unresolved width and error. A filled-tank test should approach zero, both band edges and the half-step wrap from both directions with known displacements. Keep the raw positions, both calibration endpoints and the paired answers. A displaced zero, drift or disagreement across independent tracings could change which model applies. Check horizontal alignment separately. The model gives no equipment tolerance. Whether a particular observed report can still distinguish the tracings remains open.

**29 December 2026 UTC · R430 · Model evidence.** For production, the same 9 mm maps still show initial slowing while the area grows. Compare the gap, tilt, circulation and core profiles at a common age across launches. A calibration check cannot establish launch repeatability.

For measurement, [one unresolved reading](docs/physics-first/RING_LAG_REPORT.md#how-to-use-the-reading) can call for two saved counts and another only one. The distinction can turn on an included endpoint. In a filled tank, pair each known displacement with both answers, the raw positions and both calibration endpoints. Compare opposite displacements and repeat in both directions through zero, the two category edges and the wrap. A common signed reading error suggests zero bias. Unequal edge distances from an independently checked zero suggest asymmetry. Repeat the same steps over time to check drift. If the known offset fails either test, another offset fitting the answers cannot rescue that calibration. Check horizontal alignment and independent redrawing separately. No measured tolerance follows. The [next calculation](SESSION_HANDOFF.md#next-task) asks how unequal band edges affect the audit.

**29 December 2026 UTC · R431 · Model evidence.** For production, keep comparing gap, tilt, circulation and core profiles across launches at a common age. The 9 mm result still gives a large initial slowing while the area grows. Changing how we read the alignment adds no evidence of launch repeatability.

For measurement, [one point at the wrap](docs/physics-first/r431/REPLAY.md#the-two-offsets-in-example-b) can change the minimum from one count to four. Pair known opposite displacements through the filled tank. If +x is positive while −x is unresolved for 0 < x < 0.4 µm, the positive edge is closer than x and the negative one is at least x away, provided the zero is correct. Check the zero independently. Compare signed reading errors, reverse the approach and repeat over time to test for bias, approach dependence or drift. Keep raw positions, both calibration endpoints and the paired answers. If the possible edge locations straddle a decision boundary, the appropriate choice may still be uncertain. Check horizontal alignment and independent redrawing separately.

**30 December 2026 UTC · R432 · Model evidence.** For production, the 9 mm maps still predict 8.28 mm²/s less initial spreading with 0.50 mm²/s of area growth. Compare gap, tilt, circulation and core profiles at the same age across launches. The calibration result adds no launch data.

For measurement, [one distance shared by opposite steps](docs/physics-first/RING_LAG_STEPS.md) can rule out an extra negative offset that would require four counts instead of one. The key unverified assumption is equality of the actual displacements through the filled tank. Measure both from an independently checked zero and keep raw positions, both endpoints and both answers. With equal opposite steps, resolving just the positive side requires its edge to be closer to zero. Resolving just the negative side in another pair requires the reverse. Those two results together would reject the joint assumptions. Check the displacements, zero, error bounds, approach and drift before interpreting a conflict. Verify horizontal alignment and independent redrawing separately. The [bounded mismatch comparison](docs/physics-first/RING_LAG_MISMATCH.md) tests how much agreement matters. No measured accuracy or equipment tolerance follows.

**30 December 2026 UTC · R433 · Model evidence.** For production, compare gap, tilt, circulation and core profiles across launches at the same age. The modeled area at 9 mm still grows by 0.50 mm²/s despite 8.28 mm²/s less spreading. We have no new launch evidence.

For measurement, [the original calibration readings](docs/physics-first/r433/REPLAY.md#worked-narrow-records) leave no positive margin for unequal steps. A different reading can give a positive margin even for the same target. Keep both raw endpoint positions and the checked zero through the filled tank. The [difference between the two displacements](docs/physics-first/r433/REPLAY.md#what-is-hardest-to-do-in-water) includes the zero twice. A translation common to all three positions cancels. Check approach, drift, horizontal alignment and independent redrawing separately. Which limitation dominates remains open until we have position and launch data. The [next calculation](SESSION_HANDOFF.md#next-task) asks how the result changes if the zero position on the displacement scale is known only within one common interval.

**30 December 2026 UTC · R434 · Model evidence.** For production, the open question remains whether gap, tilt, circulation and core profiles repeat together at a common age across launches. This comparison supplies no new release evidence. The modeled 9 mm area still grows at 0.50 mm²/s despite 8.28 mm²/s less spreading.

For measurement, [one physical zero](docs/physics-first/r434/REPLAY.md#one-count-or-four) can constrain the sum of two edge distances even when neither distance is known. In a modeled Narrow record with both signed changes in circulation, a common zero makes one count sufficient. Different zeros within ±0.02 µm leave four necessary. A [separate example](docs/physics-first/r434/REPLAY.md#twenty-out-of-twenty-six) gives 26 possible disjoint comparisons but at most 20 together. Check the raw endpoints and every timed zero reading through the filled tank. Test approach and drift separately. A common fit cannot prove that the reference stayed still. A bound on how far it could move between checks would help assess whether the smaller choice is justified. Check horizontal alignment and independent redrawing too.

At each step, ask whether the result changes either answer. When it does, add a dated note here with the evidence link, whether it came from a model or an experiment, and what could change the judgment. When a leading obstacle emerges, raise it with the owner and explain why. Otherwise keep the question open. Use the work already in scope.

## Continuation preference · 17 December 2026

**R320 supersedes the November direction question.** When the owner says
`Continue`, resume the newest active work in the [handoff](SESSION_HANDOFF.md#next-task)
unless the owner specifies a different direction. Keep the normal session checks,
publication scope, unfinished work and scientific stop conditions. The older
R272 investigation remains available if selected explicitly.

## Earlier direction decision · November 1

**Owner's preference: 2026-11-01; clarified in a follow-up.** This document
records an interest in physics- and engineering-based questions. It is **not a
standing priority override** of earlier research plans or an instruction to
abandon them. Preserve the old plans, calculations, and evidence.

## Why the direction changed

The owner became tired of both Navier–Stokes projects because the ongoing
mathematical and computational work was difficult to understand. The owner
has some familiarity with PDEs but wants an **engineering or physical approach**.
The pursuit of a mathematical singularity is left to others.

This is a change in interests and priorities, not a technical claim that
the previous research was false or that it could not succeed.

## What this means for future work

- The older singularity-oriented work, including the R272 n=4 handoff,
  is **available as an option**, not automatically canceled or chosen.
- If fluid mechanics becomes interesting again, begin with an intelligible
  physical phenomenon, a realistic apparatus, and quantities that could be
  observed or measured.
- Favor sound engineering reasoning: forces, pressure gradients, flow rates,
  power, energy budgets, length/time scales, Reynolds number, and other
  dimensionless parameters as appropriate.
- Use PDE analysis, CFD and optimization as necessary *tools*, not objectives
  in their own right. Explain the physical meaning and limitations before
  proposing elaborate numerics.
- Keep the distinction explicit between a prescribed kinematic animation,
  a validated numerical fluid solution, and an experimentally demonstrated
  flow. The existing rendered actuator hardware does not create its
  illustrated tracer field.

## Possible future questions, not assigned tasks

Examples include measurable vortex stretching or breakdown; how jets, pumps
or moving walls create and control swirl in water; actuator power and
pressure requirements; and whether a small bench experiment agrees with
a simple model. These examples are suggestions, not a new project plan.

If the owner chooses an engineering/physics direction, a proposal should
start by answering:
1. What physical effect are we trying to understand?
2. What apparatus might actually produce it?
3. What should happen, and why?
4. What could we measure to distinguish competing explanations?
5. What is the smallest useful simulation or experiment, and when should it stop?

Prefer a modest, falsifiable physical demonstration over extensive abstract
computations whose engineering interpretation is unclear.

## Scope and historical record

`navier-stokes-vortex-lab` is the better candidate for any eventual
physics-first investigation, but only if the owner decides to return.
`navier-stokes-physical-approximation` remains more closely associated
with the mathematical singularity construction and is not a current priority.

This preference is recorded here; **the other repository is unchanged**.
Preserve old plans, negative results, resource gates, and experimental
evidence. The [latest handoff](SESSION_HANDOFF.md#next-task) governs continuation here.
