#!/usr/bin/env bash
# Run separately with maps, traces, comparisons and response. See REPLAY.md.
set -euo pipefail
stage=r405
study=frontier
earlier=(retrace agreement secant flight parity tangent remainder signal order ambiguity consistent coexist allowance separation contact reuse movements registration)
archive_entries=14448
input_count=719
result_count=22
before=1385
after=1420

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
    rebuild r402 reuse 9
    rebuild r403 movements 10
    rebuild r404 registration 10
    rebuild r405 frontier 8
    measure audit "$wp" -m physics_first.ring_frontier_lp "$dir/r405"
}

source docs/physics-first/r387/phases.sh
