# If a replay stops unexpectedly

An exit code of 143 can come from a signal or from an explicit exit.
For the next ordinary replay on Linux or WSL, record the difference
with the [optional observer](replay_signals.sh). Use a fresh directory
on local disk. The machine needs Bash, procfs, ps and a recent strace
(tested with 6.19 on x86-64). Run the seven [disposable checks](../../tests/test_replay_signals.py)
first. No administrator access, system logging changes or service needed.

    python3 -BS -m unittest -v tests.test_replay_signals
    scratch=$(mktemp -d /var/tmp/replay.XXXXXXXX)
    bash docs/workflow/replay_signals.sh "$scratch/maps" \
        /usr/bin/time -f '%e %M %x' -o "$scratch/maps.time" \
        timeout 420 bash docs/physics-first/r403/replay.sh maps

Use the actual phase and its approved limits. Keep all the usual
prerequisites and stops. The observer adds overhead. Use it only for
ordinary commands you launch yourself. Leave one-use runs and fixed
process contracts alone. A diagnostic failure gives no permission to
repeat an attempt. Check that the caller and its children have stopped
before any further work.

## What reproduced the empty timer?

The [R393](../physics-first/r393/resources.txt), [R399](../physics-first/r399/resources.txt)
and [R401](../physics-first/r401/resources.txt) interruptions combined
status 143 with missing outer timing data. On daisy we used a disposable
shell inside the same outer pair of commands, GNU `/usr/bin/time` and
`timeout` from uutils 0.10.0. Each trial ran in its own session.

| Controlled event | Shell status | Outer timer |
|---|---:|---|
| Clean exit | 0 | Written |
| Child explicitly exits 143 | 143 | Written |
| Short test deadline expires | 124 | Written |
| Send TERM to `timeout` or its group | 143 | Written |
| Send TERM to `time` or its group | 143 | Empty |
| Send TERM to both groups | 143 | Empty |

Only the trials that interrupted the outer timing process reproduced
both clues. A stop reaching the caller fits better than an ordinary
deadline expiry. A signal to the timer alone can leave a child alive.
These trials do not identify the past sender, prove which processes
stopped together or exclude a different cause of a missing write.

## Why an inner status of 1 can leave no message

In [the replay pipeline](../physics-first/r387/phases.sh) a component
writes both normal and diagnostic output to a pipe. `tee` copies it
to a log and the phase output. A second timer records the component.
A small reproduction used the same two layers of timers, a Python
writer and a reader. The writer paused between two lines. We released
it only after the selected processes had stopped.

| Event between writes | Shell status | Outer timer | Inner timer | Lines saved |
|---|---:|---|---|---:|
| No stop | 0 | 0 | 0 | 2 |
| Stop just the reader | 143 | 143 | 1 | 1 |
| Stop just the outer timer | 143 | Empty | 0 | 2 |
| Stop outer timer and reader | 143 | Empty | 1 | 1 |
| Stop outer timer and phase shell | 143 | Empty | 0 | 2 |
| Stop the outer and phase process groups | 143 | Empty | Empty | 1 |

When the reader was gone, the next write produced `SIGPIPE`. The
writer exited 1 and its error message had no path to the log. The
fourth row reproduces the pattern in R393 and R401. The fifth shows
how a component can finish even though its caller stopped, as observed
in R399. The tests use disposable processes. Never inject a signal
into a real replay to check this.

The observations could have other explanations. A matching exit
pattern does not establish that the reader actually disappeared.
Use the first abnormal signal in a live trace to distinguish the
initiating event from downstream failures. Continue to investigate
any scientific error on its own evidence.

## Comparing the time to the next write

The earlier intervals below run from the last saved component log
write to the write of its failing timer. We timed the corresponding
pair of printed lines twice on daisy with no signal tracing. Each
check used the unchanged, unbuffered module and captured complete
output, timing each newline on arrival with a monotonic clock.
Both passes matched all 60 lines and 24 data tables byte for byte.

| Interrupted component | Earlier interval | First repeat | Second repeat |
|---|---:|---:|---:|
| R393, R384 lines 25 → 26 | 2.876 s | 2.932 s | 2.919 s |
| R401, R381 lines 1 → 2 | 3.480 s | 2.680 s | 2.728 s |

The R384 interval is close to the ordinary wait for the next line.
The R381 interval is longer. The earlier measurements include any
shutdown work and compare file timestamps. The repeats time output
arrival. Neither measurement identifies a signal time. The R383
component in R399 finished normally, leaving no failed write to time.

## Reading the two files

* `start` gives UTC time, the target and parent process IDs, their
  process groups, sessions and short names, and the Linux boot ID.
* `signals` gives Unix seconds with fractions, recipient PID and short
  name, selected signals, signal waits and sends, and process exits.
  Look for `si_signo=SIGTERM`, `si_signo=SIGALRM`, `kill(` and
  abnormal exits. A signal name in the list of signals awaited
  tells you nothing about which one arrived.
* On this machine `timeout` [waits synchronously](https://man7.org/linux/man-pages/man2/sigwaitinfo.2.html).
  A signal-only trace missed the external sender in our forwarding
  test. Inspect the returned signal information in `rt_sigtimedwait`.
  On an unsplit line the left timestamp marks the start of the wait.
  Add the duration in angle brackets to estimate its end. For a split
  call look at the resumed line. Check nearby sends and delivery times.
  Convert a timestamp using `date -d @SECONDS --iso-8601=ns`. Compare
  it with the timer, any cgroup events, WSL journal and Windows System log.
* An entry with `si_code=SI_USER` and `si_pid` can identify the
  immediate sender. A later signal from `timeout` may just forward
  a signal it received. Read in order, including the parent exits.
  `+++ killed by SIGTERM +++` records termination. A line saying
  `+++ exited with 143 +++` alone establishes only an exit status.
  The [signal information](https://man7.org/linux/man-pages/man2/sigaction.2.html)
  available depends on how the signal was generated.

The [strace options](https://man7.org/linux/man-pages/man1/strace.1.html)
keep the command a direct child of its original caller and follow new
descendants. The observer ends with them. Only the arguments and
results of `rt_sigtimedwait` and `kill` are traced. It omits program
arguments, environment and stream content. The folder is private
and must be new. Keep raw logs local. Signal metadata, process names
and IDs can still identify software or a user.

A kill without a delivery record, a signal sent only to an unobserved
ancestor, loss of the tracer or VM, and a missing sender name may leave
the cause open. Do not infer sleep or the sender from a gap in output.
For Modern Standby compare the detailed Kernel-Power 507 sleep fields
with [screen-off time](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/modern-standby-states).

## When the wall and elapsed clocks disagree

R455 revisited the [R438 timing record](../physics-first/r438/resources.txt)
using the local Windows System log and the WSL system journal. On
1 January 2027 the first clean `marks10` call spanned 08:19:21.415 to
15:31:57.014 UTC. Windows recorded a single sleep interval during it.

| UTC | Kernel-Power record | Evidence |
|---|---|---|
| 07:50:00.194 | 83339, event 506 | Idle timeout. The screen turned off well before the call. |
| 08:20:20.310 | 83342, event 566 | The screen-off phase ended and sleep session 243 started. |
| 15:31:11.773 | 83372, event 507 | On AC, `SleepEntered=true`, `SleepDurationInUs=25851462179`. |
| 15:31:11.775 | 83373, event 566 | The previous session was 243 with the same duration. |

Compare clocks from **the same wrapper**. Subtract 104.066374 s
monotonic from 25,955.598254 s wall time. The gap was 25,851.531880 s,
only 0.069701 s longer than the host sleep duration. Boot elapsed was
104.066375 s with no WSL reboot. The guest clocks did not count the
host's sleep. The inner GNU timer measured 25,955.57 s, including the
pause. Python used 103.73 s of CPU. All three processes exited normally.
The outer clock check rejected that timing. The 98.92 s repeat matched
all 478 output bytes. Keep only the accepted repeat in the totals.

To check another incident, compare consecutive system journal entries
on one boot. Subtract `__MONOTONIC_TIMESTAMP` from `__REALTIME_TIMESTAMP`
on each line of `journalctl --system -b -o json` in the relevant window.
In this case the difference increased by 25,640.437599 s and then by
211.094253 s, totaling 25,851.531852 s. At both changes
`systemd-resolved` reported a clock change. The first guest time of
15:27:40.705 was still about 211 s behind. Two adjustments fit one host
sleep. The journal does not establish which component set the clock.

On Windows match the UTC window against Kernel-Power events 506, 507
and 566 in the System log. Compare the sum of **sleep** durations,
excluding screen-off time. For the two [31 December R436 records](../physics-first/r436/resources.txt),
the same calculation gives these matches.

| Call | Wall less monotonic (s) | Windows sleep (s) | Event 507 record IDs |
|---|---:|---:|---|
| `history1` | 30,805.702271 | 30,805.507196 | 83238, 83242, 83246, 83250, 83254 |
| `marks14` | 2,261.730175 | 2,262.043841 | 83297 |

This evidence leaves the separate exit 143 incidents open. Use
[the project power request](SESSION_PROTOCOL.md#prevent-idle-sleep-on-daisy)
on daisy. Preserve any new discrepancy and follow the existing stop
rules even when the request was active.

### Sleep while sending the reply

On 1 January 2027 the R457 review and checks finished on daisy with the
system request active on AC. The screen had turned off at 17:17:25.687
UTC (Kernel-Power record 83389). The system kept running for a further
42 minutes and 31 seconds. The old procedure released the request before
sending the reply.

| UTC | Windows record | Evidence |
|---|---|---|
| 17:59:56.729 | Windows PowerShell 33747, event 403 | The helper's engine stopped, PID 48264. |
| 17:59:56.754 | Kernel-Power 83393, event 566 | Sleep session 251 began 24.6384 ms after the engine stop. |
| 21:00:27.675 | Kernel-Power 83397, event 507 | Keyboard wake on AC. `SleepDurationInUs=10830920205`. |
| 21:00:27.675 | Kernel-Power 83398, event 566 | Session 251 ended with the same duration. |

That is **3 h 00 min 30.920205 s** asleep, from 12:59:56.754 to
16:00:27.675 Eastern. The WSL journal again shows two adjustments.
Wall time less monotonic time rose by 10,830.602139 s from the last
pre-sleep entry to the second resolver notice, within 0.32 s of the
Windows duration. The work and all outputs were already complete.
The [revised closeout](SESSION_PROTOCOL.md#prevent-idle-sleep-on-daisy)
leaves a short request through the reply and lets it expire on Windows.
