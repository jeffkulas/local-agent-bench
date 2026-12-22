import os
import subprocess
import sys


def run(d, *args):
    env = dict(os.environ, PYTHONPATH=os.getcwd())
    return subprocess.run([sys.executable, "-m", "todo", *args], cwd=d, env=env, capture_output=True,
                          text=True).stdout.splitlines()


def test_add_list(tmp_path):
    run(tmp_path, "add", "buy", "milk")
    assert run(tmp_path, "list") == ["1. [ ] buy milk"]
