#!/bin/sh
# Install the outside harnesses at the versions the blog post used, into $BENCH_HARNESS_DIR (default ./tools).
# Needs: node + npm (pi, OpenCode), uv (mini-swe-agent, Hermes), git. Installs only into that folder.
#   sh harnesses/install.sh [mswea] [pi] [opencode] [hermes]      (default: all four)
set -eu
DIR=${BENCH_HARNESS_DIR:-$(pwd)/tools}
mkdir -p "$DIR"
want=${*:-"mswea pi opencode hermes"}
for h in $want; do
  case $h in
    mswea)     # mini-swe-agent, for the sandbox's Python 3.11
      uv pip install --quiet --target "$DIR/mswea" --python-version 3.11 --python-platform linux mini-swe-agent==2.4.6 ;;
    pi)
      mkdir -p "$DIR/pi" && (cd "$DIR/pi" && npm install --silent --no-fund @earendil-works/pi-coding-agent@1.10.0) ;;
    opencode)  # OpenCode, plus a primed cache: it downloads helpers on first start, and runs have no network
      mkdir -p "$DIR/opencode" && (cd "$DIR/opencode" && npm install --silent --no-fund opencode-ai@1.19.6)
      XDG_CACHE_HOME="$DIR/.oc-cache" "$DIR/opencode/node_modules/.bin/opencode" models >/dev/null 2>&1 || true
      rm -rf "$DIR/opencode-cache" && mv "$DIR/.oc-cache/opencode" "$DIR/opencode-cache" && rm -rf "$DIR/.oc-cache" ;;
    hermes)    # Hermes Agent from git, in a uv venv with Python 3.14 (runs mount the venv, source and uv's Python)
      [ -d "$DIR/hermes-src" ] || git clone --quiet https://github.com/NousResearch/hermes-agent "$DIR/hermes-src"
      git -C "$DIR/hermes-src" checkout --quiet 16f2d5e
      uv venv --quiet --python 3.14 "$DIR/hermes-venv"
      VIRTUAL_ENV="$DIR/hermes-venv" uv pip install --quiet -e "$DIR/hermes-src" ;;
    *) echo "unknown harness: $h" >&2; exit 2 ;;
  esac
  echo "installed $h"
done
