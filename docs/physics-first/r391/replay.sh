#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r391
study=parity
earlier=(retrace agreement secant flight)
archive_entries=6298
input_count=412
result_count=19
before=1000
after=1026

run_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
    rebuild r389 secant 11
    rebuild r390 flight 7
    rebuild r391 parity 9
}

source docs/physics-first/r387/phases.sh
