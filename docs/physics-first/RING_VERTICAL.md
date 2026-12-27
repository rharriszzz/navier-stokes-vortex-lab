# How far did the drawing move?

**Scientific R411 · Request R421 · Step 5 · 27 December 2026**

Suppose we keep the direction of each change to the two outlines
of a vortex ring. We have room for one more answer. **Did either
outline move vertically by more than 1.5 µm?**

In these ten modeled images, that answer and the directions tell
the two groups apart whenever the saved marks are **at most ⅔ µm
apart**. It can fail at every spacing strictly between ⅔ and 1 µm.
It works again at exactly 1 µm. This last result depends on the
special positions in the model.

## Why ask about 1.5 µm?

We want to measure how much one ring slows the spreading of the
other. Trace the facing and far sides twice on the **same image**.
Use each tracing to estimate the slowing. In one group both
estimates are accurate to 1% in the model. In the other group the
estimates cannot both be within 1% of any common slowing.

Compare a pair from each group on one map. Save the horizontal
and vertical directions of change on each side, including “still”.
Of 14,925 such comparisons, [66 have identical directions](RING_ARROWS.md).
In every one the incompatible pair has a vertical change of
2 µm on at least one side. The accurate pair has none above 1 µm.
We could tell them apart at the midpoint if we knew the true
distances. What happens when we read the **saved** positions?

![Exact phase regions and three examples on Narrow. The midpoint can miss a large move, count a smaller move as large, or let the far side hide a difference on the facing side.](r411/vertical.png)

## Three ways to miss the difference

In [the Narrow example](r411/REPLAY.md#the-narrow-record), the
facing outline goes from bottom to top in 15 → 23 and from center
to top in 0 → 23. The far outline goes from center to bottom in
both. After each position is saved at its nearest mark, both
facing arrows still point up and both far arrows still point down.

- **A.** Marks 0.7 µm apart, offset zero. The 2 µm move now spans
  only two steps, or 1.4 µm. Neither pair trips the flag.
- **B.** Marks 0.8 µm apart, offset 0.5 µm. The 1 µm facing move
  now spans two steps, or 1.6 µm. Both facing moves trip the flag.
- **C.** The same 0.8 µm spacing, offset 0.3 µm. The two facing
  moves now fall on opposite sides of the cutoff. But the far
  side shows 1.6 µm in both pairs. Keeping a separate answer
  for each side reveals the difference here.

The two signed circulation changes can agree within their
numerical ranges in all three examples. The offsets refer to
where the vertical marks start. Each comparison uses a single
grid for every drawing.

## How often does that leave a match in the tables?

Count each comparison once if **some** grid offset can make the
retained information agree. Keep all four directions. The last
two columns also require agreement of both signed circulation
changes. All lengths are in µm.

| Mark spacing | One answer | Separate | One and circulation | Separate and circulation |
|---|---:|---:|---:|---:|
| Through ⅔ | 0 | 0 | 0 | 0 |
| Above ⅔ and below ¾ | 66 | 66 | 3 | 3 |
| Exactly ¾, strictly above 1.5 | 66 | 66 | 3 | 3 |
| Exactly ¾, include 1.5 | 66 | 36 | 3 | 3 |
| Above ¾ and below 1 | 66 | 36 | 3 | 3 |
| Exactly 1 | 0 | 0 | 0 | 0 |

**No comparison matches at every offset** when directions are
kept. At ¾ µm, two steps are exactly 1.5 µm. Including equality
fixes A's type of failure but allows B and C instead. With
zero offset, marks above ¾ µm put the two outer positions one
step on either side of center. A check confined to that offset
would miss both B and C.

The three matches with circulation are on Narrow, one at each
width. Without the directions, even a correct answer for each
side leaves 4,125 pair comparisons, including 140 with signed
links. **With the original known**, the four directions alone
separate the two groups. Every move starts at center.

## What is hardest to do in water?

**Producing the flow.** I would first compare gap, tilt,
circulation and core profiles at a common age over repeated
launches. An [initial change in core size](RING_SENSITIVITY.md)
can change whether the core shrinks at all. This calculation
held each release fixed.

**Measuring the slowing.** A known 1 µm displacement on one
side of center can span twice as many marks as the same distance
on the other side. I would check both sides through the same
recording process, keep the actual coordinates and track a
fixed reference for drift. Then compare independent drawings
on the same image. A check at one grid alignment can hide a
problem.

This result uses five positions per outline, a fixed grid,
no registration change and no added velocity errors. It gives
no equipment tolerance or experimental probability. Other
pairs remain outside the comparison. Common errors, real
outline changes, calibration, optics, noise, sampling, timing
and tracer motion remain open.

[Exact offsets, counts and reader](r411/REPLAY.md) · [All 66 comparisons](r411/residuals.csv) · [Worked examples](r411/narrow.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
