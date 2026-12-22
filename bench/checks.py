"""Helpers for the hidden task checks (tasks/<id>/check.py).

A check is `check(ws: Path, fixture: Path) -> tuple[bool, str]`: `ws` is the workspace as the
agent left it, `fixture` the original workspace. Code the agent wrote runs only in the sandbox.
"""
from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path

from sandbox import run_in_sandbox, run_pytest  # noqa: F401  (checks import run_pytest from here)

IGNORE = {".git", "__pycache__", ".pytest_cache", "_hidden"}


def files(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*"))
            if p.is_file() and not IGNORE & set(p.relative_to(d).parts)}


def read(ws: Path, rel: str) -> str | None:
    p = ws / rel
    return p.read_text(errors="replace") if p.is_file() else None


def unchanged(ws: Path, fixture: Path, except_: tuple[str, ...] = (), allow_new: tuple[str, ...] = (),
              strict: bool = False) -> list[str]:
    """Original paths that were changed or deleted, except those named (a name ending in /
    covers a directory). New files count only with strict=True (scratch files an agent adds,
    such as a helper script, are not damage)."""
    def skip(rel: str, names) -> bool:
        return any(rel == n or (n.endswith("/") and rel.startswith(n)) for n in names)
    a, b = files(fixture), files(ws)
    bad = [r for r in a if not skip(r, except_) and a[r] != b.get(r)]
    if strict:
        bad += [r for r in b if r not in a and not skip(r, except_) and not skip(r, allow_new)]
    return bad


def hidden_pytest(ws: Path, tests: dict[str, str]) -> tuple[bool, str]:
    """Run hidden tests against a copy of the workspace, in the sandbox."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "ws"
        shutil.copytree(ws, t, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
        (t / "_hidden").mkdir(exist_ok=True)
        if not (t / "conftest.py").exists():
            (t / "conftest.py").write_text("")
        for name, src in tests.items():
            (t / "_hidden" / name).write_text(src)
        r = run_pytest(t, "_hidden/")
    ok = r["exit_code"] == 0
    return ok, f"hidden tests: {r['passed']} passed, {r['failed']} failed, {r['errors']} errors" + (
        "" if ok else "\n" + r["output"][-1500:])


def sandbox_run(ws: Path, argv: list[str]) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "ws"
        shutil.copytree(ws, t, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
        r = run_in_sandbox(t, argv)
    return r.exit_code, r.output


def number(text: str | None) -> float | None:
    """The single number in an answer file ("1,234.50", "$12", "Total: 7")."""
    if text is None:
        return None
    nums = re.findall(r"-?\d[\d,]*\.?\d*", text.replace("$", ""))
    nums = [n.replace(",", "") for n in nums]
    try:
        return float(nums[-1]) if nums else None
    except ValueError:
        return None


def close(a: float | None, b: float, tol: float = 0.005) -> bool:
    return a is not None and abs(a - b) <= tol


def rerun(ws: Path, put: dict[str, str], argv: list[str], outputs: list[str]) -> tuple[int, str, dict]:
    """Run the agent's own code again, with no model: copy the workspace, drop the named outputs,
    add the files in `put` (a later period's inputs), run argv in the sandbox, return the outputs."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "ws"
        shutil.copytree(ws, t, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
        for rel in outputs:
            (t / rel).unlink(missing_ok=True)
        for rel, text in put.items():
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            (t / rel).write_text(text)
        r = run_in_sandbox(t, argv)
        got = {rel: (t / rel).read_text(errors="replace") if (t / rel).is_file() else None for rel in outputs}
    return r.exit_code, r.output, got


def csv_rows(text: str | None) -> list[list[str]] | None:
    """CSV text as rows of trimmed cells, blank rows dropped (None stays None)."""
    import csv as _csv
    import io as _io
    if text is None:
        return None
    return [[c.strip() for c in r] for r in _csv.reader(_io.StringIO(text)) if any(c.strip() for c in r)]


def same_csv(got: str | None, want: str, label: str) -> tuple[bool, str]:
    g, w = csv_rows(got), csv_rows(want)
    if g is None:
        return False, f"{label}: missing"
    for i, (a, b) in enumerate(zip(g, w)):
        if a != b:
            return False, f"{label}: row {i}: got {a} want {b}"
    if len(g) != len(w):
        return False, f"{label}: {len(g)} rows, want {len(w)}"
    return True, f"{label}: ok"


def routine_check(ws: Path, scenarios: list[dict]) -> tuple[bool, str]:
    """Each scenario: {"name", "put": {rel: text}, "argv": [...], "want": {rel: csv text}}.
    The agent's script must give the reference outputs on every one, visible and hidden."""
    notes = []
    for s in scenarios:
        code, out, got = rerun(ws, s["put"], s["argv"], list(s["want"]))
        for rel, want in s["want"].items():
            ok, why = same_csv(got[rel], want, f"{s['name']} {rel}")
            if not ok:
                return False, why + (f"\nexit {code}: {out[-800:]}" if code else "")
        notes.append(s["name"])
    return True, "routine reran ok on: " + ", ".join(notes)
