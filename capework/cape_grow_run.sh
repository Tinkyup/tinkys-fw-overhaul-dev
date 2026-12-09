#!/bin/bash
# Owner 2026-12-08: the Gilchris batch uses the mount fix (armour_col.py) instead of Eshmel's cape values.
# Gilchris (CD_115) and Nathan (CD_117): the game's own models, so no file in the pack.
# Klapka, Majide, Creek, Tobias Part 3, Ludia Part 3 (2026-12-09): the game's cape values, only collision switched on (off in the game's files, fully or in part).
# Source = the game's own models; output = pack. Idempotent (always from vanilla).
set -e
V=/mnt/user-data/uploads/131072/romfs/Character/CD
O=/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD
rm -rf $O/115 $O/117
for a in "138 __M_ 0.03" "095 __Mt_ 0.03" "118 __Mt_ 0.03" "043y __Mt_ 0.07" "036y __Mt_ 0.04"; do   # model, cape joints, least collision radius
  set -- $a; echo "## CD_$1"
  python3 /home/claude/capework/cape_eshmel_grow.py --collide $3 $V/$1/CD_$1.bfres.zst $O/$1/CD_$1.bfres.zst $2
done
