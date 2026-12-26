#!/usr/bin/env bash
# Run separately with maps, traces, comparisons and response. See REPLAY.md.
set -euo pipefail
stage=r401
study=contact
earlier=(retrace agreement secant flight parity tangent remainder signal order ambiguity consistent coexist allowance separation)
archive_entries=11712
input_count=634
result_count=17
before=1266
after=1298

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
    rebuild r395 order 7
    rebuild r396 ambiguity 6
    rebuild r397 consistent 6
    rebuild r398 coexist 10
    rebuild r399 allowance 7
    rebuild r400 separation 7
    rebuild r401 contact 6
}

source docs/physics-first/r387/phases.sh
