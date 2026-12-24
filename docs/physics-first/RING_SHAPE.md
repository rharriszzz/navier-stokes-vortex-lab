# A single ring flattens within half a millisecond

**Scientific R348 · Request R376 · 23 December 2026**

By **0.5 ms**, the first saved time after release, the isolated ring’s cross section had narrowed along one axis and widened along the other. At 20 ms the section enclosing half its original circulation was **4.16% narrower** in one direction and **5.70% wider** in the other. Its area grew **1.30%**.

A flat core alone tells us little about the influence of a second ring. To measure the partner’s effect we need a single ring of the same age and the same definition of the core.

![The marked water and fixed-circulation section both widen along the long axis and narrow along the short one. Their areas grow. The long axis of the fixed section turns clockwise by 29 degrees in the first half millisecond and 73 degrees over 20 milliseconds.](r348/shape.png)

## Two outlines that start together

Mark the water inside a contour enclosing half the starting circulation, or 1,800 mm²/s. The **marked** outline follows that water. The **fixed-circulation** outline changes to keep enclosing 1,800 mm²/s. It [takes in other water](RING_OVERLAP.md) as the marked region [loses circulation](RING_MATERIAL.md).

Give every square millimetre inside an outline equal weight. Find its center and the two perpendicular directions of least and greatest spread. The [equivalent ellipse](RING_WIDTH.md#what-the-two-widths-measure) has those same spreads. At release its short and long semiaxes measure 1.66513 and 1.66885 mm. Each percentage below compares a quantity with its own starting value. Full widths and semiaxes give identical percentages.

| Time | Outline | Short axis | Long axis | Width product | Measured area | Long axis turn |
|---|---|---:|---:|---:|---:|---:|
| 19 ms | Marked | −3.655% | +4.313% | +0.500% | +0.500% | 76.6° |
| 19.5 ms | Marked | −3.679% | +4.347% | +0.509% | +0.508% | 77.5° |
| 20 ms | Marked | −3.697% | +4.374% | +0.516% | +0.515% | 78.4° |
| 19 ms | Fixed | −4.067% | +5.554% | +1.261% | +1.260% | 71.8° |
| 19.5 ms | Fixed | −4.118% | +5.631% | +1.281% | +1.280% | 72.4° |
| 20 ms | Fixed | −4.165% | +5.703% | +1.301% | +1.300% | 73.0° |

*Angles run clockwise from the starting long axis with the ring traveling up the page. Numerical sensitivity on these samples is below 0.013 percentage points per width, 0.025 for the product, 0.0037 for area and 0.32° for the turn. The tiny differences between product growth and area growth remain unresolved.* [Signed comparisons](r348/series.csv) · [Decisions](r348/controls.json)

Both sections flattened and spread. The fixed contour narrowed by **0.468 percentage points more** along its short axis and widened by **1.329 points more** along its long axis at 20 ms. The uncertainties of these differences are below 0.019 and 0.018 points respectively. The marked outline turned 5.35° farther, with a sensitivity of 0.58°. An outline’s turn describes a direction of spread. Individual water particles move through different angles.

## Why does the short axis shrink so soon?

At the instant of release [both fixed-circulation semiaxes start growing](RING_WIDTH.md#following-circulation-and-following-water), at +0.835 and +0.841 mm/s. The marked rates are indistinguishable from zero. By 0.5 ms both short semiaxes are already about **1.1 micrometres smaller** than at release. The saved times cannot locate the turnaround of the fixed short axis.

The starting semiaxes differ by only **3.72 micrometres**. The ring’s own flow quickly changes how radial and forward displacements line up. In the first half millisecond, the long direction turns through 28.9° at fixed circulation and 26.4° in the marked water. A rigid turn would preserve both lengths. Here the spread along those new directions changes too.

We checked this by taking the initial rates of all three entries of the matrix describing the shape. We advanced that matrix linearly for 0.5 ms, then found its two principal directions and lengths again. This short calculation captures the opposing signs.

| Outline | Short change from matrix | Saved short change | Long change from matrix | Saved long change |
|---|---:|---:|---:|---:|
| Marked | −1.149 µm | −1.099 µm | +1.146 µm | +1.113 µm |
| Fixed | −1.115 µm | −1.073 µm | +1.949 µm | +1.907 µm |

*Differences between the two estimates have unresolved signs under the [quarter-signal rule](r291/PROTOCOL.md). The linear estimate omits changes of the matrix rates during the interval.* [First interval](r348/first.csv) · [Early rate check](r348/rates.csv)

## Does the choice of outline matter?

| Starting share | Marked short | Marked long | Fixed short | Fixed long |
|---|---:|---:|---:|---:|
| 25% | −3.277% | +3.542% | −4.484% | +5.386% |
| 50% | −3.697% | +4.374% | −4.165% | +5.703% |
| 75% | −4.034% | +5.032% | −3.850% | +6.084% |

*Changes at 20 ms. Uncertainty below 0.017 percentage points per width.* At 75% the marked short axis actually narrows more than the fixed one. The difference in shortening is 0.184 percentage points, with uncertainty below 0.013 points.

In **all six histories**, the first qualifying set of three outputs was 0.5, 1 and 1.5 ms. Every later saved output also cleared both width tests relative to release. The final three show growth of both area and width product. The [whole-section widths](CONCENTRATION_AND_WATER_STEP.md) weight each point by vorticity and have a different normalization.

These are measurements on [one saved constant-density calculation](RING_EVOLUTION.md). The uncertainty estimates cover how we measured its fields. Solver convergence for these observables, the duration of any paired effect, circulation retained by a whole parent ring and physical preparation remain open.

[Moments and independent checks](r348/moments.csv) · [Uncertainty components](r348/uncertainty.csv) · [Derivation and replay](r348/REPLAY.md) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
