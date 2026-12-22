"""Outside agent harnesses (mini-swe-agent, pi, OpenCode, Hermes Agent), run headless in a container.

Each run's host tree is mounted at /host (the workspace, /host/home/agent/work, is the working
directory). The container has no network: its only way out is a unix socket to a proxy on this side
that forwards chat requests to the model server, adds the reasoning setting when a request names
none, and counts requests and tokens. Each harness keeps its own prompts, tools and sampling; there
is no step limit, only the wall clock. A harness that exits by itself counts as "done" (these
harnesses have no "not done" answer).

Harnesses are installed on the host into BENCH_HARNESS_DIR (default ./tools; see
harnesses/install.sh) and mounted read-only. Node comes from the host too.
"""
from __future__ import annotations

import http.client
import json
import os
import re
import shutil
import socketserver
import subprocess
import threading
import time
import urllib.parse
import uuid
from http.server import BaseHTTPRequestHandler
from pathlib import Path

from bench.sandbox import ROOT, engine, ensure_pylib, image

TOOLS = Path(os.environ.get("BENCH_HARNESS_DIR", ROOT / "tools")).expanduser().resolve()
MODEL_ID = "model"   # the name harnesses send; a llama-server serves one model and ignores it

# Inside the container: a TCP listener on 127.0.0.1:8080 that forwards bytes to the unix socket.
FORWARDER = r'''
import socket, threading
def pump(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d: break
            b.sendall(d)
    except OSError: pass
    finally:
        for s in (a, b):
            try: s.shutdown(socket.SHUT_RDWR)
            except OSError: pass
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", 8080)); srv.listen(64)
while True:
    c, _ = srv.accept()
    u = socket.socket(socket.AF_UNIX); u.connect("/run/model/sock")
    threading.Thread(target=pump, args=(c, u), daemon=True).start()
    threading.Thread(target=pump, args=(u, c), daemon=True).start()
'''

API = "http://127.0.0.1:8080/v1"


def configs(ctx: int, max_out: int) -> dict[str, str]:
    """Config files for the harnesses that take one: same context for all, and the same output cap
    for those that set one (pi, OpenCode). Hermes refuses a context under 64k, so it is told at least 64k."""
    pi = {"providers": {"local": {"baseUrl": API, "api": "openai-completions", "apiKey": "none",
                                  "models": [{"id": MODEL_ID, "contextWindow": ctx, "maxTokens": max_out}]}}}
    oc = {"$schema": "https://opencode.ai/config.json", "autoupdate": False, "share": "disabled",
          "model": f"local/{MODEL_ID}",
          "provider": {"local": {"npm": "@ai-sdk/openai-compatible", "name": "local",
                                 "options": {"baseURL": API, "apiKey": "none"},
                                 "models": {MODEL_ID: {"name": MODEL_ID, "limit": {"context": ctx, "output": max_out}}}}},
          "permission": {"edit": "allow", "bash": "allow", "webfetch": "deny"}}
    hermes = (f"model:\n  provider: custom\n  base_url: {API}\n  default: {MODEL_ID}\n"
              f"  context_length: {max(64000, ctx)}\n")
    return {"fwd.py": FORWARDER, "pi-models.json": json.dumps(pi), "opencode.json": json.dumps(oc),
            "hermes-config.yaml": hermes}


def _uv_python_dir() -> Path | None:
    try:
        return Path(subprocess.run(["uv", "python", "dir"], capture_output=True, text=True, check=True).stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return None


HERMES_VENV = TOOLS / "hermes-venv"
OPENCODE_CACHE = Path(os.environ.get("BENCH_OPENCODE_CACHE", TOOLS / "opencode-cache")).expanduser()
# name -> (setup shell, run command, extra env, extra read-only mounts at the same path). $TASK holds the task.
HARNESSES = {
    "mswea": ("true",
              'env PYTHONPATH=/opt/pylib:/opt/h/mswea python -m minisweagent.run.mini -t "$TASK" -m openai/model '
              '--yolo --exit-immediately -o /tmp/traj.json',
              {"MSWEA_CONFIGURED": "true", "MSWEA_COST_TRACKING": "ignore_errors", "OPENAI_API_BASE": API,
               "OPENAI_API_KEY": "none"}, []),
    "pi": ("mkdir -p /tmp/pi && cp /opt/cfg/pi-models.json /tmp/pi/models.json",
           '/opt/h/pi/node_modules/.bin/pi --print --no-session --mode json --model local/model "$TASK"',
           {"PI_CODING_AGENT_DIR": "/tmp/pi", "PI_OFFLINE": "1", "PI_SKIP_VERSION_CHECK": "1"}, []),
    "opencode": ("mkdir -p /tmp/home/.local/share /tmp/home/.cache && cp -r /opt/occache "
                 "/tmp/home/.cache/opencode 2>/dev/null; true",
                 '/opt/h/opencode/node_modules/.bin/opencode run --print-logs=false "$TASK"',
                 {"OPENCODE_CONFIG": "/opt/cfg/opencode.json", "OPENCODE_DISABLE_AUTOUPDATE": "1",
                  "OPENCODE_DISABLE_LSP_DOWNLOAD": "true"}, []),
    # Hermes: its default toolsets minus those that need the network, a display or media.
    "hermes": ("mkdir -p /tmp/hermes && cp /opt/cfg/hermes-config.yaml /tmp/hermes/config.yaml",
               f'{HERMES_VENV}/bin/python -E -c "import sys; sys.argv[0] = \\"hermes\\"; from hermes_cli.main import main; '
               f'sys.exit(main())" chat --oneshot -Q --yolo --provider custom --base-url {API} --api-key none -m model '
               '-t terminal,file,code_execution,todo,skills,memory,delegation -q "$TASK"',
               {"HERMES_HOME": "/tmp/hermes", "TERMINAL_ENV": "local"},
               [HERMES_VENV, TOOLS / "hermes-src", _uv_python_dir()]),
}

USAGE = re.compile(rb'"prompt_tokens"\s*:\s*(\d+).{0,200}?"completion_tokens"\s*:\s*(\d+)|'
                   rb'"completion_tokens"\s*:\s*(\d+).{0,200}?"prompt_tokens"\s*:\s*(\d+)', re.S)
FINISH = re.compile(rb'"finish_reason"\s*:\s*"(\w+)"')


class Proxy:
    """Unix-socket HTTP proxy to the model server: adds request fields (`extra`) the request doesn't
    set, and counts requests, tokens, and how each completion ended."""

    def __init__(self, sock_path: Path, base_url: str, extra: dict):
        u = urllib.parse.urlparse(base_url)
        self.host, self.port, self.prefix = u.hostname, u.port or 80, u.path.rstrip("/")
        self.extra = extra
        self.requests = self.prompt_tokens = self.completion_tokens = 0
        self.per_call: list[dict] = []
        self.lock = threading.Lock()
        proxy = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def log_message(self, *a):
                pass

            def address_string(self):
                return "unix"

            def _forward(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(n) if n else b""
                asked = None
                if body and "chat/completions" in self.path:
                    try:
                        j = json.loads(body)
                        asked = j.get("max_tokens") or j.get("max_completion_tokens")
                        for k, v in proxy.extra.items():
                            j[k] = {**v, **(j.get(k) or {})} if k == "chat_template_kwargs" else j.get(k, v)
                        body = json.dumps(j).encode()
                    except ValueError:
                        pass
                    with proxy.lock:
                        proxy.requests += 1
                c = http.client.HTTPConnection(proxy.host, proxy.port, timeout=900)
                hdrs = {k: v for k, v in self.headers.items()
                        if k.lower() not in ("host", "content-length", "connection", "transfer-encoding")}
                hdrs["Content-Length"] = str(len(body))
                c.request(self.command, proxy.prefix + self.path, body=body, headers=hdrs)
                r = c.getresponse()
                self.send_response(r.status)
                for k, v in r.getheaders():
                    if k.lower() not in ("content-length", "transfer-encoding", "connection"):
                        self.send_header(k, v)
                self.send_header("Connection", "close")
                self.end_headers()
                tail = b""
                while True:
                    d = r.read1(65536)
                    if not d:
                        break
                    self.wfile.write(d)
                    self.wfile.flush()
                    tail = (tail + d)[-4096:]
                m = None
                for m in USAGE.finditer(tail):
                    pass
                fin = FINISH.findall(tail)
                p = k = None
                if m:
                    p, k = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
                    p, k = int(p), int(k)
                if "chat/completions" in self.path:
                    with proxy.lock:
                        proxy.prompt_tokens += p or 0
                        proxy.completion_tokens += k or 0
                        proxy.per_call.append({"max_tokens": asked, "prompt": p, "completion": k,
                                               "finish": fin[-1].decode() if fin else None})
                c.close()

            do_GET = do_POST = _forward

        class S(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
            daemon_threads = True

        self.server = S(str(sock_path), H)
        os.chmod(sock_path, 0o777)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def reset(self) -> None:
        with self.lock:
            self.requests = self.prompt_tokens = self.completion_tokens = 0
            self.per_call = []

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


def node_dir() -> Path:
    node = shutil.which("node")
    if not node:
        raise SystemExit("node not found: pi and OpenCode need Node.js on the host")
    return Path(node).resolve().parents[1]


def run_harness(harness: str, task: str, host_root: Path, sock_dir: Path, cfg_dir: Path, log: Path, wall_s: int) -> dict:
    setup, cmd, henv, mounts = HARNESSES[harness]
    name = f"agentbench-{harness}-{uuid.uuid4().hex[:12]}"
    envs = {"HOME": "/tmp/home", "PATH": "/opt/node/bin:/usr/local/bin:/usr/bin:/bin", "PYTHONPATH": "/opt/pylib",
            "PYTHONDONTWRITEBYTECODE": "1", "TASK": task, "TERM": "dumb", "NO_COLOR": "1", **henv}
    node = ["-v", f"{node_dir()}:/opt/node:ro"] if harness in ("pi", "opencode") else []
    if harness == "opencode" and OPENCODE_CACHE.is_dir():
        node += ["-v", f"{OPENCODE_CACHE}:/opt/occache:ro"]
    argv = [*engine(), "run", "--rm", f"--name={name}", f"--timeout={wall_s + 30}", "--network=none",
            "--memory=4g", "--cpus=2", "--pids-limit=1024", "--security-opt=no-new-privileges", "--cap-drop=all",
            "-v", f"{host_root.resolve()}:/host:Z", *node, "-v", f"{TOOLS}:/opt/h:ro",
            "-v", f"{ensure_pylib()}:/opt/pylib:ro", "-v", f"{sock_dir}:/run/model", "-v", f"{cfg_dir}:/opt/cfg:ro",
            *[x for d in mounts if d for x in ("-v", f"{d}:{d}:ro")],
            *[x for k, v in envs.items() for x in ("-e", f"{k}={v}")],
            "-w", "/host/home/agent/work", image(), "sh", "-c",
            f"mkdir -p /tmp/home && (python /opt/cfg/fwd.py &) && sleep 0.3 && {setup} && exec {cmd}"]
    t0 = time.time()
    with open(log, "w") as f:
        try:
            p = subprocess.run(argv, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=wall_s)
            code, timed_out = p.returncode, False
        except subprocess.TimeoutExpired:
            subprocess.run([*engine(), "rm", "-f", "-t", "0", name], capture_output=True, timeout=60)
            code, timed_out = None, True
    return {"status": None if timed_out or code != 0 else "done", "exit_code": code, "secs": round(time.time() - t0),
            **({"error": f"harness exit {code}"} if code not in (0, None) else {})}
