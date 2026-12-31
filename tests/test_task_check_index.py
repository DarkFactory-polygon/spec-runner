"""DFY-73: `task check` with a wrong item index prints a message, no traceback."""

from argparse import Namespace
from pathlib import Path

import pytest

from spec_runner.task import parse_tasks
from spec_runner.task_commands import cmd_check

TASKS_MD = (
    "### TASK-001: With checklist\n"
    "🔴 P0 | ⬜ TODO | Est: 1d\n\n"
    "**Checklist:**\n- [ ] first\n- [ ] second\n\n"
    "### TASK-002: Without checklist\n"
    "🔴 P0 | ⬜ TODO | Est: 1d\n"
)


@pytest.fixture
def tasks_file(tmp_path: Path) -> Path:
    p = tmp_path / "tasks.md"
    p.write_text(TASKS_MD, encoding="utf-8")
    return p


def _check(tasks_file: Path, task_id: str, index: str) -> None:
    tasks = parse_tasks(tasks_file)
    cmd_check(Namespace(task_id=task_id, item_index=index), tasks, tasks_file)


def test_non_integer_index_prints_invalid_index(
    tasks_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _check(tasks_file, "TASK-001", "abc")

    assert "❌ Invalid index. Available: 0-1" in capsys.readouterr().out
    assert tasks_file.read_text(encoding="utf-8") == TASKS_MD


@pytest.mark.parametrize("index", ["0", "5", "abc"])
def test_task_without_checklist(
    tasks_file: Path, capsys: pytest.CaptureFixture[str], index: str
) -> None:
    _check(tasks_file, "TASK-002", index)

    out = capsys.readouterr().out
    assert "❌ TASK-002 has no checklist" in out
    assert "Available" not in out
    assert tasks_file.read_text(encoding="utf-8") == TASKS_MD


def test_out_of_range_index_unchanged(tasks_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _check(tasks_file, "TASK-001", "2")

    assert "❌ Invalid index. Available: 0-1" in capsys.readouterr().out
    assert tasks_file.read_text(encoding="utf-8") == TASKS_MD


def test_valid_index_toggles_item(tasks_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _check(tasks_file, "TASK-001", "1")

    assert "✅ second" in capsys.readouterr().out
    text = tasks_file.read_text(encoding="utf-8")
    assert "- [ ] first" in text
    assert "- [x] second" in text
