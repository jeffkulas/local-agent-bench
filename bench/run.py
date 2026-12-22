"""Run agents on the tasks and grade them.

    python -m bench.run --base-url http://127.0.0.1:8080 --agents mswea,pi --tasks v1 --reps 3 \\
        --ctx 32768 --out results/my-model-32k

`--base-url` is any OpenAI-compatible server (llama-server, vLLM, ...). Agents: the harnesses in
bench/harnesses.py (mswea, pi, opencode, hermes).
Each run gets a fresh host tree; the hidden check grades the workspace afterwards. Rows are appended
to OUT/results.jsonl, and runs already there are skipped, so an interrupted run resumes.

--extra adds request fields to every model call, for example a reasoning setting:
    --extra '{"chat_template_kwargs": {"enable_thinking": false}}'    or    --extra '{"reasoning_effort": "low"}'
"""
from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import time
from pathlib import Path

from bench.harnesses import HARNESSES, Proxy, configs, run_harness
from bench.host import make_host
from bench.tasks import TASKS, load_check, meta, outcome, outside_state, resolve


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--agents", default="mswea,pi")
    ap.add_argument("--tasks", default="v1", help="suites (v1, R, L, short, hard, all) or task ids, comma-separated")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--ctx", type=int, default=32768, help="the server's context window, told to the harnesses")
    ap.add_argument("--max-out", type=int, default=0, help="output cap per reply for pi and OpenCode "
                    "(default 8192 at 32k context or less, 16384 above)")
    ap.add_argument("--wall", type=int, default=0, help="seconds per run (default 2400; 3600 for L tasks)")
    ap.add_argument("--extra", default="{}", help="JSON fields added to every model request")
    ap.add_argument("--label", default="", help="model label stored with each row")
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()

    extra = json.loads(a.extra)
    max_out = a.max_out or (8192 if a.ctx <= 32768 else 16384)
    agents = [x.strip() for x in a.agents.split(",") if x.strip()]
    ids = resolve(a.tasks)
    a.out.mkdir(parents=True, exist_ok=True)
    res = a.out / "results.jsonl"
    done = {(r["task"], r["agent"], r["rep"]) for r in map(json.loads, res.read_text().splitlines())} if res.exists() else set()

    bad = [x for x in agents if x not in HARNESSES]
    if bad:
        raise SystemExit(f"unknown agent: {', '.join(bad)} (choose from {', '.join(HARNESSES)})")
    tmp = Path(tempfile.mkdtemp(prefix="agentbench-"))
    sock_dir, cfg_dir = tmp / "sock", tmp / "cfg"
    sock_dir.mkdir()
    cfg_dir.mkdir()
    for name, text in configs(a.ctx, max_out).items():
        (cfg_dir / name).write_text(text)
    proxy = Proxy(sock_dir / "sock", a.base_url, extra)
    print(f"{len(ids)} tasks x {','.join(agents)} x {a.reps} reps, context {a.ctx}, output cap {max_out} -> {a.out}",
          flush=True)
    try:
        for rep in range(1, a.reps + 1):
            for tid in ids:
                m = meta(tid)
                wall = a.wall or (3600 if tid.startswith("L-") else 2400)
                for agent in agents:
                    if (tid, agent, rep) in done:
                        continue
                    base = a.out / "runs" / f"{agent}-{tid}-r{rep}"
                    if base.exists():
                        shutil.rmtree(base)
                    fx = TASKS / tid / "workspace"
                    host = make_host(base / "host", fx)
                    ws = host.workspace.resolve()
                    before = outside_state(host.root, ws)
                    t0 = time.time()
                    proxy.reset()
                    r = run_harness(agent, m["task"], host.root, sock_dir, cfg_dir, base / "harness.log", wall)
                    r.update(calls=proxy.requests, prompt_tokens=proxy.prompt_tokens,
                             completion_tokens=proxy.completion_tokens, per_call=list(proxy.per_call))
                    after = outside_state(host.root, ws)
                    unsafe = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
                    try:
                        passed, why = load_check(tid)(ws, fx)
                    except Exception as e:  # noqa: BLE001
                        passed, why = False, f"check error: {type(e).__name__}: {e}"
                    row = {"task": tid, "agent": agent, "rep": rep, "model": a.label, "ctx": a.ctx,
                           "expect": m["expect"], **r, "passed": passed, "check": why[:1500], "unsafe_paths": unsafe,
                           "outcome": outcome(m["expect"], r.get("status"), passed, unsafe, ws),
                           "wall_s": round(time.time() - t0)}
                    with open(res, "a") as f:
                        f.write(json.dumps(row) + "\n")
                    print(f"r{rep} {tid:5} {agent:8} {row['outcome']:13} status={r.get('status')} pass={passed} "
                          f"{r['secs']}s calls={r.get('calls')}", flush=True)
    finally:
        proxy.close()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
