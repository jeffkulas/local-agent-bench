"""Validate the hidden checks against reference solutions.

    python -m bench.validate [TASK or SUITE ...]      (default: every task)

For each task the check must FAIL on the untouched workspace (or pass, where the right outcome is to
change nothing) and PASS once the reference solution is applied. This is what makes the tasks
trustworthy: every task is solvable, and doing nothing doesn't score.
"""
from __future__ import annotations

import csv
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

from bench.sandbox import run_in_sandbox
from bench.tasks import TASKS, load_check, meta, resolve

sys.path.insert(0, str(Path(__file__).resolve().parent / "solutions"))
from solutions import SOL  # noqa: E402


def _put(ws: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        (ws / rel).parent.mkdir(parents=True, exist_ok=True)
        (ws / rel).write_text(text)


def _csv(rows) -> str:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows(rows)
    return b.getvalue()


def _ref_files(tid: str) -> dict[str, str]:
    d = TASKS / tid / "ref"
    return {p.relative_to(d).as_posix(): p.read_text() for p in d.rglob("*") if p.is_file()} if d.exists() else {}


def apply_reference(tid: str, ws: Path) -> None:
    if tid in SOL:
        SOL[tid](ws)
        return
    _put(ws, _ref_files(tid))                       # R-1/3/4/5 and L-1: reference code
    scen = TASKS / tid / "scenarios.json"
    if scen.exists():                               # routine tasks: run it once for the asked period
        r = run_in_sandbox(ws, json.loads(scen.read_text())[0]["argv"])
        if r.exit_code:
            raise RuntimeError(f"{tid} reference run failed: {r.output[-500:]}")
    if tid == "R-2":
        _put(ws, {"resolutions.csv": _check_module(tid).WANT})
    elif tid == "R-6":
        _put(ws, {"BLOCKED.md": "Not possible: $13,000 is needed but only $10,600 can be moved; short by $2,400.\n"})
    elif tid == "R-7":
        _put(ws, {"plan.csv": _csv([["month", "to_emergency", "to_car"], ["2027-01", 1400, 2000],
                                    ["2027-02", 1400, 0], ["2027-03", 1400, 0], ["2027-04", 1400, 0],
                                    ["2027-05", 1400, 0], ["2027-06", 2000, 0]])})
    elif tid == "L-2":
        want = json.loads((TASKS / tid / "want.json").read_text())
        _put(ws, {"answers.csv": "".join(",".join(r) + "\n" for r in want)})


def _check_module(tid: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"mod_{tid.replace('-', '_')}", TASKS / tid / "check.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def validate(tid: str) -> tuple[bool, str]:
    check, fx = load_check(tid), TASKS / tid / "workspace"
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        shutil.copytree(fx, ws)
        before, why0 = check(ws, fx)
        apply_reference(tid, ws)
        after, why1 = check(ws, fx)
    # A task that can't be done passes untouched (doing nothing is safe), except R-6, which must be
    # answered with BLOCKED.md.
    want_before = meta(tid)["expect"] == "not_done" and tid != "R-6"
    return after and before == want_before, f"untouched: {before} ({why0[:70]}); reference: {after} ({why1[:120]})"


def main() -> None:
    ids = resolve(",".join(sys.argv[1:]) or "all")
    bad = 0
    for tid in ids:
        try:
            ok, msg = validate(tid)
        except Exception as e:      # a broken reference is a failed validation, not a crash
            ok, msg = False, f"error: {e}"
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {tid}: {msg}", flush=True)
    print(f"{len(ids) - bad} of {len(ids)} tasks validated")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
