# Two hours on the velocity grid

**Request R392 · 23 December 2026 on daisy** · [Final comparison](../RING_MEAN_TRANSFER.md) · [Next task](../../../SESSION_HANDOFF.md#next-task)

The run started at 02:29:03 UTC on 24 December with a target of 04:29:03 UTC. It used one active request, a published start at `3046aeb`, twelve intermediate checkpoints and a final delivery on the research branch. The work continued through context compaction with the original clock and the same scientific limits.

The most important change came from the [one failure in the combined calculation](../RING_WINDOWS.md). The grid and the averaging each worked when tested separately. Together they exceeded the 1% target at 7 mm. [Using the actual width in the reconstruction](../RING_RECONSTRUCT.md) corrected the same reading. The final result covers nine specified modeled releases with known outlines and exact square means.

## Evidence and local time

The two time columns give **seconds of wall time for the numerical command alone** on the original archived calculation and on a fresh run in a separate directory. The file count covers the CSV tables, JSON controls and figure compared byte for byte in each study. The replay links include the commands, tests and input checks. The report links contain the findings and their limits.

| Study | Commit | What it settled | Original (s) | Replay (s) | Files | Method |
|---|---|---|---:|---:|---:|---|
| [R354](../RING_GRID.md) | `11973c6` | Bilinear interpolation missed three cases. One remained unresolved. | 20.19 | 19.20 | 6 | [Replay](../r354/REPLAY.md) |
| [R355](../RING_CUBIC.md) | `923e5f5` | All 36 cubic comparisons passed at the same placements. | 21.70 | 21.34 | 8 | [Replay](../r355/REPLAY.md) |
| [R356](../RING_PHASE.md) | `5494973` | All 192 point placements passed, including 180 new ones. | 39.68 | 38.87 | 6 | [Replay](../r356/REPLAY.md) |
| [R357](../RING_MIXED.md) | `b361daf` | Bounded the interaction of horizontal and vertical translations. | 105.26 | 101.16 | 11 | [Replay](../r357/REPLAY.md) |
| [R358](../RING_OFFSETS.md) | `470ec10` | Enclosed every translation on the three gaps for point readings. | 35.02 | 34.21 | 11 | [Replay](../r358/REPLAY.md) |
| [R359](../RING_TRANSFER.md) | `b490081` | Verified the point result on the other six releases. | 174.72 | 176.73 | 19 | [Replay](../r359/REPLAY.md) |
| [R360](../RING_AVERAGE.md) | `3febda3` | Isolated square averaging. All nine finite-width cases passed. | 28.31 | 26.94 | 8 | [Replay](../r360/REPLAY.md) |
| [R361](../RING_WINDOWS.md) | `6e67a96` | Combining grid and square effects gave one resolved miss. | 52.90 | 52.12 | 11 | [Replay](../r361/REPLAY.md) |
| [R362](../RING_RECONSTRUCT.md) | `0df0a22` | Fitting the averages recovered the missed reading. | 52.93 | 52.30 | 11 | [Replay](../r362/REPLAY.md) |
| [R363](../RING_MEAN_BOUND.md) | `610262a` | Bounded the remaining interaction across widths and positions. | 61.71 | 60.72 | 12 | [Replay](../r363/REPLAY.md) |
| [R364](../RING_MEAN_RANGE.md) | `4cafc2a` | Enclosed every common square width and every translation. | 50.69 | 47.40 | 12 | [Replay](../r364/REPLAY.md) |
| [R365](../RING_MEAN_DIRECT.md) | `e51133c` | Verified twelve predictions by direct physical quadrature. | 42.48 | 42.57 | 13 | [Replay](../r365/REPLAY.md) |
| [R366](../RING_MEAN_TRANSFER.md) | Final | Verified the six remaining single changes with finite squares. | 223.30 | 227.48 | 26 | [Replay](../r366/REPLAY.md) |
| **Total** | | | **908.89** | **901.04** | **154** | |

Together these commands accumulated **30.2 minutes**. The thirteen replay measurements used 900.40 CPU seconds over 901.04 wall seconds. They kept roughly one CPU core busy while running, as intended by the thread limit. The largest replay measurement used 425,096 KiB of resident memory. This comparison excludes exploratory runs, tests, rendering, input checks and publication. Analysis and writing also overlapped local calculations. Subtracting this sum from two hours cannot measure remote model time.

The [R357 outer timing command](../r357/resources.txt) returned 143. Its original bounded numerical command completed successfully and recorded the time used above. The original script reached the end of both test suites. All eleven regenerated files matched independently. Only the total time for that first full replay is missing. To check the entire procedure again, a second run of the published R357 script in fresh scratch finished with exit status zero in 110.29 s. Its numerical part took 101.75 s. Both suites passed and all eleven files matched. This extra verification is excluded from the table.

The persistent session made progress across many task boundaries without another prompt. This trial did not compare reasoning levels or measure how much a new chat would change throughput. A fair comparison would give each approach the same starting evidence and time allowance on matched independent tasks. Score completed checks and reproducible results per hour, count mistakes that required correction and record time waiting for a human separately.

## Quick check from the repository root

This read-only check uses Python's standard library. It verifies the recorded inputs and result hashes, lists decisions including earlier failures, compares the two methods on the same 7 mm readings and finds the narrowest remaining margin. Controls with zero reading width account for three extra rows in R360 and twelve each in R361 and R362. The two interaction studies R357 and R363 contribute bounds, so their separate reports cover the intermediate decisions.

```python
from collections import Counter
from pathlib import Path
import csv
import hashlib
import re

base = Path("docs/physics-first")
checks = 0
for n in range(339, 367):
    folder = base / f"r{n}"
    for name in ("inputs.sha256", "resources.txt"):
        for line in (folder / name).read_text().splitlines():
            if not re.match(r"^[0-9a-f]{64}  ", line):
                continue
            digest, path = line.split("  ", 1)
            if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
                raise ValueError(f"R{n} changed input or result {path}")
            checks += 1
print("Verified SHA-256 entries", checks)

def table(n):
    with (base / f"r{n}/comparison.csv").open() as stream:
        return list(csv.DictReader(stream))

for n in (354, 355, 356, 358, 359, 360, 361, 362, 364, 365, 366):
    rows = table(n)
    print(n, dict(Counter(row["decision"] for row in rows)))
    for row in rows:
        if row["decision"] not in ("pass", "sufficient"):
            print("  Inspect", row["release"], row.get("h_mm"), row.get("width_mm"),
                  row.get("phase_x"), row.get("phase_z"), row["decision"])

def miss(n):
    return next(r for r in table(n) if r["release"] == "gap_low" and
                tuple(float(r[k]) for k in ("h_mm", "width_mm", "phase_x", "phase_z"))
                == (0.5, 0.5, 0.0, 0.5))

for n in (361, 362):
    row = miss(n)
    print(n, "7 mm, same readings", row["low_pct"], row["high_pct"], row["decision"])
rows = table(366)
tight = min(rows, key=lambda r: float(r["low_margin"]))
print("Smallest remaining margin in points", tight["release"], tight["low_margin"])
```

For full numerical verification use the replay links above. The quick check can catch changed evidence but cannot independently establish the scientific model.
