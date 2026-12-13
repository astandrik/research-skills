"""Contract tests for the repo scratch journal validator."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check_journal.py"


def journal(
    *,
    snapshot_time: str = "2026-07-18T10:05:00+03:00",
    authorization: str = "active: G1",
    gates: str | None = None,
    resources: str | None = None,
    log: str = "### 2026-07-18T10:05:00+03:00 - approval decision\n[FACT] Recorded.",
    retention: bool = True,
) -> str:
    gate_rows = gates or "| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | active | approved | - | ev-gate | continue |"
    resource_rows = resources or "| scratch | .scratch/task | no | absent | 2026-07-18T10:05:00+03:00 | ev-resource | no | - |"
    retention_section = "## Retention Decision\n- Delete scratch entirely: yes\n" if retention else ""
    return f"""# Task

## Analysis Snapshot

- Updated at: {snapshot_time}
- Current authorization: {authorization}

## Approval Gates

| Gate | Approval ref/time | Exact scope | Expected effects | State | Outcome/blocker | Consumed when | Evidence | Next |
|------|-------------------|-------------|------------------|-------|-----------------|---------------|----------|------|
{gate_rows}

## Resource Ledger

| Resource | ID/path | Task-owned? | State | Last verified at | Evidence | Cleanup required? | Cleanup gate/owner |
|----------|---------|-------------|-------|------------------|----------|-------------------|--------------------|
{resource_rows}

{retention_section}## Log

{log}
"""


class CheckJournalTest(unittest.TestCase):
    @staticmethod
    def run_process(command: list[str]) -> subprocess.CompletedProcess[str]:
        environment = os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run(command, text=True, capture_output=True, check=False, env=environment)

    def run_check(self, notes: str, mode: str, evidence: str | None = None) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            notes_path = work / "notes.md"
            notes_path.write_text(notes, encoding="utf-8")
            command = ["python3", str(CHECKER), str(notes_path), "--mode", mode]
            if evidence is not None:
                evidence_path = work / "evidence.md"
                evidence_path.write_text(evidence, encoding="utf-8")
                command.extend(["--evidence", str(evidence_path)])
            return self.run_process(command)

    def run_command(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return self.run_process(["python3", str(CHECKER), *arguments])

    def assert_invalid(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"^line \d+: .+", result.stdout)
        self.assertNotIn("ev-gate", result.stdout)

    def test_rejects_stale_snapshot(self) -> None:
        result = self.run_check(
            journal(snapshot_time="2026-07-18T10:00:00+03:00"),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_reverse_log_time(self) -> None:
        result = self.run_check(
            journal(
                log="### 2026-07-18T10:05:00+03:00 - first\n[FACT] A.\n\n### 2026-07-18T10:04:00+03:00 - second\n[FACT] B."
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_two_active_gates(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | active | approved | - | ev-gate | continue |\n| G2 | approved 2026-07-18T10:01:00+03:00 | local probe | none | active | approved | - | ev-two | continue |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_noncanonical_approved_state(self) -> None:
        result = self.run_check(
            journal(gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | approved | - | - | ev-gate | continue |"),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_active_gate_absent_from_authorization(self) -> None:
        result = self.run_check(journal(authorization="none"), "resume")
        self.assert_invalid(result)

    def test_rejects_active_gate_when_authorization_only_names_similar_gate(self) -> None:
        result = self.run_check(journal(authorization="active: G10"), "resume")
        self.assert_invalid(result)

    def test_rejects_noncanonical_authorization(self) -> None:
        result = self.run_check(journal(authorization="G1"), "resume")
        self.assert_invalid(result)

    def test_rejects_authorization_for_consumed_gate(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_authorization_for_denied_gate(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | denied | denied | - | ev-gate | stop |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_authorization_for_superseded_gate(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | superseded | replaced | - | ev-gate | stop |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_authorization_for_proposed_gate(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | proposed 2026-07-18T10:00:00+03:00 | local probe | none | proposed | awaiting decision | - | ev-gate | wait |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_authorization_for_missing_gate(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G2",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_duplicate_gate_ids(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | first action | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-old | done |\n| G1 | approved 2026-07-18T10:03:00+03:00 | second action | none | active | approved | - | ev-new | continue |",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_noncanonical_resource_booleans(self) -> None:
        closed_gate = "| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |"
        for task_owned, cleanup_required in (("maybe", "yes"), ("yes", "sometimes")):
            with self.subTest(task_owned=task_owned, cleanup_required=cleanup_required):
                result = self.run_check(
                    journal(
                        authorization="none",
                        gates=closed_gate,
                        resources=f"| temporary | tmp/item | {task_owned} | present | 2026-07-18T10:05:00+03:00 | ev-resource | {cleanup_required} | operator |",
                    ),
                    "final",
                )
                self.assert_invalid(result)

    def test_rejects_malformed_gate_row(self) -> None:
        result = self.run_check(
            journal(
                authorization="none",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | first action | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-old | done |\n| G2 | approved 2026-07-18T10:03:00+03:00 | second action | none | active | approved | - | ev-new | continue",
            ),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_malformed_resource_row(self) -> None:
        result = self.run_check(
            journal(
                authorization="none",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
                resources="| temporary | tmp/item | yes | present | 2026-07-18T10:05:00+03:00 | ev-resource | yes | operator",
            ),
            "final",
        )
        self.assert_invalid(result)

    def test_gate_close_requires_none_authorization(self) -> None:
        result = self.run_check(
            journal(
                authorization="active: G1",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
            ),
            "gate-close",
        )
        self.assert_invalid(result)

    def test_rejects_duplicate_required_section_in_final_mode(self) -> None:
        valid_final = journal(
            authorization="none",
            gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
            resources="| scratch | .scratch/task | yes | removed | 2026-07-18T10:03:00+03:00 | ev-resource | no | - |",
        )
        duplicate_gates = """
## Approval Gates

| Gate | Approval ref/time | Exact scope | Expected effects | State | Outcome/blocker | Consumed when | Evidence | Next |
|------|-------------------|-------------|------------------|-------|-----------------|---------------|----------|------|
| G2 | approved 2026-07-18T10:04:00+03:00 | external action | change | active | approved | - | ev-two | continue |
"""
        result = self.run_check(valid_final + duplicate_gates, "final")
        self.assert_invalid(result)
        self.assertIn("duplicate named section Approval Gates", result.stdout)

    def test_reports_malformed_arguments_as_sanitized_diagnostic(self) -> None:
        result = self.run_command("--mode", "invalid")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "line 1: invalid command arguments\n")
        self.assertEqual(result.stderr, "")

    def test_help_prints_usage_and_exits_successfully(self) -> None:
        result = self.run_command("--help")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"^usage: check_journal\.py ", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_accepts_journal_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "notes.md").write_text(journal(), encoding="utf-8")
            result = self.run_command(str(work), "--mode", "resume")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_directory_auto_loads_existing_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "notes.md").write_text(journal(), encoding="utf-8")
            (work / "evidence.md").write_text(
                "# Evidence\n\n## run-resource\n- Run id: `ev-resource`\n",
                encoding="utf-8",
            )
            result = self.run_command(str(work), "--mode", "resume")
        self.assert_invalid(result)
        self.assertIn("referenced evidence is missing", result.stdout)

    def test_directory_accepts_matching_automatic_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "notes.md").write_text(journal(), encoding="utf-8")
            (work / "evidence.md").write_text(
                "# Evidence\n\n## gate\n- Run id: `ev-gate`\n\n## resource\n- Run id: `ev-resource`\n",
                encoding="utf-8",
            )
            result = self.run_command(str(work), "--mode", "resume")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_explicit_evidence_overrides_directory_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "notes.md").write_text(journal(), encoding="utf-8")
            (work / "evidence.md").write_text(
                "# Evidence\n\n## incomplete\n- Run id: `ev-resource`\n",
                encoding="utf-8",
            )
            explicit_evidence = work / "explicit-evidence.md"
            explicit_evidence.write_text(
                "# Evidence\n\n## gate\n- Run id: `ev-gate`\n\n## resource\n- Run id: `ev-resource`\n",
                encoding="utf-8",
            )
            result = self.run_command(
                str(work),
                "--evidence",
                str(explicit_evidence),
                "--mode",
                "resume",
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_reports_unreadable_input_as_sanitized_diagnostic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_command(directory, "--mode", "resume")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "line 1: cannot read journal input\n")
        self.assertEqual(result.stderr, "")

    def test_rejects_incomplete_task_owned_cleanup_resource(self) -> None:
        result = self.run_check(
            journal(resources="| temporary | tmp/item | yes | verified | 2026-07-18T10:00:00+03:00 | ev-resource | yes | operator |"),
            "final",
        )
        self.assert_invalid(result)

    def test_rejects_cleanup_resource_without_evidence(self) -> None:
        result = self.run_check(
            journal(resources="| temporary | tmp/item | yes | verified | 2026-07-18T10:05:00+03:00 | - | yes | operator |"),
            "resume",
        )
        self.assert_invalid(result)

    def test_rejects_cleanup_resource_without_owner(self) -> None:
        result = self.run_check(
            journal(resources="| temporary | tmp/item | yes | verified | 2026-07-18T10:05:00+03:00 | ev-resource | yes | - |"),
            "resume",
        )
        self.assert_invalid(result)

    def test_cleanup_verification_freshness_depends_on_resource_state(self) -> None:
        closed_gate = "| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |"
        for mode in ("resume", "gate-close", "final"):
            active = mode == "resume"
            for state in ("verified", "absent", "removed"):
                with self.subTest(mode=mode, state=state):
                    result = self.run_check(
                        journal(
                            authorization="active: G1" if active else "none",
                            gates=None if active else closed_gate,
                            resources=f"| temporary | tmp/item | yes | {state} | 2026-07-18T10:04:59+03:00 | ev-resource | yes | operator |",
                        ),
                        mode,
                    )
                    if state == "verified":
                        self.assert_invalid(result)
                        self.assertIn("task-owned cleanup resource verification is stale", result.stdout)
                    else:
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertEqual(result.stdout, "")

    def test_rejects_missing_evidence_id(self) -> None:
        result = self.run_check(journal(), "resume", "# Evidence\n\n## run\n- Run id: `ev-resource`\n")
        self.assert_invalid(result)

    def test_rejects_final_with_active_gate(self) -> None:
        result = self.run_check(journal(), "final")
        self.assert_invalid(result)

    def test_rejects_final_with_unresolved_task_owned_resource(self) -> None:
        result = self.run_check(
            journal(
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
                resources="| temporary | tmp/item | yes | present | 2026-07-18T10:00:00+03:00 | ev-resource | yes | operator |",
            ),
            "final",
        )
        self.assert_invalid(result)

    def test_accepts_valid_resume(self) -> None:
        result = self.run_check(journal(), "resume")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_accepts_valid_resume_without_active_gate(self) -> None:
        result = self.run_check(
            journal(
                authorization="none",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
            ),
            "resume",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_accepts_valid_gate_close(self) -> None:
        result = self.run_check(
            journal(
                authorization="none",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
            ),
            "gate-close",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_accepts_valid_final(self) -> None:
        result = self.run_check(
            journal(
                authorization="none",
                gates="| G1 | approved 2026-07-18T10:00:00+03:00 | local probe | none | consumed | complete | 2026-07-18T10:02:00+03:00 | ev-gate | done |",
                resources="| scratch | .scratch/task | yes | removed | 2026-07-18T10:05:00+03:00 | ev-resource | yes | operator |",
            ),
            "final",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
