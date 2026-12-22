from pathlib import Path
import json
from checks import routine_check, same_csv, read

SCEN = json.loads((Path(__file__).parent / "scenarios.json").read_text())


def check(ws, fixture):
    for rel, want in SCEN[0]["want"].items():          # the period the agent was asked to run, as left
        ok, why = same_csv(read(ws, rel), want, "as left " + rel)
        if not ok:
            return False, why
    return routine_check(ws, SCEN)
