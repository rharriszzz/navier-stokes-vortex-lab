#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r392
study=tangent
earlier=(retrace agreement secant flight parity)
archive_entries=6729
input_count=432
result_count=28
before=1026
after=1057

run_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
    rebuild r389 secant 11
    rebuild r390 flight 7
    rebuild r391 parity 9
    rebuild r392 tangent 16
}

source docs/physics-first/r387/phases.sh
