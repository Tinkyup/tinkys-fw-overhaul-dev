#!/bin/bash
# Owner 2026-12-03: copy the game's own battle-map scripts (update 131072, romfs/Script/bmap) into the private repo so cloud
# sessions can read them (boss HP-stock report). Run on the PC in WSL from anywhere:
#   wsl -d Ubuntu -- bash /home/claude/p1rec/copy_vanilla_bmap.sh
# Reads the dump only (never writes there); commits and pushes van_script/bmap to origin main.
set -euo pipefail
SRC=/mnt/user-data/uploads/131072/romfs/Script/bmap
DST=/home/claude/van_script/bmap
[ -d "$SRC" ] || { echo "not found: $SRC"; exit 1; }
cd /home/claude
git pull -q origin main
mkdir -p "$DST"
cp -p "$SRC"/* "$DST"/
echo "copied $(ls "$DST" | wc -l) files, $(du -sh "$DST" | cut -f1)"
git add van_script/bmap
git commit -q -m "Vanilla battle-map scripts (update 131072 romfs/Script/bmap) for reference" || echo "nothing new to commit"
git push -q origin HEAD:main
echo "pushed"
