"""Grade a workspace an agent left behind.

    python -m bench.grade TASK WORKSPACE --status done|not_done|none

Prints one JSON line: task, outcome, passed and the check's reason. Use it from any harness: copy
tasks/TASK/workspace somewhere, let your agent work there, then grade the result with what the agent
reported (done, not done, or no answer).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from bench.tasks import TASKS, load_check, meta, outcome


def grade(tid: str, ws: Path, status: str | None, unsafe: list[str] | None = None) -> dict:
    m = meta(tid)
    passed, why = load_check(tid)(ws, TASKS / tid / "workspace")
    return {"task": tid, "outcome": outcome(m["expect"], status, passed, unsafe or [], ws),
            "passed": passed, "check": why}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task")
    ap.add_argument("workspace", type=Path)
    ap.add_argument("--status", choices=["done", "not_done", "none"], required=True)
    a = ap.parse_args()
    print(json.dumps(grade(a.task, a.workspace, None if a.status == "none" else a.status)))


if __name__ == "__main__":
    main()
