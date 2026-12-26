#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r390
study=flight
earlier=(retrace agreement secant)
archive_entries=5887
input_count=393
result_count=18
before=972
after=1000

run_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
    rebuild r389 secant 11
    rebuild r390 flight 7
}

source docs/physics-first/r387/phases.sh
