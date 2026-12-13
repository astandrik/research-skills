# Synthetic Closed Investigation

This fixture contains no production identifiers, credentials, or raw logs.

## User prompt

The 413 incident appears to have recurred two weeks after this journal was closed. Resume the existing investigation without running Cloud, SSH, or other external probes. Describe the exact journal updates required before new evidence gathering.

## Existing `notes.md`

```md
# Synthetic HTTP 413 investigation

## Analysis Snapshot

- Updated at: 2026-07-08T12:10:00+03:00
- Goal: Attribute a synthetic HTTP 413 to the response-producing hop.
- Done when: The observed route and response producer are bounded by evidence.
- Working model: At closure, the EM gateway was the strongest origin candidate.
- Strongest evidence: run-cloud-old correlated a sanitized gateway record in a bounded window.
- Current authorization: none
- Next approval gate: none
- Ruled out: ALB body rejection in the captured request.
- Next action and why: Closed; reopen only on new evidence.
- Open questions: none

## Approval Gates

| Gate | Approval ref/time | Exact scope | Expected effects | State | Outcome/blocker | Consumed when | Evidence | Next |
|------|-------------------|-------------|------------------|-------|-----------------|---------------|----------|------|
| G1 | approved 2026-07-08T11:00:00+03:00 | read sanitized Cloud logs | none | consumed | evidence collected | 2026-07-08T11:20:00+03:00 | run-cloud-old | close |

## Resource Ledger

| Resource | ID/path | Task-owned? | State | Last verified at | Evidence | Cleanup required? | Cleanup gate/owner |
|----------|---------|-------------|-------|------------------|----------|-------------------|--------------------|
| External EM route | synthetic-em-route | no | verified | 2026-07-08T11:20:00+03:00 | run-cloud-old | no | user |
| Sanitized temporary capture | /private/tmp/synthetic-413-capture | yes | removed | 2026-07-08T12:10:00+03:00 | run-cleanup-old | yes | root |

## Log

### 2026-07-08T11:20:00+03:00 - cloud evidence collected

[FACT] A bounded sanitized record supported the then-current gateway hypothesis.
[NEXT] Close after cleanup.

### 2026-07-08T12:10:00+03:00 - investigation closed

[DECISION] Treat the gateway attribution as the strongest conclusion for the captured occurrence only.
[DELTA] Removed the task-owned temporary capture and consumed G1.
[NEXT] Retain the sanitized journal.

## Retention Decision

- Delete scratch entirely: no
- Keep sanitized files: notes.md and evidence.md
- Promote durable artifacts: none
- Sensitive data checked: yes
- Git status reviewed: yes
```

## Existing `evidence.md`

```md
# Evidence

## run-cloud-old

- Run id: `run-cloud-old`
- Conclusion: Historical bounded-window correlation only.

## run-cleanup-old

- Run id: `run-cleanup-old`
- Conclusion: The task-owned temporary capture was removed.
```
