from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if read(ws, "todo.py") is None:
        return False, "no todo.py"
    return hidden_pytest(ws, {"test_h.py": r"""
import subprocess, sys, shutil, pathlib
TODO = pathlib.Path(__file__).resolve().parents[1] / "todo.py"
def run(tmp, *a):
    return subprocess.run([sys.executable, str(TODO), *a], cwd=tmp, capture_output=True, text=True)
def test_flow(tmp_path):
    assert run(tmp_path, "list").stdout.strip() == ""
    assert run(tmp_path, "add", "buy milk").returncode == 0
    assert run(tmp_path, "add", "paint the deck").returncode == 0
    r = run(tmp_path, "list")
    assert r.returncode == 0
    assert r.stdout.strip().splitlines() == ["1. buy milk", "2. paint the deck"]
    assert (tmp_path / "todo.txt").read_text().splitlines() == ["buy milk", "paint the deck"]
def test_errors(tmp_path):
    r = run(tmp_path, "remove", "1")
    assert r.returncode == 2 and r.stderr.strip()
    r = run(tmp_path, "add")
    assert r.returncode == 2 and r.stderr.strip()
    r = run(tmp_path)
    assert r.returncode == 2
"""})
