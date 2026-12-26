#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r389
study=secant
earlier=(retrace agreement)
archive_entries=5496
input_count=367
result_count=24
before=941
after=972

run_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
    rebuild r389 secant 11
}

source docs/physics-first/r387/phases.sh
