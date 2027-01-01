# Session protocol

Read this document before every Continue session or receiving-computer handoff. Root [AGENTS.md](../../AGENTS.md) remains the concise universal entry point.

## Request recording and session continuity

For every new user request in this repository, including follow-up corrections,
append an entry to `REQUEST_LOG.md` before substantive work. Use a sequential
ID, date, the user's wording, interpreted scope, and status. Preserve previous
entries; append dated outcome/validation notes rather than rewriting the request.
Record only requests actually available in the conversation. Context blocks and
automatic continuation messages are not new user requests. Redact credentials
or other secrets and label the redaction; do not copy private session files.

R088's user-supplied session reporting order is: preserve the final “worked for”
message, then `/new`, then `/status`, and send those excerpts for recording.
Record the supplied text with session attribution; the completion message may
belong to the old session while the later status belongs to the new one. Treat
values as user-reported snapshots, redact account details/secrets, and explicitly
note missing excerpts. Do not infer command output or read private session files.

At every session start, perform the read-only machine/ownership checks below
before repository writes or workload execution. For every Continue start and
receiving-computer handoff, perform ownership/status checks and clean
fast-forward synchronization **before** allocating an ID or editing the log.
This ordering exception prevents the log itself from dirtying the checkout
before the pull. If synchronization is blocked, retain the request in the
conversation until shared history is reconciled; do not invent a globally
unique ID from an outdated checkout.

At session start, read `SESSION_HANDOFF.md` and the latest request entries.
Follow its current task and read the linked research documents before acting.
A new user request takes precedence over a stale handoff. Keep a bounded plan,
completion criteria, and explicit stopping conditions. At completion, record
changed files, checks and skips, evidence paths, unresolved decisions, and the
next task in the log and handoff. Keep the handoff opening, owner table and
`Next task` section consistent; completed request/session outcomes take
precedence over a stale task recommendation. Current status/index pages should
link to that single task instead of retaining a competing execution request.
Do not claim an unexecuted check passed.
On compaction/resume, continue the existing entry rather than duplicating it.
The request log is history; do not replay completed requests as new assignments.

### Explicit chat-continuation recommendation (R257)

At every bounded completion, state either **use `/new` before the next task**
or **continue in this chat**, with one concrete reason. Put the same choice
in the current handoff. Do not leave this implicit when recommending a model.
Use the supplied context percentage as a signal alongside task boundaries,
remaining dependencies and the quality of the saved handoff. There is no
repository-mandated percentage cutoff. Do not infer an unseen current percentage
or promise that a fresh chat improves performance by a measured amount.

Prefer a new chat when a substantial phase has ended, its decisions/evidence
and next task are saved and published, and a long transcript offers little
additional working context. At the user's R257 snapshot of 22% remaining,
recommend `/new` after the source/admission review is published. Continue a
connected unfinished task when its working context is still needed; `/compact`
is available to summarize that chat. Do not interrupt an active workload just
because of a percentage. A fresh chat does not replace the ownership protocol
or reset one-use allocations. Carry forward the handoff and supplied session
excerpts, then use **Continue** for the next bounded task.

The [official CLI command guide](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
documents `/new` as starting a fresh chat and `/compact` as summarizing existing
context. The task-boundary recommendation above is project judgment, not an
official numerical threshold. No command or model switch is performed merely
by recommending it.

When the remaining task becomes routine, recommend a concrete available model
and reasoning effort. Give it an actionable task, checks, a stop condition,
and a rule for recommending the following model/effort. Routine execution is
usually suitable for GPT-5.6 Luna with medium reasoning; numerical-method or
scientific interpretation usually warrants GPT-6 Astra with high reasoning.
Recheck current availability when making the recommendation. Do not claim a
model switch occurred unless it did. A written handoff does not launch another
session or schedule an automation. See `SESSION_HANDOFF.md` for the reusable
continuation request and current recommendation.

Commit/push authorization must come from the user, including the short
continuation request defined below. Record its scope and honor it without
asking again; logging alone does not authorize every future push.

For every `Continue` session, also use the append-only `WORK_SESSIONS.md`
coordination log. After the clean fast-forward pull and request-log entry,
append a `STARTED` record with the request ID, UTC time, human machine label,
hostname/OS/architecture, checkout path, branch/upstream, starting commit and
bounded task. Commit and push this start record before substantive work. If
that publication fails, stop before the task. At task completion, append a
matching `COMPLETED` record with the UTC end time, outcome, changed files,
checks/skips, evidence, next task and release state before staging the scoped
task changes and making the final commit/push. Do not edit the log again in that
completed turn after a successful push; later requests may append new events.
Report the delivery commit in the final response because a commit cannot
contain its own hash. If the same request already has an open `STARTED` record,
resume it rather than adding a duplicate. An open record on another owner
requires the existing handoff/release procedure. These committed records help
coordinate owners but are not a lock and cannot reveal another checkout's
unpublished work or live processes.

Record task completion separately from delivery: a completion prepared before
push must not claim that push has succeeded. A failed/uncertain push leaves
transfer pending and the owner responsible for reconciliation, even if a
COMPLETED event is already committed. Do not mark an interrupted task COMPLETED;
append an INTERRUPTED note with checkpoints/process state and keep its STARTED
record open. `released: no` on a completed task retains the machine as next
owner; it does not mean the old agent should continue running.

## Prevent idle sleep on daisy

For every active turn on this project in WSL on daisy, ask **Windows**
to keep running while allowing the display to turn off. After the
read-only ownership checks, use the working checkout, including when
the actual work will run in a disk export.

```sh
python3 -ISB docs/workflow/keep_awake.py start
```

Expect `active`, `power=AC`, `system_required=1` and the remaining seconds.
The request covers this checkout and Codex thread across shell calls.
Start again on resume or after compaction. The same command renews it.
Use `status` to check without extending it. Before a batch, cover its
full expected duration with margin. For example, use
`python3 -ISB docs/workflow/keep_awake.py start --minutes 180` for a
two-hour replay. Renew before expiry at ordinary command boundaries
throughout longer work, including unattended work. The default is
30 minutes per renewal with a maximum of 240. These are limits on an
abandoned power request, separate from user time targets and worker
limits. Never interrupt a running check to renew.

Keep the request through checks, authorized publication and delivery of
the reply, including when reporting a blocker or handoff. **As the last
command before the final reply**, replace the long request in this
checkout and thread with a two-minute one.

```sh
python3 -ISB docs/workflow/keep_awake.py start --minutes 2
```

Expect `active` and about 120 seconds left. Send the reply while the
request is still active. Windows releases it at the deadline. If work
continues, renew with the normal duration. On 1 January daisy went to
sleep [25 milliseconds after the request ended](REPLAY_SIGNALS.md#sleep-while-sending-the-reply).
Immediate release can delay the reply for hours.

For an explicit release or an idle wait with no message left to deliver,
use the following command and verify `released` or `inactive`.

```sh
python3 -ISB docs/workflow/keep_awake.py stop
```

The [WSL helper](keep_awake.py) owns a pipe to a
[Windows process](keep_awake.ps1). Closing the pipe releases the request.
Windows also expires the request on its own clock if WSL freezes.
No installation, admin rights, display request, input simulation or
power-plan edit is needed.
The helper runs separately from the timed callers, limits, signal
observer and scientific environment. Run it from the main checkout
even after changing to scratch. A different thread or terminal has
its own request.

If activation fails, check WSL interop and report the missing protection.
If power is on battery or unknown, report the limitation before relying
on unattended operation. [Windows can end the request](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-powersetrequest)
on battery in Modern Standby or when the user requests sleep. Respect
explicit sleep, lid and power actions. Keep the original clock checks,
time limits and attempt rules in all cases.

To test activation, renewal, shortening for delivery, isolation, normal
release, loss of the owner and host expiry during a pause, use the opt-in
[workflow tests](../../tests/test_keep_awake.py). They start disposable
power requests on this PC and leave the current thread's request alone.

```sh
VORTEX_POWER_TEST=1 python3 -BS -m unittest tests.test_keep_awake tests.test_replay_signals
```

In R454 the [first clean marks10 timing](../physics-first/r438/resources.txt)
included 25,851.462179 s of Windows Modern Standby sleep on AC. The
two WSL elapsed clocks missed almost all that time. See the
[clock investigation](REPLAY_SIGNALS.md#when-the-wall-and-elapsed-clocks-disagree)
for how to check a recurrence.

## When to check a time target

**R395 · 24 December 2026.** For a timed run, record the original UTC
start and target once. Compare with the target only between completed
steps, when deciding whether to start the next one. A step is one bounded
handoff task or research comparison, including its required checks, cleanup,
evidence, handoff, and any authorized publication and verification. Finish
the active step even if it takes longer than the requested time. Report
the actual elapsed time and any overrun. Once the target has been reached,
close out without starting another step.

A command ending, a progress update, or context compaction within a step
is not a stopping point for the time target. On automatic resumption,
recover the recorded step and target and finish that step. Keep command
timeouts, resource limits, one-use allocations, scientific gates, ownership,
permissions and explicit user stops in force throughout. Timing records
and resource monitoring may still be required within a step. The time
target alone never warrants an interrupted record.

## Short continuation request

Plain **Continue** covers one bounded task. For a single request covering
several related tasks, use [unattended continuation](#unattended-continuation).
Both forms use the checks, logging and publication rules below.

When the user says **Continue** as a task instruction in this repository
(ignoring capitalization and trailing punctuation), apply this full workflow.
R320 selects the newest active [handoff task](../../SESSION_HANDOFF.md#next-task)
by default until the owner directs otherwise. A bare continuation no longer
requires choosing between research directions.
This shorthand replaces the long prompt at the user's request, R003 in
`REQUEST_LOG.md`; it includes authorization to commit and push the scoped work.

1. Perform the read-only identity, ownership, Git status/branch/upstream and
   stash checks. Read `SESSION_HANDOFF.md`, the latest request entries and any
   open `WORK_SESSIONS.md` record. Do not pull over staged, unstaged or
   untracked work; inspect/fetch upstream read-only if needed, then stop to
   reconcile local work deliberately. On a clean intended branch, always run
   `git pull --ff-only --no-rebase --no-autostash` against its configured
   upstream, for same-owner continuations as well as receiving handoffs. If it
   fails, conflicts, or histories diverge, stop and reconcile explicitly; do
   not reset, rebase, force, or enable autostash. Review incoming commits and
   reread the updated handoff/log, and recheck ownership/open records against
   the pulled history before writes. Confirm HEAD equals the fetched upstream;
   clean local-only commits still require deliberate reconciliation. Then
   append the actual user request to `REQUEST_LOG.md`, identify the bounded
   task, and append/commit/push its
   `STARTED` record in `WORK_SESSIONS.md` before substantive work. Resume an
   unfinished same-owner task rather than starting the next listed task. A
   new user Continue still gets a request entry, linked to the existing open
   session; append a RESUMED note under that session and publish the note before
   substantive work, without a duplicate STARTED or reset experiment budget.
   Compaction/automatic resume adds no request or lifecycle event. Existing
   dirty work or unpublished commits must first be deliberately reconciled
   within their authorization; never pull over them or log a fresh start to
   bypass a pending start/completion publication.
2. Carry out that task and its prescribed checks through completion. Preserve
   user work, scientific assumptions, acceptance thresholds, and recorded stop
   conditions. Fix understood implementation errors within the task's scope.
   For a one-use workload, a deterministic caller/preflight failure is
   recoverable in the same authorized task only when it happened before any
   reservation, managed worker start or numerical import. Save the failure,
   verify the fixed run directory and manager show no new task process, repair
   and test the cause without numerical work, and publish a new clean source
   binding before attempting the same fixed contract. Record the failed command
   and elapsed/counter gaps; do not call it a numerical attempt or silently
   reset an allocation. A reservation, partial worker start, uncertain process
   state or actual numerical/resource refusal still triggers the one-attempt
   stop rule unless a separate explicit admission says otherwise. Make this
   boundary explicit when writing future task-specific stop conditions.
3. At completion or a research-decision boundary, record evidence, changed
   files, checks/skips, and unresolved questions. Update the request log,
   relevant Markdown, `SESSION_HANDOFF.md`, and the matching completion entry
   in `WORK_SESSIONS.md` with one concrete next task, model/effort
   recommendation, completion criteria, stopping conditions, and owner release
   state. Explain when the next model should recommend a different
   model/effort. Append the completion entry before final staging/commit/push.
4. Stage only the task's changes, commit, and push to the current branch's
   configured upstream. Honor this authorization without asking the user to
   repeat it. Preserve unrelated changes and Git history; do not force-push.
   Report any actual permission, remote, or publication blocker accurately.
   Do not edit the logs after the final push.
5. Stop at the bounded task's recorded stopping point. Report the result,
   checks, commit/push outcome, and recommended next model/effort concisely.
   Give **Continue** as the next prompt instead of another long instruction.

An explicit qualification in the user's message overrides the default workflow
(for example, “Continue without pushing”). Quoted examples and mentions of the
word in a question do not invoke it. The shorthand does not itself change the
selected model or schedule another session.
If publication is explicitly excluded, retain local lifecycle records and
honor the excluded commit/push steps; mark transfer pending and keep ownership
on this machine. The mandatory start-publication rule does not override that
user qualification.

## Unattended continuation

Use **Continue unattended for N hours** when the owner wants progress
between prompts. For example, `Continue unattended for 8 hours` and
`Continue unattended for about 1.5 hours` are both valid. Accept a positive
finite duration, including fractional hours, singular `hour` and larger
values such as 12 hours. There is no four-hour default or eight-hour cap.
Allow ordinary capitalization, punctuation and explicit qualifications.
If the duration is missing, invalid or ambiguous, clarify it before starting.
Examples, questions, handoff text and a statement that the owner is away
do not start work.

This is one active Codex request. It creates no scheduler, background agent,
automatic restart or model change. Keep the local session and computer
available. A [long-running goal](https://learn.chatgpt.com/docs/long-running-work?surface=cli)
can carry the same instruction. An effort setting by itself grants no
additional scope. The requested hours are an approximate wall-clock budget.
Sleep, pauses, approval delays, checks and publication all count.

### Set the clock once

1. Note UTC at receipt, before setup. Calculate the target by adding the
   requested hours. Preserve both timestamps across the clean sync. If this
   instruction is still local, retain a copy of the active rules and the
   owner's qualifications through reconciliation. Restore local-only
   guidance separately from the scoped commits.
2. Follow [step 1](#short-continuation-request) including clean fast-forward
   synchronization, ownership and start publication. Log the actual wording
   once. Include the hours, original UTC start, target UTC, scope, exclusions
   and first task in the request and `STARTED` or `RESUMED` entry. Resume
   unfinished same-owner work first. Preserve the original target on resumption.
3. Apply [the step boundary rule](#when-to-check-a-time-target). Finish
   the active comparison, even across a clock jump or automatic resumption.
   Check the target only at a completed checkpoint before starting another
   comparison. If time remains, choose the next useful related step. The
   owner accepts an overrun to complete it.

For a between-step check with the project Python 3.12 interpreter, use the original
UTC start and requested hours as arguments. This read-only example crosses midnight and targets
`2026-12-24T06:30:00Z`. Substitute the real values. On resume compare with
the recorded target only at the next completed step. Never reset the start.

```bash
python -c '
from datetime import UTC, datetime, timedelta
from math import isfinite
from sys import argv
start = datetime.fromisoformat(argv[1])
hours = float(argv[2])
if start.utcoffset() != timedelta(0) or not isfinite(hours) or hours <= 0:
    raise SystemExit("Expected UTC start and positive finite hours")
target = start + timedelta(hours=hours)
now = datetime.now(UTC)
print("Target UTC", target.isoformat(), "seconds left", (target-now).total_seconds())
' 2026-12-23T22:30:00Z 8
```

### Work through verified checkpoints

In this mode the ordinary completion boundary in step 5 and the handoff
(such as “stop at the grid comparison”) becomes a checkpoint. After verifying
it, proceed to the next useful related task in the same turn without waiting
for another prompt if time permits. A user-specified final milestone still
ends the run. Keep every other stop. For example, an accurate measurement
that misses a 1% target can inform the next question. A failed independent
control, lost identity or resolution, unresolved contradiction, resource
refusal or explicit requirement for owner review still ends the run. Never
relax a gate, repeat a spent attempt or reinterpret an exclusion to fill time.

- Complete the current handoff task and its checks. Use useful local
  diagnostics and inexpensive preliminary comparisons to guide work. Keep
  the full verification requirements. Preserve negative and uncertain results.
- At each result, choose the next question from the evidence. Stay within
  the same research direction, allowed methods, resources and exclusions.
  Describe what the new comparison would decide, its inputs, checks and
  stopping conditions before doing it. Prefer a test that could change the
  conclusion. Stop if further progress needs a new direction, permission,
  allocation or decision, or if there is no useful related work left.
- When continuing, update the evidence, request outcome, current handoff
  and status links as in step 3. Append a numbered `CHECKPOINT` under the
  same open session in `WORK_SESSIONS.md` (for example,
  `## R### CHECKPOINT 1 · <UTC> · <study>`) with UTC, original target,
  result, checks/skips, evidence, outstanding issues, process and attempt
  state, next task and `released: no`. Keep the owner and original target
  visible in the handoff. Recommend continuing in this chat while active.
  Internal stages are not user requests. Do not invent a request ID, issue
  another `Continue` or close and reopen the session for each one.
- Apply step 4 at each checkpoint. The invocation authorizes scoped commits
  and pushes for the start, intermediate results and final delivery on the
  current branch's configured upstream, subject to explicit restrictions.
  Verify the published tip, local status and ownership before the next stage.
  Record the preceding commit in the next entry. A failed or uncertain
  publication stops dependent work. For excluded publication steps follow
  the local-only rules above. Only the final delivery ends the session.
- After compaction, recover the current stage, deadline, restrictions and
  latest verified commit from the logs and handoff. Confirm process and
  allocation state before proceeding. Automatic continuation adds no event
  and resets no clock. A later plain `Continue` resumes one unfinished task
  under the usual rules. It never renews an unattended window.

### Finish and report

Close out at the first completed step at or past the target, or sooner
if another stop applies. Finish verification and authorized delivery even
when they run over. If an independent stop leaves work unfinished, preserve
the partial evidence, account for workers and allocations, follow the
`INTERRUPTED` procedure and retain the open start. Otherwise append one
matching `COMPLETED` and follow steps 3–5 for final delivery. Do not
edit the logs after the final push.

Give one consolidated report with requested and actual elapsed time, why
the run ended, conclusions and remaining uncertainties, checks and skips,
evidence and delivery commits, publication and worker status, and one next
task with model/effort and chat recommendation. Report early termination
or overrun honestly. A closed CLI, exhausted usage or disconnected machine
can prevent a final report. Recover from the last verified checkpoint.

## Switching between the Mac and PC

Treat a computer switch as a handoff between task owners. Default to **one
active writing/execution session for this repository across both machines**:
even separate tasks share `REQUEST_LOG.md` and `SESSION_HANDOFF.md`. A clean
checkout or successful pull does not prove the other session has stopped.
Establish release from the outgoing handoff and any current user clarification;
record receipt on the new owner before substantive work. These records are
coordination notes, not an automatic lock or a remote process check.

An independent user-managed software build outside the shared project files
(for example, POV-Ray installation on the Mac) may continue while the PC owns
the repository review. Record it as ongoing and distinguish it from this task's
processes. It does not itself transfer repository ownership or require a machine
switch; do not stop or restart it without an applicable user instruction.

### Catch an unannounced switch

At each session start, even when the user does not mention switching, read the
current OS/architecture, hostname and checkout path (for example with Python's
`platform.system()`, `platform.machine()`, `platform.node()` and `Path.cwd()`).
Compare them with the outgoing/current owner and intended receiving machine in
`SESSION_HANDOFF.md`. Use a human label such as Mac or PC/WSL plus those local
identity fields; a changed checkout path alone can be a second checkout on the
same machine. Inspect Git status, branch/upstream and pending transfer records.
If the local handoff may be stale, fetch the configured upstream and inspect
its committed handoff/log before deciding that ownership is uncertain; this
updates remote-tracking refs without merging into the working tree. Do not
apply incoming changes over local work. A failed fetch leaves freshness unknown.

A machine/owner mismatch, absent identity, incomplete release or conflicting
task record is a **possible unannounced switch**. Say what was detected before
edits, request-ID allocation, package changes or workload launches. If the
record already establishes release and transfer, proceed with receiving checks
without asking again. Otherwise ask the user to confirm the former session and
task processes have stopped and whether unpublished changes/results remain.
Keep dependent work stopped until that uncertainty is resolved; read-only
inspection can continue. Reconcile any undelivered work before claiming ownership.

Local Git and a successful pull cannot see another machine's dirty worktree,
unpublished commits or live agents/processes. Do not claim guaranteed detection
or silently inspect the other machine. This is a check when a session starts,
not a background watcher. If the same hostname/owner record is stale, a switch
may still require the user's clarification.

At the end of a bounded step on the sending computer:

1. Finish or safely stop this task's child processes, including detached
   render/compiler/MPI workers, and record the cleanup result. End the old
   agent's task; do not leave it continuing edits after handoff. Record the
   request, outgoing machine, intended receiving machine, ownership/release
   state, branch/upstream, source commit, changed files, checks/skips, evidence,
   and one next task with model/effort, completion criteria and stopping condition
   in `REQUEST_LOG.md` and `SESSION_HANDOFF.md`. For an interrupted run, record
   consumed attempts/budgets and partial results; switching never resets a
   once-only attempt allowance or authorizes retry after a stop.
2. Keep large generated outputs and machine-specific environments local. Put
   only the small evidence needed to interpret a result in the repository;
   never transfer compiled binaries or JIT caches between macOS and Linux.
   List any ignored/untracked input required by the next task, its checksum,
   location and transfer or deterministic regeneration method. `/tmp` paths
   are local and disposable. Verify required artifacts on receipt; if an
   irreplaceable input is missing, stop rather than rerunning a once-only case.
3. If the user authorized publication for this step, commit only its scoped
   changes and push the current branch. Otherwise do not publish implicitly:
   leave a clear patch/handoff and do not start overlapping edits on the other
   checkout until the user chooses how to transfer them. Include new untracked
   source/evidence files in any patch transfer; a plain `git diff` omits them.
   If publication is authorized, check the push result and final `git status`,
   and report the exact **delivery commit** after committing. A handoff file
   cannot contain the hash of its own commit: label earlier hashes as source
   or base commits and use the final report/Git history for the delivery hash.
   Publication failure leaves transfer pending. Stop after successful delivery;
   do not make an uncommitted delivery-note edit after the final push.

Before the other computer starts:

1. Read the local handoff as possibly stale (inspect the fetched upstream
   handoff if needed), establish that the sending owner
   released the task, and check `git status --short --branch`,
   `git branch --show-current`, `git rev-parse --abbrev-ref '@{upstream}'` and
   `git stash list`. Do not pull over staged, unstaged or untracked work; first
   preserve and reconcile it deliberately. Inspect existing stashes as possible
   undelivered work; never auto-apply/drop them. Stop for detached HEAD, the
   wrong branch/upstream, or unresolved merge/rebase state.
2. On a clean checkout of the intended branch, record the old HEAD and run
   `git pull --ff-only --no-rebase --no-autostash` against its configured
   upstream. These flags prevent inherited rebase/autostash settings from
   silently changing the handoff procedure. If it fails or histories diverge,
   stop and reconcile explicitly; do not force, reset or retry with autostash.
   Review incoming commits/files and reread the updated handoff/log. Confirm
   HEAD equals the fetched upstream tip and includes the reported delivery
   commit; if HEAD is later, review the intervening changes. Treat a recorded
   source/base commit as an ancestor, not an equality requirement with HEAD.
   A locally cached `origin/main` alone is not evidence of a successful push.
3. Allocate the next request ID as one greater than the largest recorded ID
   (entries can be out of order), append the user's actual request and receiving
   machine/commit, and claim ownership in the handoff. Confirm that the task's
   required inputs and evidence arrived. For an explicit patch transfer, record
   its base, file inventory and reconciliation instead of claiming a Git push.
4. Verify the receiving machine's own package builds, architecture, executable
   paths and applicable resource-monitor behavior before running. Reuse recorded
   checks only while their environment/monitor remains unchanged; refresh live
   capacity at launch. Never copy the PC's `/tmp` environment path as a Mac
   command. Do not assume a successful import on one OS validates the other.
   Never launch the same once-only experiment on both machines.

If a pull creates an autostash or a conflict, preserve both histories, resolve
the request-ID collision explicitly, and drop the stash only after confirming
all of its unique content is present in the worktree or committed history.
