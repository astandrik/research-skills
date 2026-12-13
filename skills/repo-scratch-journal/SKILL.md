---
name: repo-scratch-journal
description: Use when a coding, debugging, research, or operational task may span many tool calls, hypotheses, interruptions, handoff, or evidence artifacts and needs repo-local scratch context without polluting committed source files.
---

# Repo Scratch Journal

Keep a compact live model of a long-running task. Record decisions, evidence, deltas, authorization, and next steps; do not record hidden reasoning, raw transcripts, or policy.

## Start Deliberately

Create scratch notes only for work with multiple probes, hypotheses, interruptions, handoff risk, or proof artifacts. Skip them for a short linear task.

Before writing, inspect repository conventions and use an existing ignored scratch location. Otherwise use `.scratch/YYYY-MM-DD-topic-slug/`. Keep one writer per file and keep scratch untracked, ephemeral, and free of secrets, tokens, cookies, private keys, raw environment values, and unnecessary PII.

Use [templates.md](./references/templates.md) for a ready-to-validate journal. Use `notes.md` for decisions and deltas, `evidence.md` for repeatable proof, `tmp/` for disposable artifacts, and `handoff.md` only when another session will resume.

Before reusing a shared journal, check whether its goal, active gate and resource obligations belong to this task. For an independent task alongside another owner's workflow, use a scoped sibling or child journal. Do not replace the other task's snapshot, inherit or consume its gate, or change its cleanup state to make your `final` validation pass. An unchanged content hash does not establish ownership. Close and validate your own journal; reconcile a cross-reference through the owner or a serialized update after rereading the shared file. A status entry alone does not prove that an external process is still running.

## Maintain `notes.md`

Keep these named sections when authority or external resources matter:

- `Analysis Snapshot`
- `Approval Gates`
- `Resource Ledger`
- `Log`
- `Retention Decision` before final closure

Keep each required named section exactly once; do not add a later ledger that changes or obscures current authority.

Update the snapshot in the journal this task owns after a material finding, every approval decision, every external resource transition, before handoff, and before final reporting. Include the goal, done condition, current model, strongest evidence, current authorization, next gate, ruled-out paths, next action, open questions, and `Updated at`.

Use ISO-8601 timestamps with explicit offsets. Keep chronological log headings monotonic: append new blocks after the last one, and in the same edit refresh `Last verified at` on every nonterminal task-owned cleanup row, otherwise `resume` validation reports stale verification. Write one timestamped log block for each approval decision or external resource transition; label a later reconstruction as a backfill. Keep repeated proof scans in `evidence.md` under stable run IDs, and reference only run IDs that already have a section there.

## Mirror Authority and Resources

Treat the journal as a mirror of authorization, never as a source that invents approval requirements. Batch coherent read-only or local probes. Split them only when user instructions or actual side effects require separate gates.

Before each external mutation, record a short checkpoint with the goal, proof plane, exact action, expected effect, rollback or cleanup, and stop condition. Refresh the snapshot, gate ledger, and resource ledger together after the decision or transition.

Use only these gate states: `proposed`, `active`, `consumed`, `denied`, `superseded`. Keep at most one active gate. Set `Current authorization` to exactly `none` when no gate is active or `active: <gate-id>` when exactly that gate row is active. Use `none` for `gate-close` and `final`; never name a proposed, consumed, denied, superseded, or missing gate as active authorization.

Use only these resource states: `absent`, `planned`, `present`, `verified`, `removed`, `unknown`. Record task ownership, cleanup need, cleanup gate or owner, last verification time, and evidence ID for each resource. Keep the `Task-owned?` and `Cleanup required?` cells to the bare `yes` or `no`; put reasons in `Cleanup gate/owner`. Verify a runtime resource by its observable effect (a listener on the port, a readback), not by process-name matching: daemonized processes rewrite their argv. For every task-owned resource that requires cleanup, record non-placeholder evidence and a non-placeholder cleanup gate or owner. Reverify nonterminal cleanup obligations at or after the latest log transition before validation. A previously confirmed `absent` or `removed` resource keeps its original readback timestamp and evidence; recheck it only if reuse or new evidence makes its state relevant again.

Separate runtime stop obligations from retained files, checkouts or data. An explicit user decision to keep an artifact may set `Cleanup required?` to `no` for this task; record the retention reason and owner without inventing a fresh readback or marking it removed. Missing cleanup permission alone is not a retention decision. Keeping files does not excuse a live process, unknown runtime state or other pending cleanup. Keep those obligations separate and unresolved until verified.

When the user pauses a task during verification, record where the task-owned run stopped. If a previous artifact passed the full check, keep its version and successful log together. Identify the newer candidate, the checks it completed, and the interrupted stage. On resumption, check whether an existing run can be reattached before starting another copy.

## Recover an Unavailable Journal

If the repository or journal becomes unavailable, do not recreate the missing checkout or present old observations as fresh. When continued journaling is already authorized, use a unique pending journal in an available permitted temporary directory and name the canonical-path limitation. Keep observation time separate from recording time and use provisional evidence IDs.

When the canonical path returns, reread its latest snapshot/log before merging: another writer may have progressed. Preserve both histories, assign nonconflicting run IDs, and mark delayed additions as backfills at merge time. Verify the canonical content/hash still matches the merge base immediately before writing; on drift, rebase the merge instead of overwriting it. Reconcile the single snapshot/ledgers and validate the merged journal. Keep pending originals until the merge and retention decision are verified; append corrections to false earlier inferences rather than silently rewriting them.

## Reopen Closed Work

Reuse the existing journal when a closed investigation recurs. Append a reopening log block and refresh the single snapshot; treat prior conclusions and evidence as historical and bounded to the earlier occurrence. Set drift-prone external resource states to `unknown` until reverified, while preserving prior logs, gate rows, evidence, and task-owned cleanup states. Keep consumed gates closed and carry verified removals forward. If a keep request arrives after deletion, report the removal. Record any later authorized recreation as a new resource row with its own readback and owner, even if the path is reused. An instruction not to run external probes is a scope constraint, not by itself a denied gate: keep `Current authorization: none` and add a gate only for a concrete approval decision. Preserve the prior retention outcome in history, then refresh the single `Retention Decision` at the next closure rather than duplicating it.

## Validate Before Handoff or Closure

Run the bundled [validator](scripts/check_journal.py) against the actual notes before resuming, closing a gate, or reporting final completion. Set `journal_validator` to the script's absolute path in the installed skill. These examples use paths relative to the task repository.

```bash
python3 "$journal_validator" .scratch/YYYY-MM-DD-topic-slug/ --mode resume
python3 "$journal_validator" .scratch/YYYY-MM-DD-topic-slug/notes.md --mode gate-close
python3 "$journal_validator" .scratch/YYYY-MM-DD-topic-slug/notes.md --evidence .scratch/YYYY-MM-DD-topic-slug/evidence.md --mode final
```

The first positional argument may be `notes.md` or its journal directory. A directory resolves `notes.md` and automatically loads an existing sibling `evidence.md`; an explicit `--evidence` path takes precedence. Use `--help` for the accepted syntax.

Use `resume` with either `none` and zero active gates or `active: <gate-id>` and exactly one matching active gate. Use `gate-close` and `final` only with `none` and zero active gates. Before final closure, verify completion of every required runtime/cleanup obligation and record explicit artifact retention. Do not delete retained artifacts or probe unrelated historical resources merely to make validation pass, and do not relabel pending cleanup to hide a real blocker.

Inspect git status and sanitize scratch artifacts before committing, sharing, or final delivery. Promote a genuinely reusable script or durable rule deliberately; do not leave temporary probes behind by accident.
