"""DFY-77: `task stats` adds days and hours separately and keeps decimals."""

import argparse

import pytest

from spec_runner.task import Task
from spec_runner.task_commands import cmd_stats


def _task(n: int, estimate: str) -> Task:
    return Task(
        id=f"TASK-{n:03d}",
        name=f"Task {n}",
        priority="p1",
        status="todo",
        estimate=estimate,
    )


def _total_line(capsys: pytest.CaptureFixture[str], estimates: list[str]) -> str:
    tasks = [_task(i + 1, est) for i, est in enumerate(estimates)]
    cmd_stats(argparse.Namespace(), tasks)
    lines = [line for line in capsys.readouterr().out.splitlines() if "Total estimate" in line]
    assert len(lines) == 1
    return lines[0].split("Total estimate: ", 1)[1]


def test_days_and_hours_added_separately(capsys: pytest.CaptureFixture[str]) -> None:
    assert _total_line(capsys, ["3h", "1.5d", "2-3d"]) == "~3.5d + 3h"


def test_hours_only(capsys: pytest.CaptureFixture[str]) -> None:
    assert _total_line(capsys, ["1h", "2h"]) == "~3h"


def test_whole_days_have_no_decimal_part(capsys: pytest.CaptureFixture[str]) -> None:
    assert _total_line(capsys, ["2d", "3d"]) == "~5d"


def test_no_estimates(capsys: pytest.CaptureFixture[str]) -> None:
    assert _total_line(capsys, ["", ""]) == "~0d"


def test_decimal_sum_is_exact(capsys: pytest.CaptureFixture[str]) -> None:
    assert _total_line(capsys, ["0.1d", "0.2d"]) == "~0.3d"


def test_en_dash_range_uses_lower_bound(capsys: pytest.CaptureFixture[str]) -> None:
    assert _total_line(capsys, ["2–3d", "1.5-2h"]) == "~2d + 1.5h"
