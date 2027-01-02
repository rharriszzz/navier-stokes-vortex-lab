# Project status

**[Can one vortex ring make another tighten?](docs/physics-first/OVERVIEW.md)**

We have a 20 ms simulation of a single ring and initial rates for two rings. The [plan for a tank experiment](docs/physics-first/OVERVIEW.md#how-far-are-we-from-doing-this-in-water) explains what remains before we can claim sustained tightening and [which limitations we’d test first](docs/physics-first/OVERVIEW.md#what-might-go-wrong-first). The entries below give the supporting studies, newest first. [Next task](SESSION_HANDOFF.md#next-task) · [Research milestone](PROJECT_DIRECTION.md#when-to-update-main)

**Scientific R440 · R463 · 2 January 2027 UTC.** [Would a second view protect the outward flow estimate?](docs/physics-first/RING_FINE_VIEW.md) At the 9 mm gap, identical 0.500 mm averages can hide a change across the fixed outlines. Split each into four 0.250 mm squares. For a difference with spatial slope bounded by 0.001 s⁻¹, limiting each smaller vector mean to 0.0814896 µm/s protects the original 0.05817 percentage points of room. At 0.009 s⁻¹ even exact means leave the smaller margin unresolved. An allowed difference of 0.470517 µm/s suffices for a reduced wave to reach it. Both the slope and the accuracy need independent evidence. [Figure](docs/physics-first/r440/fine_view.png) · [Proof](docs/physics-first/r440/REPLAY.md) · [Try a bound](docs/physics-first/r440/REPLAY.md#reader) · [Verification](docs/physics-first/r440/resources.txt) · [Next, check variation along the two axes](SESSION_HANDOFF.md#next-task)

**Replay interruptions.** Two callers reported 143 while the original work continued writing. The second caller's own trace ends in SIGKILL. The sender is unknown. No sleep, reboot or memory kill is evident during these calls. See the [timings and checks](docs/physics-first/r440/resources.txt). Both fresh calls completed after exit, source, ownership and resource checks.

**Scientific R439 · R461 · 2 January 2027 UTC.** [How much outward flow can identical square averages hide?](docs/physics-first/RING_SQUARE_FLUX.md) On the 9 mm Lower map, L ≤ 0.000776861 s⁻¹ for the difference between possible fields protects the remaining 0.05817 percentage points. At 0.008540364 s⁻¹ a smooth wave can use them up with no change to any of the 220 square averages. The physical value of L and the sharp threshold remain unknown. [Figure](docs/physics-first/r439/square_flux.png) · [Reader and proof](docs/physics-first/r439/REPLAY.md#reader) · [Verification](docs/physics-first/r439/resources.txt) · [Finer view result](docs/physics-first/RING_FINE_VIEW.md)

**R457 and R460 · 1 January 2027 UTC · [Navier–Stokes literature review](docs/literature/2027-01-01/README.md).** The [catalogue](docs/literature/2027-01-01/index.html#catalogue) covers 3,143 records. The four chapters cite 159, including four for withdrawal status only. [Unforced breakdown claims](docs/literature/2027-01-01/BREAKDOWN.md) · [Ring measurements](docs/literature/2027-01-01/WATER.md) · [Boundary inputs](docs/literature/2027-01-01/WATER.md#which-wall-inputs-do-the-proofs-use) · [Wider survey](docs/literature/2027-01-01/SURVEY.md) · [Source checks](docs/literature/2027-01-01/SOURCES.md)

**[What can exact readings miss?](docs/literature/2027-01-01/LOOPS.md)** The full normal vorticity map, circulation and a finite set of square averages can agree for two snapshots while outward flow across a known outline differs. [Scientific R439](docs/physics-first/RING_SQUARE_FLUX.md) quantifies this for one placement. The independent-zero comparison is deferred.

**R455–R456 and R458–R459 · 1 January 2027 UTC.** Windows standby accounts for the [7 h 10 min 51.46 s timing gap](docs/workflow/REPLAY_SIGNALS.md#when-the-wall-and-elapsed-clocks-disagree) and the separate [3 h 00 min 30.92 s interruption during delivery](docs/workflow/REPLAY_SIGNALS.md#sleep-while-sending-the-reply). Renew the [Windows request](docs/workflow/SESSION_PROTOCOL.md#prevent-idle-sleep-on-daisy) on daisy while working and shorten it to two minutes for delivery. All elapsed checks and accepted totals stand. The separate exit 143 events remain unexplained.

**Scientific R438 · 1 January 2027 UTC.** [Which scale located the endpoints?](docs/physics-first/RING_LAG_REFERENCE.md) In two modeled Narrow B examples the physical zero can follow exactly the same paths under either calibration. Keep positions and both signed changes in circulation. In the first example, reading the endpoints on the same scale as the zero reduces the minimum from four counts to one. In the second, an independently fixed physical interval reverses that result. [Figure](docs/physics-first/r438/lag_reference.png) · [Reader and thresholds](docs/physics-first/r438/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R437 · 31 December 2026 UTC.** [When does a shared error help?](docs/physics-first/RING_LAG_BIAS.md) In modeled Narrow B, keep positions and both signed changes in circulation. All five zero readings indicate 0 with individual uncertainty of ±0.010 µm. Allow another ±0.015 µm for an offset in the scale. With one offset throughout, the middle reading and either fixed end check protect a single saved count. With separate offsets, four counts are needed. Even knowing every possible absolute change [can hide a decisive difference in direction](docs/physics-first/r437/REPLAY.md#the-same-absolute-changes). [Figure](docs/physics-first/r437/lag_bias.png) · [Reader and thresholds](docs/physics-first/r437/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R436 · 31 December 2026 UTC.** [Which zero reading matters most?](docs/physics-first/RING_LAG_READINGS.md) In the five-check Narrow B model, keep positions and both signed changes in circulation. A middle reading of 0 ± 0.020 µm lets one saved count suffice. Even exact readings of 0 at the other four checks leave us needing four counts if we miss the middle. With all five readings at 0, keeping just the sharp limit on motion cuts the one-count margin from 0.020 to 0.005 µm of reading error. [Figure](docs/physics-first/r436/lag_readings.png) · [Reader and thresholds](docs/physics-first/r436/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

**Scientific R435 · 31 December 2026 UTC.** [How far can the zero move between checks?](docs/physics-first/RING_LAG_SEQUENCE.md) The same five observations can require one saved count or four. In modeled Narrow B, keep both signed changes in circulation, fix the zero at the beginning and end, and allow 0.015 µm of motion per transition. One count suffices with the informative check second or fourth. Put it third and four are needed. A return to the starting position can hide a larger excursion in the middle. [Figure](docs/physics-first/r435/lag_sequence.png) · [Reader and thresholds](docs/physics-first/r435/REPLAY.md#reader) · [Next task](SESSION_HANDOFF.md#next-task)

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

**R283 · 21 November 2026.** The 10 mm vortex starts with a 15.90564 Pa pressure rise from the axis to 30 mm. The radial acceleration meets its target on all grids. EOS recovery limits force-gradient convergence on the finest grid. R284 completed the proposed shear test. [Initial state and results](docs/physics-first/VORTEX_EQUILIBRIUM.md) · [Independent review brief](docs/physics-first/INDEPENDENT_REVIEW.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R281 · 2026-11-21.** At 100 Pa the largest quarter-period energy defect was 0.280% of initial wave energy, down from 45.4% at 10 Pa. Both waves had the same measured speed to 0.001 m/s. Heating remains unresolved. [Measured comparison](docs/physics-first/ACOUSTIC_100PA.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R280 · 2026-11-21.** SU2 8.6.0 with CoolProp water is installed as `su2-water` on daisy. All six CFD settings closed the mass and momentum budgets. Both fine grids passed the 10 Pa wave speed and amplitude criteria at both time steps. The shifted total-energy differences cannot resolve percent-level acoustic losses at 10 Pa. [Results and precision limits](docs/physics-first/ACOUSTIC_RESULT.md) · [Next task](SESSION_HANDOFF.md#next-task)

**R277 · 2026-11-21.** The finite-cylinder spreading reference passed. After 5 s the peak moved from 10.000 to 11.186 mm, and the axis-to-30 mm pressure rise fell from 15.902 to 12.491 Pa. Energy loss agrees with integrated shear dissipation. A compressible water run and the physical concentration limit remain open. [Results and figure](docs/physics-first/SPREADING_RESULT.md) · [Physics-first plan](docs/physics-first/README.md) · [Next task](SESSION_HANDOFF.md#next-task)

## Historical status through R272

[R272 spatial comparison design](docs/realizability/MANUFACTURED_SPATIAL_DESIGN_R272.md) fixes a separate n=4 source
contract with full sparse and both-degree angular evidence. The prospective
16-MiB/1-MiB evidence caps leave physical and whole-task resource gates unchanged;
actual n=4 resource fit remains unknown. R270 stays INCOMPLETE; all ten allocations
remain spent. The proposed source/fake-test implementation is historical.

Updated 2026-09-27 (America/New_York), through R272. PC/WSL daisy owns the
repository. **R232 corrects the recoverable R231 caller failure and resumes the
same authorized, unspent one-use fixture, then spends it on a PETSc LU failure.**
The [R232 result](docs/realizability/POISEUILLE_RESULT_R232.md) records an
`INCOMPLETE` worker exit 1 at symbolic LU with “Matrix is missing diagonal
entries.” The manager confirmed an empty group and the worker PID/cgroup are
gone. No numerical report or pre-exit resource snapshot exists, so actual
memory events, rank and accuracy remain unknown. **The one-use allocation is
spent 1/1; that allowance cannot be reused.** [R233 source review](docs/realizability/POISEUILLE_SPARSE_REVIEW_R233.md)
demonstrates that CSR conversion discarded zero pressure/scalar diagonal slots
and repairs their storage without changing the operator. All 59 standard-library
tests pass; no numerical imports or new workload ran. [R234 admission](docs/realizability/POISEUILLE_ADMISSION_R234.md)
granted one new n=2 fixture. [R235 result](docs/realizability/POISEUILLE_RESULT_R235.md)
spent it 1/1: the worker reached the sparse linear solve and refused with
`Refusal: sparse linear solve failed`. Exit 1 and empty cleanup are confirmed;
no numerical report or resource snapshot exists, so the exact KSP reason,
accuracy and resource events remain unknown. Both allocations are spent 1/1.
[R236 review](docs/realizability/POISEUILLE_KSP_REVIEW_R236.md) adds KSP reason,
nonfinite-answer count and optional PC failure reason to future refusal logs.
All 62 standard-library tests pass with no numerical imports. No new allocation
or live scope occurred in R236. [R237 admission](docs/realizability/POISEUILLE_ADMISSION_R237.md)
granted one instrumented fixture. [R238 result](docs/realizability/POISEUILLE_RESULT_R238.md)
spent it 1/1: KSP -11, 405 nonfinite answer entries and PC reason 2 (reported
numeric zero pivot). Worker/caller exited 1 with empty cleanup but no numerical
or resource report. Those three allocations were spent 1/1 at R238. For the current task, follow the
[single task](SESSION_HANDOFF.md#next-task).

Historical R231 context: the
[prelaunch result](docs/realizability/POISEUILLE_PRELAUNCH_R231.md) records a
caller import-path failure before preflight, timer, reservation or worker; the
fixed run directory was then absent and zero numerical attempts were spent.
The user corrected R231's premature stop. R232's caller now resolves imports
from outside the repo and has a tested outer timer boundary without FEM or
manager activity. It was published at 980ef7f before the one-use launch.
The historical
[R230 review](docs/realizability/POISEUILLE_ADMISSION_R230.md) accepts reuse of
R229's completed artifact evidence and repairs exact FFCx package/runtime identity.
R229's setup resource refusal remains false: 303 memory.max events at 1536 MiB,
no OOM/kill; no numerical footprint inferred. R230 ran no FEM. Its 56 standard-library
tests passed without numerical imports.
Full convergence/tank/B2 launches remain unadmitted.
R231 user-supplied status reports Sol/high after a model change, weekly 97% and
Luna Reserve 99%; distinct session IDs, token snapshot and redacted account
fields are in REQUEST_LOG.md. These are snapshots, not independent checks.
R231 STARTED c90193e, allocation c3b5598 and completion db68c61 were published.
R232 completion 7c41b80 verified by clean pull; R233 STARTED c08eb25 published.
R233 completion 15c62dd verified by clean pull; R234 STARTED 6cc9e88 published.
R234 completion 49a56cb verified by clean pull; R235 STARTED f7ac565 published.
R235 completion fe5295b verified by clean pull; R236 STARTED 2e21a9c published.
R236 completion 739eff8 verified by clean pull; R237 STARTED d5872eb published.
R237 completion efc9dbc verified by clean pull; R238 STARTED 6625a89 published.
R238 prelaunch evidence cd3cc5e published; completion delivery belongs in Git/final response.
R230 supplied snapshot: preceding completion 13m 26s / 11:45 AM; 938,400 tokens
(831,406 input, 17,031,424 cached, 106,994 output, 23,518 reasoning). Current
Astra/high, weekly 98% (11:23 Oct 3 reset), Luna Reserve 99% (10:18 Oct 3 reset).
Distinct resume/status session IDs and all redacted fields are in REQUEST_LOG.md.
These are reported snapshots, not independently checked or project-specific use.
No model/session switch; R229 completion 2943a8a verified by clean pull.
R230 STARTED ad40b3a published; completion delivery belongs in Git/final response.
R223 was published as c679cfa. Historical September 22 snapshot: 21m 22s / 9:33 PM completion; 355,910 total
tokens (300,015 input, 8,700,288 cached, 55,895 output, 20,311 reasoning);
current Astra/high; 53% weekly left (17:37 on 28 Sep reset), 283 credits,
100% Luna Reserve (21:34 on 29 Sep reset). Full supplied fields and distinct
session IDs are in REQUEST_LOG.md R223. These are user-reported values,
not project-specific usage. R222 completion bdc51f9 is verified on live remote main.
**R222 completed single-fixture source; FEM and physical workloads
remain paused, with zero execution attempts.** The
[R222 source and admission review](docs/realizability/POISEUILLE_DRIVER_R222.md)
records the earlier 33 import-free checks. R225 subsequently reviewed and
repaired that source; R226 completed the launcher; R230 admission decision is linked above. R220 was published as
f252f31; R221 reminder as cecb4dd. The
[cost estimate](docs/PROJECT_RESOURCE_AND_COST_ESTIMATE.md) now includes confirmed
$40 packages and the $100 Pro upgrade. The [process/model review](docs/PROCESS_REVIEW_AND_MODEL_ROUTING.md)
proposes clearer switching criteria and more complete steps using GPT-6 Luna,
Sol and Astra. R219 prioritizes good progress at each step and retaining context
whenever shortening it might impair that progress;
AGENTS.md records that preference. R218 clarifies that document-length reduction
was measured, but its performance benefit was not established. No model switch
occurred. Follow the single [next task](SESSION_HANDOFF.md#next-task). The complete
[essay on feasibility, physical limits and cost](docs/realizability/WATER_EXPERIMENT_FEASIBILITY_AND_COST.md)
was assembled and reviewed for clarity in R204–R206. It includes both ownership
cost routes without reproducing the conversation, published in a2f151b.
R207/R208 clarify that this is the primary review document; the R200 outlook
retains detailed supporting physics. R209 adds a short description and link
in [README.md](README.md), published with its records in b4db4ff. R211 removes
the README preview image and caption, published with its records as 18a372c.
The essay remains available for user review. Supporting findings follow.
R200's requested
[broader water-experiment assessment](docs/realizability/WATER_EXPERIMENT_OUTLOOK_R200.md)
is complete: cautious optimism for roughly 10→3 mm contraction, less confidence
for 10→1 mm, and doubt about 10→0.1 mm in the current concept. Boundary delivery
and measurement bias appear more immediate than bulk compressibility; thermal
gradients can matter early to precise momentum accounting. These are conditional
judgments, not demonstrated performance.
R201 adds an [ideal-hardware thought experiment](docs/realizability/WATER_EXPERIMENT_OUTLOOK_R200.md#r201-if-sensing-and-actuation-were-perfect):
removing delivery/sensing limits improves the forecast, but thermodynamics,
cavitation, heat and acoustics still change the solution. A conditional Gaussian
screen reaches vapor pressure near b=66 µm at atmospheric background pressure;
it is not a universal cutoff or an achieved result.
R202/R203 adds [cost versus captured dynamics](docs/realizability/COST_VERSUS_CAPTURED_RANGE_R202.md),
with both ownership routes. A modest atmospheric contraction apparatus is
estimated at $12k–35k from scratch or $5k–18k additional in an equipped lab,
excluding research labor. Extra pressure earns no range if delivery/optics
limit first. These are budgetary judgments, not quotations or performance claims.
Latest request is R271 (Continue only); no new session/status snapshot was supplied.
Latest technical work: [R271 angular interpretation](docs/realizability/MANUFACTURED_ANGULAR_INTERPRETATION_R271.md). The R232 account below is historical.
R226 previously passed 49 import-free checks for the R222 driver and
[R196 cube adapter](docs/realizability/CUBE_ADAPTER_R196.md); those were not rerun in R227.
R232 reached actual FEM/PETSc symbolic LU but produced no numerical report;
convergence remains untested. The full suite remains unadmitted; the R230
single-fixture numerical allocation is spent 1/1.
No boundary-driven core or feasible contraction range is established.

| Current question | Answer |
|---|---|
| What works? | Illustrative animation, saved-data checks and separate reference/analysis tools. |
| Is the engineering goal demonstrated? | No validated boundary-driven contraction or boundary-only state estimator exists yet. |
| What did the latest step establish? | R271 reconstructs both-degree raw angular actions and exact reaction/stress errors. The n=2 physical refusal remains; no isolated source repair is justified. [Review](docs/realizability/MANUFACTURED_ANGULAR_INTERPRETATION_R271.md). |
| What blocks trusted numerical control results? | R246 Poiseuille and R253 rotation passed their fixed oracles. The manufactured pilot fails its angular physical budget; spatial/time convergence remains untested. B2 still fails its independent response-accuracy comparison; q64/q96 remain unused. |
| What is next? | Astra/high designs a separate bounded n=4 comparison with scalable evidence and fixed gates, then stops before implementation/admission; follow the single [next task](SESSION_HANDOFF.md#next-task). |

## Goal and present conclusion

The user's goal is **a boundary-driven finite experiment that is essentially
similar in its important dynamics, even with substantially different numerical
profiles, timing and driving**. R188 removes percentage agreement with a paper
field as a prerequisite. Quantify what the analogue achieves before a movie. R185 permits fluid ports, boundary actuation and
sensors, and interior tracer measurements through boundary/exterior cameras.
R186 asks to evaluate radius contraction, similarity-time range and actual
duration together before selecting a feasible target. R172 confirms the reference is
OpenAI's [*Finite time blowup for Navier–Stokes*](https://cdn.openai.com/pdf/32d9f210-8b73-45e0-91bc-82a30aef8a9a/navier-stokes.pdf),
released with its [September 8 announcement](https://openai.com/index/navier-stokes-solution/).

**We have a working illustrative animation pipeline, a separate finite
reference flow, and useful numerical verification tools. We have not yet
demonstrated an accurate boundary-driven contracting flow, boundary-only
state estimation, or any physically validated number of decades.**
The completed preview is a visualization milestone, not completion of the
engineering goal.

R173 explicitly accepts that boundary-only forcing and sensing might make
the goal impossible, provided the project gives a clear explanation. A
supported negative result or a quantified finite limit is therefore a useful
deliverable. R185 explicitly broadens sensing to include optical interior
measurements while retaining boundary actuation.

The paper's Theorem 1.1 concerns smooth forcing in the fluid volume, starting
from rest, with bounded kinetic energy and finite-time unbounded velocity.
It does not provide a finite tank with boundary actuators and sensors.
Replacing that forcing by boundary action is an additional engineering and
control problem. Our attainable finite range must be measured, not inferred
from the theorem. We are not attempting to simulate the singular limit.

R188 makes essential similarity the primary objective. The proposed
[similarity contract](docs/realizability/ESSENTIAL_SIMILARITY_CONTRACT_R191.md)
separates coherent core contraction, coupled radial/axial motion, viscous
competition and any claimed perturbation-mediated momentum transport.
Different dimensions, speeds, profiles and schedules may be acceptable;
quantitative measurements, conservation and uncertainty remain necessary.
A contracting-vortex analogue and evidence for the paper-inspired mechanism
are distinct achievements. A full finite paper witness is needed only for a
specific replication claim, not as a gate for every useful analogue study.

## What we have succeeded in doing

| Aspect | Accomplishment and evidence | Limit of the result |
|---|---|---|
| End-to-end visualization | Deterministic Python/RK4 tracer generation, saved-frame checking, POV-Ray rendering and H.264 encoding work together. R169 produced a checked 30-frame, one-second, 320×180 preview. | Motion comes from a prescribed velocity field. No boundary-control calculation generates this movie. |
| Input integrity | The independent [trajectory checker](check_trajectories.py) passed the actual PC inventory of 450 frames with 128 tracers each; separated frames 1/225/450 were visibly different. | Finite coordinates, bounds and motion do not establish incompressibility, momentum balance or integration convergence. |
| Cross-platform rendering | Mac renderer failure was diagnosed and repaired; installed revision 6 passed beads and project-frame checks. PC headless, one-thread rendering passed the bounded preview. | Mac and PC used different saved datasets; no equal-input performance comparison is established. The earlier PC crash's exact cause is unresolved. |
| Physically interpretable reference | [Reference code](realizability/reference.py) defines a smooth divergence-free, windowed Gaussian-vorticity target in SI units, with core radius 10 mm → 3 mm over 100 s. | This is a prescribed verification/reference field, not the paper's witness or an achieved boundary-driven trajectory. It is separate from the movie field. |
| Boundary commands | [Six implemented modes](realizability/boundary_modes.py) cover balanced normal strain, tangential swirl and both phases of normal/tangential m=4 perturbations. | These are ideal continuous wall velocities, not a validated finite actuator array or a successful six-input response campaign. |
| Measurement and analysis tools | Signed strain/rotation/mode features, core-peak diagnostics, stress correlations, pressure-difference covariance and phase-aware rank/identifiability tools exist. | Synthetic feature/rank checks do not establish sensor observability or an estimator for the actual flow. |
| Fluid solver verification | Two optional finite-element Stokes backends exist. B2 provides divergence-conforming discretization and passed scoped mass-balance/arithmetic checks where B1's strong-divergence screen failed. | Neither is a validated nonlinear contraction simulation. B2's physical-response accuracy gate still fails. |
| Independent error detection | Independent swirl reference, boundary-load checks, disk integration and stability studies expose wrong answers despite small linear residuals. | Detecting the error is a useful success; resolving it is still necessary before using the response for engineering. |

The [track overview](PROJECT_TRACKS.md), [benchmark](BOUNDARY_CONTROL_HANDOFF.md)
and [control roadmap](CONTROL_RESEARCH_ROADMAP.md) document the foundations.
Their older future-task language is historical where it conflicts with the
current handoff or the R185 sensing clarification below.

## What the current movie actually shows

The preview is `/tmp/r169-preview-EnjJq0/preview.mp4`, disposable local output
outside Git. R169 recorded H.264, yuv420p, 30 fps, 30 frames and 1.000000 s.
Three separately rendered snapshots sampled the beginning, middle and end of
the 450-frame PC dataset. R171 inspected existing headers and source; it did
not rerun the renderer, checker or ffprobe.

| Saved frame | Model time | Declared TauRatio | Declared CoreRadius |
|---|---:|---:|---:|
| 1 | 0 | 1 | 0.34 |
| 30 | 0.9666666667 | 1 | 0.34 |
| 225 | 7.466666667 | 0.1018442311 | 0.1812615792 |
| 450 | 14.96666667 | 0.01 | 0.1003803658 |

These radius values are scene coordinates, without an established conversion
to the benchmark's metres. The one-second clip covers initial tracer motion
before the scheduled contraction progresses. It is not a time-compressed
movie of the entire 15-second illustrative sequence.

[make_trajectories.py](make_trajectories.py) prescribes contraction, stretching,
swirl and an oscillatory m=4 perturbation. Its full field is not guaranteed
divergence-free; it also clips/constrains tracer positions near the numerical
bounds. No pressure, momentum equation or actuator-to-fluid response is solved.
The exported core marker follows `0.32 * TauRatio**0.30 + 0.02`, independently
of a core measurement from the velocity. The full dataset's label spans two
decades in TauRatio and approximately 3.39-fold marker-radius reduction.
Those are animation settings, not demonstrated physical scaling.

[fluid.pov](fluid.pov) currently hides the core, actuator, sensor and PIV
overlays by default. The optional [hardware illustration](actuators.inc)
contains three rings of 16 actuator markers and three rings of eight sensor
markers inside a box-shaped [tank](tank.inc). Those rings are not the wall
of the fluid domain. The research benchmark instead uses a cylinder of radius
0.10 m and full height 0.30 m. Geometry, units and actual boundary locations
must be reconciled before the movie can depict a particular engineered system.

A further distinction matters for fidelity to the paper: Section 2 describes
both radial and axial core scales shrinking, with the radial scale shrinking
faster. Material axial stretching/outflow does not mean the region of intense
flow grows in height. Our optional core graphic grows in half-height from
0.55 to 0.715; that is not a quantitative depiction of the paper's axial scale.
[Paper, Section 2](https://cdn.openai.com/pdf/32d9f210-8b73-45e0-91bc-82a30aef8a9a/navier-stokes.pdf)

## Boundary forcing: what is implemented and what remains

For the proposed engineering calculation, imposed actuation must enter at the
actual fluid boundary. The baseline interior model is incompressible
Navier–Stokes with no imposed volumetric actuation:

```text
∂t u + (u·∇)u = -∇p/ρ + ν∇²u,    ∇·u = 0
boundary velocity/traction = physically interpretable actuator commands
```

The current research [configuration](realizability/config.py) uses nominal
water properties, ν=1e-6 m²/s and ρ=1000 kg/m³. Normal side-wall modes represent
balanced recirculation through a porous liner; tangential modes represent
moving wall elements. Endcaps are stationary. Instantaneous zero net volume
flux is built into the ideal normal basis. A fixed porous-wall model is not
automatically a finite-stroke diaphragm model.

We have run boundary-driven **linear Stokes** pilot calculations about rest,
without volume forcing. Manufactured body forces used in solver verification
are separate test fixtures and are not an allowed engineering actuator.
Linear Stokes omits nonlinear transport, so it cannot demonstrate the vortex
spin-up and nonlinear perturbation-stress mechanism central to the larger goal.

No reliable multi-input influence matrix, optimized command history, finite
actuator model, stroke/bandwidth/power feasibility result, nonlinear controlled
contraction or closed-loop controller has been established. Preparing the
initial state and sustaining its subsequent evolution are distinct tasks:
future results must say whether actuation stops, follows a prescribed history
or responds to sensors.

A useful engineering approximation should first match selected interior
observables. Exact reproduction of an arbitrarily volume-forced field is
generally a different problem: where exact matching to an unforced interior
solution is proposed, the target momentum residual must be a pressure gradient.
The [benchmark's residual criterion](BOUNDARY_CONTROL_HANDOFF.md#35-boundary-control-cannot-reproduce-every-forced-target-pointwise)
explains this necessary condition; it does not rule out approximate matching.

## Boundary hardware and optical interior measurements

R185 resolves the earlier ambiguity: cameras at/outside the boundary may
measure tracers throughout the fluid. These are interior-supported optical
measurements from exterior hardware and may inform a future estimator. Wall
pressure and actuator readbacks remain useful. Historical pressure-only tests
retain their operators; their blind direction does not settle optical sensing.
No controller exists yet, and hidden exact CFD state remains unavailable.

The [hardware survey](docs/realizability/BOUNDARY_HARDWARE_FEASIBILITY_R185.md)
compares commercial components with custom recirculating ports, swirl input,
moving walls and volumetric PIV/PTV. It includes optical and viscous scale
estimates, not attained performance. No hardware has been purchased or selected.

There are useful early deductions and implemented checks:

- In the linear rest-Stokes benchmark, axisymmetric pure swirl has no
  first-order pressure signature. Wall pressure alone has a blind direction
  for that state. This does not prove pressure is useless around an established
  vortex, or that all boundary sensing is impossible.
- Eight equally spaced samples on one ring cannot distinguish both independent
  m=4 phases. The movie's marker count therefore is not a validated sensor
  layout. Multiple measurements, locations and physical operators require
  their own rank/noise analysis.
- [sensors.py](realizability/sensors.py) handles relative pressure and correlated
  reference noise; [response.py](realizability/response.py) handles complex
  response normalization and finite-family identifiability. These are analysis
  components, not a completed dynamic observability study.

B3 sensing, noisy/delayed measurements and state estimation have not begun as
a validated flow study. Potential additional boundary measurements, such as
shear/torque, would need explicit hardware and measurement definitions before
selection. They are not assumed available or sufficient.

## The main numerical obstacle, and what we learned from it

B1's Taylor–Hood implementation failed the required strong-divergence
tolerance. B2's divergence-conforming formulation addressed that issue in
recorded cases. A separate [stability study](docs/realizability/B2_RESPONSE_COERCIVITY_RESULT.md)
certified positive homogeneous dissipation at numerical penalty alpha=96 on
the recorded 50/40/30/25 mm meshes. This is stability evidence for those
discretizations, not nonlinear stability or response accuracy.

An [independent accuracy audit](docs/realizability/B2_PHYSICAL_RESPONSE_AUDIT.md)
then found that the 50 mm, alpha=96 tangential response at 0.01 Hz was about
28,963 times the reference amplitude, with about 74.12° phase error. The
reference disk-rotation amplitude is about 6.91e-12 s⁻¹ for a 1e-7 m/s wall
command. Small algebraic residuals and near-zero divergence did not make the
central response accurate. A residual correction barely changed it.

The latest recorded physical attempt is
[R020](docs/realizability/B2_MATCHED_TRACE_COMPATIBILITY_RESULT.md).
Its cell-integrated original-command result still has amplitude ratio
28,963.4968 and phase error 74.1175°. A comparison using a known solution's
boundary trace stopped on pressure/flux compatibility before either
matched-trace solve. Consequently, the discrepancy has not been reliably
allocated among mesh resolution, faceted geometry, boundary data and
measurement integration.

[R033](docs/realizability/B2_COMPATIBLE_TRACE_PREFLIGHT_FOLLOWUP.md) subsequently
passed the repaired toy/observer prerequisites for a proposed higher-order
comparison. It did not run that physical comparison. The numerical gate
remains failed and `campaign_ready=false`; neither the six-input campaign nor
a boundary-only observability study is validated.

This is an unresolved numerical accuracy problem, not proof that the
engineering goal is impossible. Conversely, an attractive animation cannot
resolve it. One mesh's large error does not establish a universal solver error
floor or the attainable physical contraction.

## What “the first few orders of magnitude” must mean

R177 now proposes measured quantities, a finite interval and explicit error
budgets in the [revised benchmark](BOUNDARY_CONTROL_HANDOFF.md#9-target-errors-and-interpretable-outcomes).
They remain proposals for user review, not achieved or finally approved limits. The
paper motivates a radial scale proportional to the square root of remaining
similarity time. Using that relation as a finite-range target gives:

| Chosen range | Corresponding radial contraction, if the scaling holds |
|---|---|
| 100-fold decrease in similarity time (2 decades) | 10-fold reduction in radius |
| 1,000-fold decrease in similarity time (3 decades) | About 31.6-fold reduction in radius |
| 100-fold reduction in radius (2 radius decades) | 10,000-fold decrease in similarity time (4 decades) |

These are algebraic translations of a proposed scaling, not achieved results.
The implemented reference's 10 mm → 3 mm trajectory is a modest first target;
10 mm → 1 mm is a larger candidate. Neither has been generated by validated
boundary control here. The animation's TauRatio is not a measurement of the
remaining time of a solved physical evolution.

For an engineering claim, report achieved core size, swirl, strain, relevant
mode amplitudes and stress transport, with mesh/time/measurement uncertainty
and actuator/sensor limits over that interval. A nonzero perturbation
correlation alone does not establish the required momentum transfer: its
spatial transport and the momentum-balance residual must also be assessed.
Finite failure at a smaller scale would be useful evidence about the attainable
range.

## What remains between today's preview and the intended simulation

1. Review the R177 finite-target proposal and its remaining user-level choices;
   its units, observables and tolerances are explicit. Add an R185 optical
   measurement case while retaining the original pressure-only comparison.
   Keep target, validation truth, sensors and estimates distinct.
2. Obtain an accurate small boundary-response benchmark; resolve the current
   B2 comparison before trusting a campaign built on it. Preserve independent
   reference checks and practical execution limits.
3. Establish boundary influence and identifiability using permitted sensors at an explicitly
   stated operating point, then test finite-amplitude preparation and nonlinear
   evolution with physically limited actuators.
4. Quantify the achieved scale range and the need for continued driving;
   evaluate estimation/control with the allowed noisy, delayed measurements.
5. Export the accepted finite history to the separate renderer: geometry and
   SI units, physical timestamps, fields/tracers, measured core/strain/swirl
   histories, commands, sensor outputs, estimates and numerical uncertainty.

This sequence is a research path, not a completion percentage or a prediction
that all stages will succeed. Bench validation would be needed before claiming
that a real apparatus performs as simulated; building one is not a prerequisite
for producing an honestly labeled engineering simulation.

## Timed boundary forcing: the wave-focusing analogy

R174 describes a circular pool whose surrounding actuators produce a tall
central water column by coordinating different frequencies. A strong match
is Edinburgh's FloWave spike-wave experiment, though the exact demonstration
the user saw is not identified. Its researchers report central crests up to
6 m and explain the process as dispersive wave focusing followed by trough
collapse and jet formation. The facility has 168 perimeter wavemakers.
[Experimental paper](https://doi.org/10.1017/jfm.2021.1023),
[facility description](https://flowave.eng.ed.ac.uk/how-it-works).

The [commissioning paper](https://www.pure.ed.ac.uk/ws/files/14949375/Oceans_Flowave_final.pdf)
explicitly describes waves of decreasing frequency timed to reach the centre
together. Frequency-dependent travel and phase are coordinated so contributions
meet at a selected place and time. This provides an example of boundary actuation
creating a concentrated interior event. It motivates a command-history study
here; it does not show that the required vortex trajectory is reachable.
R175 acknowledges that our situation is harder; feasibility remains open.

For our benchmark, the relevant question is whether a sequence of normal and
tangential commands can prepare the desired state and produce a useful finite
interval of contraction. Testing one frequency or a static input/output rank
cannot settle that question. In a linear approximation about a steady base,
the appropriate object is a causal response to each input over time:

```text
change in feature i at time t
  = sum over actuators j of integral_0^t K_ij(t-s) command_j(s) ds
```

Here K is a measured/computed impulse-response kernel, not an assumed wave
travel time; the formula assumes zero initial perturbation. A complete,
validated complex frequency response can represent the same linear dynamics.
Our single-frequency accuracy pilot is only an early verification step.
Nonlinear finite-amplitude preparation would need a subsequent model/check.

The analogy has limits: FloWave uses a deforming free surface and gravity-wave
propagation. Our current closed-cylinder Stokes benchmark has neither that
surface nor that propagation mechanism; its vorticity transport about rest
is diffusive. No free-surface solver or new actuation mechanism is selected.
A transient peak also differs from tracking a contracting, swirling state
through a specified range of scales. Phase coordination can combine available
responses, but cannot create a missing control direction or remove physical
actuator limits. The admissible preparation time and robustness to timing
errors must be reported.

Finally, concentrating a known input is separate from reconstructing an
unknown interior state. The FloWave study used wave gauges and optical surface
measurements; it does not establish an estimator for our target and geometry.
The proposed benchmark should distinguish precomputed open-loop preparation
from any later boundary-measurement feedback and evaluate each on its own terms.

## If the boundary-only goal cannot be achieved, what would explain why?

We do not currently have a general impossibility result. A useful negative
conclusion must name the target, allowed controls and measurements, initial
state, time interval, accuracy/noise tolerance and hardware limits. It should
identify the limiting mechanism and the largest useful range still supported.

| Possible obstacle | Evidence that would justify a clear, scoped conclusion | What that conclusion would not establish |
|---|---|---|
| Exact target needs an interior force | A nonzero curl of the target momentum residual in a region where exact unforced matching is required. | It does not exclude an engineering approximation of selected observables. |
| Chosen boundary actuators cannot produce a required change | A verified response map with an inaccessible target direction, or a lower bound on tracking error under specified amplitude/bandwidth limits. | Failure of six linear modes about rest does not exclude other boundary layouts, operating points or nonlinear preparation. |
| Allowed sensors cannot distinguish necessary states | Two admissible states give identical boundary signals but different target observables or require different corrective actions; with noise, their signal difference stays below the measurement uncertainty. | It rules out the stated inference/feedback task, not automatically a prescribed open-loop flow or every possible boundary sensor. |
| Hardware becomes inadequate as the core shrinks | Converged calculations show that required speed, stroke, force, power or bandwidth exceeds declared limits, or sensor resolution/noise prevents the requested accuracy. | This is a limit of the specified apparatus and scale range, not a theorem about every boundary-controlled fluid. |
| Numerical results cannot resolve the answer | Reference, mesh/time refinement or measurement-error checks fail. This describes the present B2 obstacle. | An inconclusive calculation is neither engineering success nor evidence of physical impossibility. |

For a linear response study, an inaccessible direction can be exhibited as an
output combination that all allowed inputs leave unchanged. For sensing, the
corresponding witness is a state change invisible to every allowed measurement.
These concrete witnesses are more informative than reporting a bad condition
number alone. Small nonzero responses must be compared with numerical error,
input limits and sensor noise before interpreting them as practical barriers.

The pressure-blind pure-swirl direction already supplies a model-specific
example of the sensing issue. The large B2 reference discrepancy supplies an
example of numerical uncertainty. Neither currently establishes that the
user's finite-range boundary-only engineering approximation is impossible.

## Next task and execution status

For the current water investigation see the [review boundary and next task](SESSION_HANDOFF.md#next-task). The chronology below records earlier proposals and results.

R177 completed the [benchmark revision](BOUNDARY_CONTROL_HANDOFF.md). It proposes
300 s preparation from rest and 100 s tracking of the existing 10 mm → 3 mm
reference, six replayable command histories, strict wall-pressure/actuator
measurements, and explicit whole-history and uncertainty criteria. It separates
actuation limits, sensor-blind states, command-budget failures and numerical
inconclusiveness. The proposed range is 0.523 radius decades / 1.046
radius-squared decades, not the longer-term “few orders” goal achieved.

R178 clarified that the paper constructs a force, while boundary commands must
be chosen through the fluid's boundary-to-interior response. Fourier modes
help represent spatial patterns and temporal signals; a force spectrum alone
does not prescribe wall actuation. The Gaussian target is still a surrogate.

R180 completes the [worked modal review](BOUNDARY_CONTROL_HANDOFF.md#73-worked-symbolic-example-wall-patterns-timing-and-interior-response):
unknown strain/swirl response kernels, harmonic gain/phase compensation, common-
time pulse columns, command limits and separate pressure blindness. It also
specifies the missing finite paper-target inputs and explains why the four
averaged m=4 features do not determine stress transport. No response gain or
paper witness was evaluated; all benchmark assumptions remain proposals.

R181 adds the [finite annular balance and offline diagnostic](BOUNDARY_CONTROL_HANDOFF.md#75-finite-annular-angular-momentum-balance).
Storage, mean advection, radial/axial perturbation flux, viscous transport and
volume torque are explicit with all four faces and signs. An incompressible
counterexample keeps all five midplane annulus observables unchanged while
changing mean momentum transfer. The diagnostic compares closure with and
without independently measured stresses, then separately compares against a
finite target with uncertainty. Interior CFD/PIV remains validation truth.
No paper-specific mechanism verdict is possible yet: target mean/corrections,
derivative error, axial comparison interval and angular-impulse budgets are
missing. No new numerical result or sensing permission is claimed.

R182 derives the [Gaussian deficit and whole-support compatibility](BOUNDARY_CONTROL_HANDOFF.md#78-gaussian-reference-deficit-and-whole-support-compatibility).
The central plateau satisfies the swirl balance without a perturbation
contribution. Across the full fixed support, however, total reference angular
momentum increases while its enclosing mean flux and viscous torque vanish.
Compact internal perturbation stresses cannot supply that increase. This
rules out the specified exact whole-mean match without external transfer or
torque; it does not rule out central tracking with a different surrounding
flow. No paper-specific or general boundary-control impossibility is claimed.
R183 supplied SymPy; R184 permits useful dependency changes. All 21 exact
[symbolic checks](docs/realizability/evidence/r182/README.md) pass, with optional
pinned dependencies and a retained reproduction script.

R185 supplied the hardware/optical survey and placed physical fidelity before
further movies. R191 completed the [similarity contract and first-test design](docs/realizability/ESSENTIAL_SIMILARITY_CONTRACT_R191.md),
including checked central side/endcap and surrounding-fluid accounting. The
historical next analysis assessed inward transport versus wall diffusion after
R192 quantified the operating point; R193 subsequently completed that screen.
For the current [next task](SESSION_HANDOFF.md#next-task), R271 recommends
**GPT-6 Astra / high / PC-WSL daisy** for the source-only n=4 comparison design.
Resolve the larger evidence format and resource justification before implementation or admission.
Stop before FEM imports/execution, tank/controller
implementation, procurement or physical work.
R021 launch integration stays deferred; its accuracy diagnostic,
completed R033 prerequisites and R070 repairs remain relevant. B2 is still
failed and q64/q96 unused. No completed toy work should be restarted.

The proposed evidence thresholds need calibration at an operating point.
Unresolved choices remain achievable radius/time balance, engineering
preparation/command budgets, boundary-to-core gains and measured hardware/noise
limits. Optical measurements are now allowed. None of this changes the B2
accuracy diagnostic or establishes a validated optical estimator.
The rendering repair/preview is complete in `6deb9d0`; R170–R176's assessment
was delivered in `22cf3d7`. R177 was delivered in `72065c6`; R178–R179 in
`8aa9245`; R180 in `382e7f2`; R181 in `262c3e3`, verified in fetched upstream
at R182 start. No preview retry or Mac work is required.

The [R103/R104 practical supervision policy](docs/realizability/B2_MONITOR_PRACTICAL_SUPERVISION_POLICY.md)
retains limits, cleanup and honest incomplete-result reporting while removing
recursive infrastructure certification. Optional cross-platform benchmarks
and general monitor features must not displace the named scientific task.
Physical execution still requires its applicable numerical and practical
safeguards; this report grants no attempt and changes no acceptance thresholds.

## What the resource budgets mean

The retained 180 s / 1536 MiB physical allowance is an execution limit, not an
accuracy target or the hardware's total capability. R033's separate completed
prerequisite allowance was 600 s / 1536 MiB. Neither grants a new run.
Capacity must be assessed at any future authorized launch; old free-memory
snapshots are not current measurements. The q64/q96 physical comparison
remains unrun. Detailed historical environment, monitor and resource records
remain linked from the [handoff](SESSION_HANDOFF.md) and
[practical supervision policy](docs/realizability/B2_MONITOR_PRACTICAL_SUPERVISION_POLICY.md).

## Evidence and checks for this update

The latest result is the [R185 survey](docs/realizability/BOUNDARY_HARDWARE_FEASIBILITY_R185.md),
with manufacturer sources and explicit illustrative arithmetic. No new CFD,
rendering or physical test ran. R182–R184 delivery is present at local HEAD and
the locally recorded upstream tip `ad11d02`; no fresh network synchronization
was performed during R185. R189 subsequently fetched and confirmed equal
starting tips at ad11d02, and authorizes publication of these documentation
updates; actual delivery is recorded in Git history and the final response. The earlier [R182 evidence](docs/realizability/evidence/r182/README.md)
contains the exact checker, 21 passing identities and reproduction instructions.
It checks cutoff terms and whole-support cancellations; it does not calculate
an achieved contraction, actuator command, response gain or paper witness.
Manual review covers units, signs, axis limits and the scope of the obstruction.
Documentation checks cover local links/anchors, unchanged scientific baselines,
append-only logs and whitespace; final counts are recorded in the request log.

The earlier results and checks remain in [REQUEST_LOG.md](REQUEST_LOG.md) and
[WORK_SESSIONS.md](WORK_SESSIONS.md): R169 preview, R171–R176 goal assessment,
R177 benchmark, R180 modal review and R181 annular diagnostic. Those historical
numerical/rendering checks were not rerun for this update. R181 completion is
published in `262c3e3`; the old pending-delivery wording has been corrected.
R182–R184 completion and actual delivery are recorded in the logs and final
response/Git history. PC retains ownership.

R185 ran source review, dimensional arithmetic and documentation checks only.
No reference/PDE evaluation, FEM/JIT, hardware implementation, trajectory,
renderer, encoding or physical experiment ran. R183's temporary SymPy setup
and R184's optional dependency declaration are unchanged; no new package added.
