#!/usr/bin/env bash
# Run separately with maps, traces, comparisons and response. See REPLAY.md.
set -euo pipefail
stage=r394
study=signal
earlier=(retrace agreement secant flight parity tangent remainder)
archive_entries=7681
input_count=493
result_count=27
before=1088
after=1117

# Use the shared driver and its checks on both parts of the comparison.
part=${1:-}
if [[ $part == response ]]; then
    set -- comparisons
fi

earlier_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
    rebuild r389 secant 11
    rebuild r390 flight 7
    rebuild r391 parity 9
    rebuild r392 tangent 16
    rebuild r393 remainder 17
}

run_comparisons() {
    if [[ $part == comparisons ]]; then
        earlier_comparisons
        verify
        exit 0
    fi
    rebuild r394 signal 15
}

source docs/physics-first/r387/phases.sh
