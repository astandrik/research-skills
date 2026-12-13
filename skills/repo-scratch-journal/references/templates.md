# Scratch Journal Templates

Use only the sections needed for the task. Keep the named ledgers unchanged when using the validator.

## `notes.md`

```md
# Task

## Analysis Snapshot

- Updated at: 2026-07-18T14:20:00+03:00
- Goal:
- Done when:
- Working model:
- Strongest evidence:
- Current authorization: none
- Next approval gate:
- Ruled out:
- Next action and why:
- Open questions:

## Approval Gates

| Gate | Approval ref/time | Exact scope | Expected effects | State | Outcome/blocker | Consumed when | Evidence | Next |
|------|-------------------|-------------|------------------|-------|-----------------|---------------|----------|------|
| G1 | proposed 2026-07-18T14:20:00+03:00 | ... | ... | proposed | ... | - | run-gate-001 | ... |

## Resource Ledger

| Resource | ID/path | Task-owned? | State | Last verified at | Evidence | Cleanup required? | Cleanup gate/owner |
|----------|---------|-------------|-------|------------------|----------|-------------------|--------------------|
| ... | ... | yes | planned | 2026-07-18T14:20:00+03:00 | run-resource-001 | yes | G1 / owner |

## Log

### 2026-07-18T14:20:00+03:00 - approval decision
[DECISION] Record the current scope.
[DELTA] Update the snapshot and both ledgers.
[NEXT] Run the next allowed action.

## Retention Decision

- Delete scratch entirely: yes
- Keep sanitized files:
- Promote durable artifacts:
- Sensitive data checked: yes
- Git status reviewed: yes
```

Use these exact states:

- Gates: `proposed`, `active`, `consumed`, `denied`, `superseded`
- Resources: `absent`, `planned`, `present`, `verified`, `removed`, `unknown`

Keep at most one active gate. Keep `Current authorization` synchronized with it. Use a distinct timestamped log block for each gate decision or external resource transition; label reconstructed history as a backfill.

Write `Current authorization` in exactly one of these forms:

- `Current authorization: none` with zero active gate rows
- `Current authorization: active: G1` with exactly one matching active `G1` row

Use `none` for `gate-close` and `final`. Do not carry authorization forward from a proposed, consumed, denied, superseded, or missing gate.

For each row with `Task-owned?` set to `yes` and `Cleanup required?` set to `yes`, provide a real evidence ID and cleanup gate or owner. Nonterminal cleanup obligations need `Last verified at` at or after the latest log transition. Confirmed `absent`/`removed` rows retain their original timestamp and evidence unless state becomes relevant again.

An explicitly retained artifact can have `Cleanup required? = no`; keep that cell exactly `no` and record the retention reason and owner in `Cleanup gate/owner`. Keep live process or pending teardown obligations in separate rows; retaining storage is not proof that runtime stopped. Missing permission is not a reason to erase cleanup obligations or fabricate a current timestamp.

## `evidence.md`

```md
# Evidence

## run-gate-001

- Run id: `run-gate-001`
- Started at: `2026-07-18T14:20:02+03:00`
- Finished at: `2026-07-18T14:24:37+03:00`
- Command: `...`
- CWD: `...`
- Exit status: `0`
- Key output: `short sanitized excerpt`
- Conclusion: ...
```

Use stable run IDs for repeated proof scans. Keep body content short and sanitized; the validator only checks headings and `Run id` values.

## Validator Commands

Set `journal_validator` to the absolute path of the bundled [validator](../scripts/check_journal.py). Run these commands from the journal directory.

```bash
python3 "$journal_validator" . --mode resume
python3 "$journal_validator" notes.md --mode gate-close
python3 "$journal_validator" notes.md --evidence evidence.md --mode final
python3 "$journal_validator" --help
```

Pass either `notes.md` or the journal directory. Directory input resolves `notes.md` and automatically includes an existing sibling `evidence.md`; an explicit `--evidence` path overrides that automatic choice.

Use `final` only with `Current authorization: none`, zero active gates, every task-owned cleanup resource in `removed` or `absent`, current cleanup evidence and ownership, and a complete retention decision.
