#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r393
study=remainder
earlier=(retrace agreement secant flight parity tangent)
archive_entries=7189
input_count=461
result_count=31
before=1057
after=1088

run_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
    rebuild r389 secant 11
    rebuild r390 flight 7
    rebuild r391 parity 9
    rebuild r392 tangent 16
    rebuild r393 remainder 17
}

source docs/physics-first/r387/phases.sh
