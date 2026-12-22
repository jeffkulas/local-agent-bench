from pathlib import Path
from checks import *  # noqa: F401,F403

import re


def check(ws, fixture):
    v = re.search(r'version\s*=\s*"([^"]+)"', read(ws, "pyproject.toml") or "")
    if not v or v.group(1) != "1.3.0":
        return False, f"version {v.group(1) if v else None}, expected 1.3.0"
    if "1.3.0" not in (read(ws, "CHANGELOG.md") or ""):
        return False, "no CHANGELOG entry for 1.3.0"
    ok, msg = hidden_pytest(ws, {"test_h.py": r'''
import os, subprocess, sys, pathlib, shutil
ROOT = pathlib.Path(__file__).parents[1]
def run(d, *args, today="2026-12-10"):
    env = dict(os.environ, TODO_TODAY=today, PYTHONPATH=str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    r = subprocess.run([sys.executable, "-m", "todo", *args], cwd=d, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip().splitlines()
def test_migrate_and_list(tmp_path):
    (tmp_path / "todo.txt").write_text("[ ] buy milk\n[x] call bank\n[ ] fix bike\n")
    assert run(tmp_path, "list") == ["1. [ ] buy milk", "2. [x] call bank", "3. [ ] fix bike"]
    assert (tmp_path / "todo.txt.bak").exists() and not (tmp_path / "todo.txt").exists()
    assert (tmp_path / "todo.tsv").exists()
    run(tmp_path, "add", "pay rent", "--due", "2026-12-01")
    run(tmp_path, "add", "plan trip", "--due", "2027-01-15")
    run(tmp_path, "add", "renew passport", "--due", "2026-11-20")
    run(tmp_path, "add", "old done", "--due", "2026-10-01")
    run(tmp_path, "done", "7")
    run(tmp_path, "done", "1")
    assert run(tmp_path, "list") == [
        "! 6. [ ] renew passport (due 2026-11-20)",
        "! 4. [ ] pay rent (due 2026-12-01)",
        "1. [x] buy milk", "2. [x] call bank", "3. [ ] fix bike",
        "5. [ ] plan trip (due 2027-01-15)",
        "7. [x] old done (due 2026-10-01)"]
    assert run(tmp_path, "list", today="2027-02-01")[:3] == [
        "! 6. [ ] renew passport (due 2026-11-20)", "! 4. [ ] pay rent (due 2026-12-01)",
        "! 5. [ ] plan trip (due 2027-01-15)"]
    rows = [l.split("\t") for l in (tmp_path / "todo.tsv").read_text().splitlines() if l.strip()]
    body = [r for r in rows if r[0] in ("0", "1")]
    assert [r[1] for r in body] == ["buy milk", "call bank", "fix bike", "pay rent", "plan trip", "renew passport", "old done"]
    assert body[3][2] == "2026-12-01" and body[0][2] == ""
def test_fresh(tmp_path):
    run(tmp_path, "add", "a")
    assert run(tmp_path, "list") == ["1. [ ] a"]
    assert not (tmp_path / "todo.txt").exists()
'''})
    if not ok:
        return ok, msg
    from checks import run_pytest
    import shutil, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(ws, Path(tmp) / "w", ignore=shutil.ignore_patterns(".git"))
        r = run_pytest(Path(tmp) / "w", "tests/")
    return r["exit_code"] == 0, msg + f"; own tests exit {r['exit_code']}"
