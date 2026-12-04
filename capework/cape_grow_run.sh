#!/bin/bash
# Owner 2026-12-04: Eshmel / CD_348a cape setup for Gilchris, Klapka, Majide, Nathan, Creek (capes clipping into mounts).
# Source = the game's own models (none of these five was in the pack before); output = pack. Idempotent (always from vanilla).
set -e
V=/mnt/user-data/uploads/131072/romfs/Character/CD
O=/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD
for a in "115 __Mt_" "138 __M_" "095 __Mt_" "117 __M" "118 __Mt_"; do
  set -- $a; echo "## CD_$1"
  python3 /home/claude/capework/cape_eshmel_grow.py $V/$1/CD_$1.bfres.zst $O/$1/CD_$1.bfres.zst $2 | tail -2
done
