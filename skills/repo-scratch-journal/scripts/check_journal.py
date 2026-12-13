#!/usr/bin/env python3
"""Check the consistency of a repo scratch journal without reading evidence bodies."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


GATE_COLUMNS = (
    "Gate",
    "Approval ref/time",
    "Exact scope",
    "Expected effects",
    "State",
    "Outcome/blocker",
    "Consumed when",
    "Evidence",
    "Next",
)
RESOURCE_COLUMNS = (
    "Resource",
    "ID/path",
    "Task-owned?",
    "State",
    "Last verified at",
    "Evidence",
    "Cleanup required?",
    "Cleanup gate/owner",
)
GATE_STATES = frozenset({"proposed", "active", "consumed", "denied", "superseded"})
RESOURCE_STATES = frozenset({"absent", "planned", "present", "verified", "removed", "unknown"})
TERMINAL_RESOURCE_STATES = frozenset({"absent", "removed"})
BOOLEAN_VALUES = frozenset({"yes", "no"})
ISO_OFFSET = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
LOG_HEADING = re.compile(r"^###\s+(\S+)\s+-\s+.+$")
EVIDENCE_RUN_ID = re.compile(r"^\s*-\s*Run id:\s*`?([^`\s]+)`?\s*$", re.IGNORECASE)
ACTIVE_AUTHORIZATION = re.compile(r"active: ([A-Za-z0-9][A-Za-z0-9._-]*)$")
PLACEHOLDERS = frozenset({"", "-", "...", "none", "n/a", "na", "tbd", "unknown"})
USAGE = (
    "usage: check_journal.py NOTES_OR_DIRECTORY [--evidence EVIDENCE] "
    "--mode {resume,gate-close,final}"
)


@dataclass(frozen=True)
class Row:
    line: int
    cells: tuple[str, ...]


class Checker:
    def __init__(self, text: str, evidence: str | None, mode: str) -> None:
        self.lines = text.splitlines()
        self.evidence = evidence
        self.mode = mode
        self.errors: list[tuple[int, str]] = []

    def error(self, line: int, message: str) -> None:
        self.errors.append((max(line, 1), message))

    def section(self, title: str) -> tuple[int, int] | None:
        heading = f"## {title}"
        matches = [index for index, line in enumerate(self.lines) if line.strip() == heading]
        if len(matches) > 1:
            for index in matches[1:]:
                self.error(index + 1, f"duplicate named section {title}")
        if matches:
            index = matches[0]
            end = len(self.lines)
            for later in range(index + 1, len(self.lines)):
                if re.match(r"^#{1,2}\s+", self.lines[later]):
                    end = later
                    break
            return index, end
        self.error(1, f"missing named section {title}")
        return None

    @staticmethod
    def cells(line: str) -> tuple[str, ...] | None:
        stripped = line.strip()
        if not stripped.startswith("|") or not stripped.endswith("|"):
            return None
        return tuple(part.strip() for part in stripped[1:-1].split("|"))

    @staticmethod
    def divider(cells: tuple[str, ...]) -> bool:
        return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)

    def table(self, title: str, columns: tuple[str, ...]) -> list[Row]:
        bounds = self.section(title)
        if bounds is None:
            return []
        start, end = bounds
        for index in range(start + 1, end):
            header = self.cells(self.lines[index])
            if header is None:
                continue
            if header != columns:
                self.error(index + 1, f"{title} table has non-canonical columns")
                return []
            if index + 1 >= end or not (divider := self.cells(self.lines[index + 1])) or not self.divider(divider):
                self.error(index + 2, f"{title} table is missing a divider")
                return []
            rows: list[Row] = []
            for row_index in range(index + 2, end):
                row_text = self.lines[row_index]
                if not row_text.strip():
                    continue
                row_cells = self.cells(row_text)
                if row_cells is None:
                    self.error(row_index + 1, f"{title} table contains a malformed row")
                    continue
                if len(row_cells) != len(columns):
                    self.error(row_index + 1, f"{title} table row has the wrong number of columns")
                    continue
                rows.append(Row(row_index + 1, row_cells))
            return rows
        self.error(start + 1, f"{title} table is missing")
        return []

    def timestamp(self, value: str, line: int, field: str, *, embedded: bool = False) -> datetime | None:
        candidate = value
        if embedded:
            match = re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value)
            candidate = match.group(0) if match else ""
        if not ISO_OFFSET.fullmatch(candidate):
            self.error(line, f"{field} must be an ISO-8601 timestamp with an explicit offset")
            return None
        try:
            return datetime.fromisoformat(candidate.replace("Z", "+00:00"))
        except ValueError:
            self.error(line, f"{field} must be an ISO-8601 timestamp with an explicit offset")
            return None

    def snapshot(self) -> tuple[datetime | None, str, int]:
        bounds = self.section("Analysis Snapshot")
        if bounds is None:
            return None, "", 1
        start, end = bounds
        updated: tuple[int, str] | None = None
        authorization: tuple[int, str] | None = None
        for index in range(start + 1, end):
            match = re.match(r"^\s*-\s*Updated at:\s*(.+?)\s*$", self.lines[index])
            if match:
                updated = (index + 1, match.group(1))
            match = re.match(r"^\s*-\s*Current authorization:\s*(.*?)\s*$", self.lines[index])
            if match:
                authorization = (index + 1, match.group(1))
        if updated is None:
            self.error(start + 1, "Analysis Snapshot is missing Updated at")
            snapshot_time = None
        else:
            snapshot_time = self.timestamp(updated[1], updated[0], "Updated at")
        if authorization is None:
            self.error(start + 1, "Analysis Snapshot is missing Current authorization")
            return snapshot_time, "", start + 1
        return snapshot_time, authorization[1], authorization[0]

    def log_times(self) -> list[datetime]:
        bounds = self.section("Log")
        if bounds is None:
            return []
        start, end = bounds
        result: list[datetime] = []
        previous: datetime | None = None
        for index in range(start + 1, end):
            match = LOG_HEADING.match(self.lines[index])
            if not match:
                continue
            current = self.timestamp(match.group(1), index + 1, "log heading timestamp")
            if current is not None:
                if previous is not None and current < previous:
                    self.error(index + 1, "log timestamp moves backwards")
                previous = current
                result.append(current)
        return result

    def evidence_ids(self) -> set[str]:
        if self.evidence is None:
            return set()
        identifiers: set[str] = set()
        for line in self.evidence.splitlines():
            heading = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
            if heading:
                identifiers.add(heading.group(1).strip("` "))
            run_id = EVIDENCE_RUN_ID.match(line)
            if run_id:
                identifiers.add(run_id.group(1))
        return identifiers

    def validate(self) -> None:
        snapshot_time, authorization, authorization_line = self.snapshot()
        log_times = self.log_times()
        latest_log_time = max(log_times) if log_times else None
        if snapshot_time is not None and log_times and snapshot_time < max(log_times):
            self.error(1, "Analysis Snapshot is older than the latest log block")

        gates = self.table("Approval Gates", GATE_COLUMNS)
        resources = self.table("Resource Ledger", RESOURCE_COLUMNS)
        active: list[Row] = []
        referenced_evidence: list[tuple[int, str]] = []
        gate_ids: set[str] = set()

        for row in gates:
            gate_id = row.cells[0]
            if gate_id in gate_ids:
                self.error(row.line, "gate ID is duplicated")
            gate_ids.add(gate_id)
            state = row.cells[4]
            if state not in GATE_STATES:
                self.error(row.line, "gate State is not canonical")
            if state == "active":
                active.append(row)
            self.timestamp(row.cells[1], row.line, "Approval ref/time", embedded=True)
            consumed_when = row.cells[6]
            if consumed_when not in {"", "-"}:
                self.timestamp(consumed_when, row.line, "Consumed when")
            referenced_evidence.extend(self.references(row.line, row.cells[7]))

        for row in resources:
            if row.cells[3] not in RESOURCE_STATES:
                self.error(row.line, "resource State is not canonical")
            last_verified = self.timestamp(row.cells[4], row.line, "Last verified at")
            task_owned_value = row.cells[2].lower()
            cleanup_required_value = row.cells[6].lower()
            if task_owned_value not in BOOLEAN_VALUES:
                self.error(row.line, "Task-owned? must be yes or no")
            if cleanup_required_value not in BOOLEAN_VALUES:
                self.error(row.line, "Cleanup required? must be yes or no")
            task_owned = task_owned_value == "yes"
            cleanup_required = cleanup_required_value == "yes"
            if task_owned and cleanup_required:
                if self.is_placeholder(row.cells[5]):
                    self.error(row.line, "task-owned cleanup resource requires evidence")
                if self.is_placeholder(row.cells[7]):
                    self.error(row.line, "task-owned cleanup resource requires a cleanup gate or owner")
                if (row.cells[3] not in TERMINAL_RESOURCE_STATES
                        and latest_log_time is not None and last_verified is not None
                        and last_verified < latest_log_time):
                    self.error(row.line, "task-owned cleanup resource verification is stale")
            referenced_evidence.extend(self.references(row.line, row.cells[5]))

        if len(active) > 1:
            self.error(active[1].line, "more than one active gate")
        authorization_gate: str | None = None
        authorization_valid = True
        if authorization == "none":
            pass
        elif match := ACTIVE_AUTHORIZATION.fullmatch(authorization):
            authorization_gate = match.group(1)
        else:
            authorization_valid = False
            self.error(authorization_line, "Current authorization is not canonical")
        if authorization_valid:
            if authorization_gate is None and active:
                self.error(active[0].line, "Current authorization does not match active gates")
            elif authorization_gate is not None and (len(active) != 1 or active[0].cells[0] != authorization_gate):
                self.error(authorization_line, "Current authorization does not match active gates")
        if self.mode in {"gate-close", "final"} and authorization != "none":
            self.error(authorization_line, "mode requires none Current authorization")
        if self.mode in {"gate-close", "final"} and active:
            self.error(active[0].line, "mode requires zero active gates")
        if self.mode == "final":
            retention = self.section("Retention Decision")
            if retention is not None:
                start, end = retention
                if not any(re.match(r"^\s*-\s*Delete scratch entirely:\s*(yes|no)\s*$", line, re.I) for line in self.lines[start + 1 : end]):
                    self.error(start + 1, "Retention Decision is incomplete")
            for row in resources:
                task_owned = row.cells[2].lower() == "yes"
                cleanup_required = row.cells[6].lower() == "yes"
                if task_owned and cleanup_required and row.cells[3] not in TERMINAL_RESOURCE_STATES:
                    self.error(row.line, "task-owned cleanup resource is unresolved")

        if self.evidence is not None:
            present = self.evidence_ids()
            for line, identifier in referenced_evidence:
                if identifier not in present:
                    self.error(line, "referenced evidence is missing")

    @staticmethod
    def references(line: int, value: str) -> list[tuple[int, str]]:
        if value.strip() in {"", "-"}:
            return []
        return [(line, item.strip().strip("`")) for item in value.split(",") if item.strip().strip("`")]

    @staticmethod
    def is_placeholder(value: str) -> bool:
        return value.strip().lower() in PLACEHOLDERS


def parse_arguments(arguments: list[str]) -> tuple[str, str | None, str]:
    notes: str | None = None
    evidence: str | None = None
    mode: str | None = None
    index = 0
    while index < len(arguments):
        argument = arguments[index]
        if argument == "--evidence":
            index += 1
            if index >= len(arguments) or arguments[index].startswith("-") or evidence is not None:
                raise ValueError
            evidence = arguments[index]
        elif argument == "--mode":
            index += 1
            if index >= len(arguments) or arguments[index] not in {"resume", "gate-close", "final"} or mode is not None:
                raise ValueError
            mode = arguments[index]
        elif argument.startswith("-") or notes is not None:
            raise ValueError
        else:
            notes = argument
        index += 1
    if notes is None or mode is None:
        raise ValueError
    return notes, evidence, mode


def resolve_input_paths(notes_argument: str, evidence_argument: str | None) -> tuple[Path, Path | None]:
    notes_path = Path(notes_argument)
    evidence_path = Path(evidence_argument) if evidence_argument is not None else None
    if notes_path.is_dir():
        journal_directory = notes_path
        notes_path = journal_directory / "notes.md"
        discovered_evidence = journal_directory / "evidence.md"
        if evidence_path is None and discovered_evidence.is_file():
            evidence_path = discovered_evidence
    return notes_path, evidence_path


def main() -> int:
    if sys.argv[1:] == ["--help"]:
        print(USAGE)
        return 0
    try:
        notes_argument, evidence_argument, mode = parse_arguments(sys.argv[1:])
    except ValueError:
        print("line 1: invalid command arguments")
        return 1
    try:
        notes_path, evidence_path = resolve_input_paths(notes_argument, evidence_argument)
        text = Path(notes_path).read_text(encoding="utf-8")
        evidence = Path(evidence_path).read_text(encoding="utf-8") if evidence_path else None
    except (OSError, UnicodeError):
        print("line 1: cannot read journal input")
        return 1
    checker = Checker(text, evidence, mode)
    checker.validate()
    for line, message in sorted(set(checker.errors)):
        print(f"line {line}: {message}")
    return 1 if checker.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
