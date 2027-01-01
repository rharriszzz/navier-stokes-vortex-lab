# Repository agent instructions

**R320 direction decision (2026-12-17).** The owner wants the newest work
unless they say otherwise. Read [PROJECT_DIRECTION.md](PROJECT_DIRECTION.md)
and follow the [current handoff](SESSION_HANDOFF.md#next-task) for a bare
`Continue`. This supersedes the November direction question. Honor a more
specific request, any unfinished same-owner session and the recorded stop
conditions. Ask for direction only if the current task is genuinely unclear.

**Timed alternative (R389).** An explicit `Continue unattended for 8 hours`
starts one [unattended continuation](docs/workflow/SESSION_PROTOCOL.md#unattended-continuation).
Use the owner's positive number of hours, including fractions such as 1.5.
Eight is an example. Record the original UTC start and target once. Work
through successive related tasks, verify and publish each checkpoint, then
reassess until closeout or an earlier stop. Preserve all scientific, resource,
ownership and permission limits. Plain `Continue` still covers one task.

## Every session

- At each step, revisit [what is hardest to do in water](PROJECT_DIRECTION.md#what-is-hardest-to-do-in-water) (R401). Ask separately about producing the flow and measuring it. Carry the question into the next handoff. Add evidence when the step changes our understanding, within the existing scope and stop conditions.
- Prioritize good progress at each step (R217–R219). Do not reduce word count if doing so might impair an agent's progress. Preserve enough rationale, constraints, known failures, evidence and completion criteria for informed work; when unsure whether context is needed, retain it. Judge steps by useful results and clear completion points, not document length. Historical size-reduction targets are superseded by this preference.
- For a timed run, [check the time target only between completed steps](docs/workflow/SESSION_PROTOCOL.md#when-to-check-a-time-target). Finish the active step, including its checks and authorized delivery, even if it runs over. All other stop conditions remain in force.
- Check identity, ownership, Git status/branch/upstream and stashes before writes or workload launches. Read [SESSION_HANDOFF.md](SESSION_HANDOFF.md), the latest request entries, and the applicable task inputs. A new user request overrides a stale recommendation.
- On daisy in WSL, [keep Windows awake](docs/workflow/SESSION_PROTOCOL.md#prevent-idle-sleep-on-daisy) during every active project turn, including both forms of Continue. After the read-only checks, run `python3 -ISB docs/workflow/keep_awake.py start` from the checkout. Check for `active` and AC power. Renew with `start` before long batches, after resuming and before the 30-minute lease expires. Use `--minutes N` to cover a longer batch. As the last command before replying, run `python3 -ISB docs/workflow/keep_awake.py start --minutes 2` to cover delivery and let Windows release it on expiry. Immediate `stop` can suspend the reply. Use it for explicit release or an idle wait with no reply in progress. Keep all elapsed checks and limits.
- Append each actual user request to `REQUEST_LOG.md` before substantive work, with the next sequential ID, date, wording, scope and status. Preserve prior entries; append outcomes. Record only supplied text, redact secrets and label missing excerpts. Never inspect private session files or infer command output.
- Keep one active repository owner across machines. Treat local Git as unable to reveal another checkout's unpublished work or live processes. Resolve dirty work, ownership conflicts and incomplete transfers before dependent work.
- For a bounded workload, distinguish a recoverable caller/preflight error from a spent attempt. If the error occurred before reservation and before any managed worker or numerical import, preserve its evidence, verify the fixed directory and manager have no new task process, fix and test the cause, then continue within the authorized scope after restoring a clean source binding. Do not consume or reset the one-use allocation by inference. Once reservation or partial worker start occurs, preserve the result and obey the attempt stop rule; never relax scientific or resource gates to obtain a pass.
- At completion record changed files, checks/skips, evidence, unresolved decisions and one concrete next task in the log and handoff. Keep the handoff opening, owner table and Next task consistent; current status pages link to that task. Never claim an unrun check passed.
- At each completion explicitly recommend either `/new` or continuing the current chat, with a brief reason. Prefer a saved, published task boundary for `/new`; context percentage is a signal, not a fixed cutoff. Follow the session protocol's context guidance.
- Do not commit or push without user authorization. Preserve user work and Git history; never force, reset, rebase, or delete user data without explicit authorization.

## Conditional instructions

- Before either **Continue** instruction or a receiving-computer handoff, follow [the full session protocol](docs/workflow/SESSION_PROTOCOL.md), including clean fast-forward synchronization, ownership checks and lifecycle publication rules. Both instructions carry their recorded scoped commit/push authorization. Explicit qualifications override the defaults.
- Before trajectory, rendering, encoding or realizability work, follow [track rules](docs/workflow/TRACK_RULES.md). Read the research documents listed there before substantial physical-realizability work.
- For a metadata-only request, read the compact handoff, relevant latest log entries and supplied text; do not load research history without a task-specific link.

## Current task

Resume the [latest task](SESSION_HANDOFF.md#next-task) by default. The
[historical R272 proposal](SESSION_HANDOFF.md#historical-r272-implementation-task)
remains available by explicit choice. Historical full instructions and handoff are preserved byte-for-byte in [`docs/history/AGENTS_BEFORE_R092_IMPLEMENTATION.md`](docs/history/AGENTS_BEFORE_R092_IMPLEMENTATION.md) and [`docs/history/SESSION_HANDOFF_BEFORE_R092_IMPLEMENTATION.md`](docs/history/SESSION_HANDOFF_BEFORE_R092_IMPLEMENTATION.md). See [the archive index](docs/history/R092_ARCHIVE_INDEX.md) for original link context and heading locations.
