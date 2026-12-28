# Which counts will work before the offset is read?

**Scientific R427 · Request R428 · 28 December 2026**

**If the reading can have any positive error, choose counts using
the independent bound alone.** On each of the ten modeled 9 mm maps
and across all ten, that gives exactly the fewest counts that work
for every possible reading. This holds for the 0.8 µm grid here.
An exact reading can change the choice. So can a reliable sign.

For example, suppose the center shift is between **−0.35 and
−0.25 µm** and the true offset has magnitude at most **0.25 µm**.
Use positions and both signed circulation changes. An exact offset
makes four counts sufficient. Allow **any** positive error and
the same three Narrow comparisons can still match with all four
counts saved. A reading of zero suffices.

A particular reading may still help. With the center shift between
−0.001 and +0.001 µm, a [reading of +0.300 ± 0.099 µm](RING_LAG_ARC.md#the-whole-range-matters)
allows separation with two counts. Beforehand, even if that error
radius were made much smaller, a reading near zero could defeat
all four. A guarantee for every reading must cover that possibility.

## What has to agree?

On one map, draw the two rings twice. Each drawing estimates how
much the partner slows the initial spreading. An accurate pair
puts both estimates within 1% of the modeled slowing. An incompatible
pair cannot put both estimates within 1% of any one slowing, even
with the retained numerical allowances. A **match** means the two
kinds of pair can leave the same saved record.

Save both starting heights and the four signed movements. On the
facing and far sides count grid steps in the 1 µm gaps below and
above a reference center. The four choices save no counts, the
lower facing count, that count and the upper far count, or all
four. When we add both signed changes in circulation, only three
comparisons survive the movement check, one on each Narrow map
with averaging width 0, 0.1875 or 0.5 mm.

Both centers sit at −s from their local zeros. Each explanation
may choose its own s in the same closed interval [a,b]. The
true offset λ is the far vertical grid phase minus the facing
phase. Wrap it to [−0.4, 0.4) µm. The two raw half steps both
give −0.4. A calibration first guarantees **|λ| ≤ ν**. Choose the
counts. Then an instrument reports **ℓ**, within circular distance
**η** of λ. Both explanations must give the same ℓ. They may
use different true offsets, and the reading can lie outside
[−ν,ν]. Both ν and η range from 0 to 0.4 µm.

## A reading of zero

![For the three Narrow comparisons at center shifts from −0.35 to −0.25 µm, four counts separate through a true offset bound of 0.25 with an exact reading and 0.20 with an exact sign. Any positive error leaves a match at every positive bound. Two offsets of opposite signs can both report zero. In the positions example, the match count jumps from 46 to 56 while 30 remain disjoint.](r427/lag_plan.png)

In panels A and B take **s = −0.30 µm** and **ν = 0.25 µm**.
The entries below are vertical grid phases and offsets in µm.

| Explanation | Facing phase | Far phase | True offset | Reading |
|---|---:|---:|---:|---:|
| Incompatible | 0.19975 | 0.20025 | +0.0005 | 0 |
| Accurate | 0.40025 | 0.39975 | −0.0005 | 0 |

Both explanations use horizontal phase zero. Both give starting
heights **(−1, 0)**, movements **(0, 2, 0, −2)** and counts
**(1, 1, 1, 1)** in grid steps. Both signed changes can also
agree. A radius of 0.001 µm covers both offsets. Moving the phases
closer to 0.2 and 0.4 from the indicated sides makes the two
offsets [arbitrarily close to zero](r427/REPLAY.md#worked-narrow-records)
while preserving the record.

Knowing the exact sign would rule out these particular phases.
Two other offsets, **−0.10 and −0.23 µm**, still give a match
with the same negative sign. Tighten ν to 0.20 µm and four counts
with the exact sign suffice. Inferring a sign from a reading whose
error range crosses zero would lose that guarantee.

| Center shift interval (µm) | Bound ν (µm) | Exact value | Exact sign | Any η > 0 | Bound alone |
|---|---:|---:|---:|---:|---:|
| [−0.35, −0.25] | 0.20 | 4 | 4 | Fail | Fail |
| [−0.35, −0.25] | 0.25 | 4 | Fail | Fail | Fail |
| [−0.35, −0.25] | 0.251 | Fail | Fail | Fail | Fail |
| [−0.001, +0.001] | 0.20 | 2 | 2 | Fail | Fail |
| [−0.001, +0.001] | 0.25 | Fail | Fail | Fail | Fail |

These are the fewest counts across all ten maps with circulation.
Positions alone with known horizontal alignment give the same
entries here. With hidden alignment, positions alone fail in
every row. At ν = 0, no counts are needed in any of these cases.
At η = 0 use the exact value column.

## Choosing counts across all ten maps

For **ν > 0 and η > 0**, read down the relevant column. Take the
first row where the whole of [a,b] fits inside **one** listed
interval, in µm. A single value requires a fixed shift. Endpoints
are included. If no row works, even four counts allow a match.

| Counts to save | Positions alone | Positions and both signed changes |
|---|---|---|
| None | 0 | [0, 0.2] |
| Lower facing | [−0.2, 0] | [−0.2, 0] |
| Add upper far | [0, 0.2] | No additional interval |
| All four | −0.4 or +0.4 | −0.4 or [0.2, 0.4] |

Either horizontal alignment gives these minima. For example,
[−0.001, 0] needs one count. Extending it even slightly past
zero defeats all four. The [exact rules](r427/REPLAY.md#the-least-number-of-counts)
also give the changes for a perfect reading or sign. For a single
map or drawing order use the [reader](r427/REPLAY.md#reader).

## Which matches can a positive error still remove?

Panel C shows the exception for individual comparisons. Use
positions alone, hidden horizontal alignment, **s = +0.35 µm**,
**ν = 0.20 µm** and no counts. In one drawing order, a match
requires two offsets more than 0.15 µm apart. The same reading
can fit both precisely when **η > 0.075 µm**. Equality still
separates that order. The reflected case occurs at s = −0.35 µm
for a different order.

The number of matching comparisons rises from **46 to 56** as
η increases past 0.075 µm. At most **30** can use disjoint
records on either side of the threshold. Each of the ten extra
matches reuses an accurate pair that already matches another
incompatible pair on its own map. With known horizontal alignment
the numbers rise from 26 to 36 and the maximum stays at 10.
The [replacement list](r427/replacements.csv) shows exactly which
pairs can be exchanged. That is why the reading can change the
number of matches while leaving the minimum and the maximum
disjoint count unchanged.

Each comparison needs its own common reading. The counts above
describe which comparisons can match somewhere. They do not
require all matches to occur at one ℓ. The separate test keeping
the identified original first has no surviving movement match.
On a map with no eligible signed link, the reader reports that
absence separately.

## What is hardest to do in water?

**Producing the flow.** Can repeated launches reproduce the gap,
tilt, circulation and core profiles at the same age? At a 9 mm
gap the area can still grow while the partner slows its growth.
The reference counts cannot establish that the launches agree.

**Measuring it.** Before deciding what to save, check known
displacements through the filled tank. Establish a bound on the
true offset separately from the possible error of a later reading.
Test displacements just to each side of zero and across the wrap.
Save raw positions and both endpoints of each calibration range.
Check drift, horizontal alignment and independent redrawing
separately. In this model, establishing which side of zero a
quantity lies on can matter more than making a symmetric error
range very small.

These are limits on the modeled records. Calibration repeatability,
optics, tracer motion, noise, real contours, shared errors, timing
and signal duration remain open. No probability, equipment
tolerance or demonstrated experimental precision follows.

[Plan](r427/PLAN.md) · [Proof, tables and reader](r427/REPLAY.md) · [Checks](r427/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
