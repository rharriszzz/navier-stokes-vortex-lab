# Would a second view protect the outward flow estimate?

**Scientific R440 · Request R463 · 2 January 2027 UTC**

**At the smaller of two assumed slopes, yes, if each quarter-square
average is known closely enough. At the larger slope, even perfect
agreement on all 880 quarters leaves the question open.** These are
conditions on two possible velocity fields at one modeled instant.
We have no tank measurement of either slope or accuracy.

Take the [same 9 mm gap](RING_SQUARE_FLUX.md). Suppose the two fields
give identical vector averages on all 220 squares, each 0.500 mm wide.
Now consider a second, independently checked view of the same plane
at the same instant. It splits each original square into four aligned
0.250 mm squares.

* **L** limits how quickly the velocity **difference** can vary
  across the plane. At 0.001 s⁻¹ it can change by at most 0.25 µm/s
  over 0.250 mm. At 0.009 s⁻¹ the allowance is 2.25 µm/s.
* **η** limits the magnitude of the difference of the two vector
  averages in **each quarter**, in µm/s here. All four differences
  in one square must sum to zero. Zero η means identical averages
  throughout the second view. The velocities inside a quarter can
  still differ.

The original numerical test has **0.05817 percentage points** left
in its more sensitive direction. The table gives bounds for all
allowed differences, with numerical allowances included.

| Assumed L | Without the second view | Exact quarter averages | What the second view settles |
|---|---:|---:|---|
| 0.001 s⁻¹ | ≤ 0.074882 points | ≤ 0.037288 points | Both margins are protected for η up to **0.0814896 µm/s**. Above the cutoff the test is inconclusive. |
| 0.009 s⁻¹ | ≤ 0.673936 points | ≤ 0.335589 points | The smaller margin remains unresolved at η = 0. For η ≥ **0.470517 µm/s** a smooth example can use it up. |

The [strict cutoff](r440/cutoffs.csv) at 0.001 s⁻¹ is between
**0.081489606311 and 0.081489606823 µm/s**. Equality with the
available room fails the strict test. This locates the limit of one
sufficient bound. A larger bound alone cannot show that any field
actually reaches the limit.

![On the facing outline the tighter square changes with location. In one enlarged square four nonzero mean vectors cancel for a 0.500 mm wave. Each mean is zero for a 0.250 mm wave. The charts show the protective cutoff at the smaller slope and how a reduced wave reaches the margin at the larger slope.](r440/fine_view.png)

On the left the thick teal segments use quarters and the thin navy
segments use the original squares. Here t is η divided by (44/45)L,
expressed as a length. For instance t = 0.12 mm corresponds to
η ≈ 0.11733 µm/s at the smaller slope. The two enlarged views show
the red square. Blue arrows show relative velocities within each
panel, with the dark outline crossing them. The charts below answer
different questions. The left bounds every allowed difference.
The right shows what one particular wave can achieve.

## Excluding a wave and protecting the estimate

The [original wave](r439/REPLAY.md#a-wave-across-both-patches)
repeats once across every original square. Its mean is zero there,
even if the square is shifted within the repeating region. Each
quarter now spans just half a period. Its two components generally
have nonzero means.

At **L = 0.009 s⁻¹** the largest quarter mean of the full example
is about **0.49583938 µm/s**. A tighter bound excludes this amplitude.
The maximum occurs on the far patch. A reduced version can still
reach the smaller margin down to about **0.47051649 µm/s**.
For instance at **0.48 µm/s** the full wave is excluded and a
smaller one can still account for more than **0.05934 points**.
At the exact required mean the wave is allowed. See the
[component checks](r440/means.csv) and [amplitude limits](r440/contacts.csv).

We also checked one wave with a full period in **every quarter**.
Both components average to zero even at η = 0. Its outward flow
reverses sign for the same sign of amplitude. Reversing the amplitude
uses only about **0.00635 points** of the smaller margin at the
larger slope. With all the numerical allowances we can exhibit
at least 0.00633 points and bound all differences by 0.33559 points.
The available 0.05817 points lie between them. Resolving that gap
would require a stronger bound or a larger admissible example.

## What changes and what stays fixed

In the [release model](RING_SENSITIVITY.md), the facing area starts
growing at 8.780 mm²/s in isolation and 0.499 mm²/s in the pair.
The partner slows spreading by **8.281 mm²/s**. The area still grows.
The original 1% target concerns the slowing.

We keep the Lower placement, the original two velocity components,
the reconstruction, and the facing and far outlines on the left
ring. Each encloses half the original circulation in its own positive
sense. The [estimate](r439/reference.csv) retains its signed discrepancy
of −0.934478%. The second view limits what can be hidden inside the
original squares. It supplies no replacement velocity or new estimate.

Call the change in true outward flow across the facing outline
minus that across the far outline **J**, in mm²/s. At each point
we use whichever square gives the smaller bound on the hidden speed,
including η only for the quarter. Integrate on both outlines and
allow the two errors to add. With exact quarters, |J| is at most
**0.002887 mm²/s** at the smaller slope or **0.025983 mm²/s** at
the larger one.

The original calibration and paired minus isolated rate give
a negative reference scale of about −12.91464 points per mm²/s.
A **positive J** spends the smaller margin. A **negative J** spends
the larger one, 1.92713 points, which is protected at both slopes
even without a second view. **Zero J** keeps both margins. Another
field could change the actual paired effect. This comparison tests
the two fixed line integrals at the original reference scale.

## What is hardest to do in water?

**Producing the flow.** Can repeated launches of the detached pair
and single ring match tilt, circulation, core profiles and wake at
the same age, and the gap for the pair? A sharper view cannot correct
a mismatch in the releases. Preserve the [launch and detachment
records](RING_PREPARATION.md#from-a-nozzle-setting-to-a-measured-release).

**Knowing what happened.** Could we independently bound both
components within each square through the **filled tank**? We would
need the actual spatial averaging, depth, registration, orientation,
time alignment, reference positions and shared errors of both views.
Four smaller pixels alone do not establish four uniform averages.
If each possible mean is known only within a vector error ε of one
reading, two such means can differ by 2ε. A componentwise error has
to be converted to a vector error first. The slope needs independent
evidence too. Preserve the two original outlines and record whether
each still closes.

These are mathematical snapshots. They establish no tank resolution,
moving-contour rate, pump setting, launch repeatability or sustained
contraction.

[Proof and checks](r440/REPLAY.md) · [Try a bound](r440/REPLAY.md#reader)
· [Full comparisons](r440/comparison.csv) · [Both signs and zero](r440/examples.csv)
· [What a map misses](WHAT_A_MAP_MISSES.md)
