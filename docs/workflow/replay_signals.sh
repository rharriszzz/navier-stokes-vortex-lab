#!/usr/bin/env bash
# Optional Linux diagnostic. Run only around a new ordinary verification.
set -euo pipefail
if (( $# < 2 )); then
    echo "Usage: bash replay_signals.sh NEW_LOG_DIRECTORY COMMAND [ARG ...]" >&2
    exit 2
fi
command -v strace >/dev/null || { echo "strace is required" >&2; exit 127; }
dir=$1
shift
# An absolute output path also prevents strace interpreting a leading pipe.
[[ $dir == /* ]] || dir=$PWD/$dir
mkdir -m 700 -- "$dir"
{
    date -u '+start=%Y-%m-%dT%H:%M:%S.%NZ'
    printf 'target_pid=%s parent_pid=%s\n' "$$" "$PPID"
    ps -o pid,ppid,pgid,sid,comm -p "$$,$PPID"
    cat /proc/sys/kernel/random/boot_id
} > "$dir/start"
# Keep the direct parent. Here timeout accepts signals synchronously.
# Capture who woke it and what it forwarded, without tracing exec or I/O.
# Do not opt into seccomp-bpf's kill-on-tracer-exit.
exec strace -D -f -ttt -T -Y --always-show-pid -q \
    -e trace=rt_sigtimedwait,kill \
    -e signal=TERM,HUP,INT,QUIT,PIPE,XCPU,ALRM,ABRT,SEGV,BUS,KILL,CHLD \
    -o "$dir/signals" -- "$@"
