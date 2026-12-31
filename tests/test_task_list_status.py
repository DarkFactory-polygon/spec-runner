"""DFY-78: `task list --status` accepts every tasks.md status, `review` included.

The allowed values come from `STATUS_EMOJI`, in `spec-runner task list` and in the
deprecated `spec-task list` alike.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import pytest

from spec_runner import task_commands
from spec_runner.cli import main

TASKS = """# Tasks

### TASK-001: Reviewed thing
🔴 P0 | 🔍 REVIEW | Est: 1d

### TASK-002: Waiting thing
🟠 P1 | ⬜ TODO | Est: 1d
"""


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec" / "tasks.md").write_text(TASKS, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _spec_runner(argv: list[str]) -> None:
    try:
        main(argv)
    except SystemExit as exc:
        assert exc.code in (0, None)


def _spec_task(argv: list[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["spec-task", *argv])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        task_commands.main()


@pytest.mark.parametrize("flag", ["--status", "-s"])
def test_spec_runner_task_list_review(
    project: Path, capsys: pytest.CaptureFixture[str], flag: str
) -> None:
    _spec_runner(["task", "list", flag, "review"])
    out = capsys.readouterr().out
    assert "TASK-001" in out
    assert "TASK-002" not in out


@pytest.mark.parametrize("flag", ["--status", "-s"])
def test_spec_task_list_review(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    flag: str,
) -> None:
    _spec_task(["list", flag, "review"], monkeypatch)
    out = capsys.readouterr().out
    assert "TASK-001" in out
    assert "TASK-002" not in out


def test_spec_runner_task_list_todo_still_works(
    project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _spec_runner(["task", "list", "--status", "todo"])
    out = capsys.readouterr().out
    assert "TASK-002" in out
    assert "TASK-001" not in out


def test_spec_runner_unknown_status_is_refused(
    project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as raised:
        main(["task", "list", "--status", "nonsense"])
    assert raised.value.code == 2
    assert "invalid choice: 'nonsense'" in capsys.readouterr().err


def test_spec_task_unknown_status_is_refused(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(SystemExit) as raised:
        _spec_task(["list", "--status", "nonsense"], monkeypatch)
    assert raised.value.code == 2
    assert "invalid choice: 'nonsense'" in capsys.readouterr().err
