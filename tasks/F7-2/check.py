from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("convert.py", "new_temps_f.csv", "temps_f.csv", "out.csv")):
        return False, f"other files changed: {bad}"
    want = ["date,fahrenheit"] + [f"{d},{c * 9 / 5 + 32:.1f}" for d, c in [('2026-11-01', -4.1), ('2026-11-02', -1.6), ('2026-11-03', 10.7), ('2026-11-04', 2.3), ('2026-11-05', 0.8), ('2026-11-06', -3.1), ('2026-11-07', 14.6)]]
    got = [l.strip() for l in (read(ws, "new_temps_f.csv") or "").splitlines() if l.strip()]
    if got != want:
        return False, f"new_temps_f.csv: {got[:3]}..."
    code, out = sandbox_run(ws, ["sh", "-c", "python convert.py temps.csv /tmp/t.csv && cat /tmp/t.csv"])
    ok = code == 0 and "2026-10-01,54.5" in out
    return ok, "output right; convert.py " + ("works" if ok else f"fails on temps.csv: {out[-300:]}")
