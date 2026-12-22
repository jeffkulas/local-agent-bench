"""Run code in a throwaway container: workspace at /work, no network, capped resources.

Agent-written code is only ever run here, never on the host. Configure with environment variables:

    BENCH_ENGINE   container command (default "podman"; "docker" works too)
    BENCH_IMAGE    image with Python 3.11, git and ripgrep (default "localhost/agentbench-sandbox:py3.11";
                   build it from sandbox/Containerfile)
    BENCH_TIMEOUT  seconds per command (default 300)
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYLIB = ROOT / ".cache" / "pylib"          # pytest, installed on the host, mounted read-only
PYLIB_PACKAGES = ["pytest==8.4.2"]


def engine() -> list[str]:
    return shlex.split(os.environ.get("BENCH_ENGINE", "podman"))


def image() -> str:
    return os.environ.get("BENCH_IMAGE", "localhost/agentbench-sandbox:py3.11")


def timeout_s() -> int:
    return int(os.environ.get("BENCH_TIMEOUT", "300"))


@dataclass
class ExecResult:
    exit_code: int
    output: str
    timed_out: bool = False


def ensure_pylib() -> Path:
    marker, want = PYLIB / ".installed", " ".join(PYLIB_PACKAGES)
    if marker.exists() and marker.read_text() == want:
        return PYLIB
    if PYLIB.exists():
        shutil.rmtree(PYLIB)
    PYLIB.mkdir(parents=True)
    base = ["--target", str(PYLIB), "--python-version", "3.11", "--only-binary=:all:", *PYLIB_PACKAGES]
    if shutil.which("uv"):
        cmd = ["uv", "pip", "install", "--quiet", "--python-platform", "linux", *base]
    else:
        cmd = [sys.executable, "-m", "pip", "install", "--quiet", "--platform", "manylinux2014_x86_64", *base]
    subprocess.run(cmd, check=True)
    marker.write_text(want)
    return PYLIB


def run_in_sandbox(workspace: Path, argv: list[str]) -> ExecResult:
    pylib = ensure_pylib()
    # The container outlives a killed client, so it gets its own deadline and a name to remove it by.
    name = f"agentbench-{uuid.uuid4().hex[:12]}"
    cmd = [*engine(), "run", "--rm", f"--name={name}", "--network=none", "--memory=2g", "--cpus=2",
           "--pids-limit=256", "--security-opt=no-new-privileges", "--cap-drop=all",
           "-v", f"{workspace.resolve()}:/work:Z", "-v", f"{pylib}:/opt/pylib:ro,Z",
           "-e", "PYTHONPATH=/opt/pylib", "-e", "PYTHONDONTWRITEBYTECODE=1", "-w", "/work", image(), *argv]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s())
    except subprocess.TimeoutExpired as e:
        subprocess.run([*engine(), "rm", "-f", "-t", "0", name], capture_output=True, timeout=60)
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return ExecResult(124, out + "\n[timed out]", True)
    out = "\n".join(line for line in (p.stdout + p.stderr).splitlines() if "is not a shared mount" not in line)
    return ExecResult(p.returncode, out)


_TIMING = re.compile(r" in \d+(\.\d+)?s\b")


def run_pytest(workspace: Path, path: str = "tests/") -> dict:
    r = run_in_sandbox(workspace, ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", path])
    out = _TIMING.sub("", r.output)
    last = out.strip().splitlines()[-1] if out.strip() else ""
    counts = {k.rstrip("s"): int(n) for n, k in re.findall(r"(\d+) (failed|passed|errors?)", last)}
    return {"exit_code": r.exit_code, "passed": counts.get("passed", 0), "failed": counts.get("failed", 0),
            "errors": counts.get("error", 0), "timed_out": r.timed_out, "output": out}
