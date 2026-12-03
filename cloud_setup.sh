#!/bin/bash
# One-time environment setup for a cloud (Linux) session working on this repo.
# The scripts hard-code /home/claude, so the repo checkout must be reachable there.
# Usage (from the repo root): bash cloud_setup.sh
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
if [ "$ROOT" != "/home/claude" ]; then
  if [ -e /home/claude ] && [ "$(readlink -f /home/claude)" != "$ROOT" ]; then
    echo "/home/claude exists and is not this checkout ($ROOT); fix by hand"; exit 1
  fi
  sudo ln -sfn "$ROOT" /home/claude 2>/dev/null || ln -sfn "$ROOT" /home/claude
fi
SUDO=""; [ "$(id -u)" != 0 ] && SUDO=sudo
if command -v apt-get >/dev/null; then
  $SUDO apt-get update -qq && $SUDO apt-get install -y -qq python3-numpy python3-zstandard python3-capstone zip unzip >/dev/null \
    || pip install --quiet numpy zstandard capstone
else
  pip install --quiet numpy zstandard capstone
fi
python3 -c "import numpy, zstandard, capstone; print('deps ok', numpy.__version__, zstandard.__version__, capstone.__version__)"
mkdir -p /home/claude/deliver195 /home/claude/excl
echo "ready: cd /home/claude/p1rec && bash package.sh release"
echo "note: the full game dump (/mnt/user-data/uploads/131072) is NOT in the repo; gd/x/GameData holds the vanilla tables."
