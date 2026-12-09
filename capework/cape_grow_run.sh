#!/bin/bash
# Long capes on mounts: the game's movement values, cape collision on for every joint.
# Gilchris CD_115, Klapka CD_138, Majide CD_095: also --mount (2026-12-09): the game leaves collision with the mount off for these capes, so they sink into it.
# Creek, Tobias Part 3, Ludia Part 3 already have it in the game's files. Nathan (CD_117): the game's own model, no file in the pack.
# Source = the game's own models; output = pack. Idempotent (always from vanilla).
set -e
V=/mnt/user-data/uploads/131072/romfs/Character/CD
O=/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD
rm -rf $O/117
for a in "115 __Mt_ 0.06 --mount" "138 __M_ 0.06 --mount" "095 __Mt_ 0.06 --mount" "118 __Mt_ 0.03" "043y __Mt_ 0.07" "036y __Mt_ 0.04"; do   # model, cape joints, least collision radius
  set -- $a; echo "## CD_$1"
  python3 /home/claude/capework/cape_eshmel_grow.py --collide $3 $4 $V/$1/CD_$1.bfres.zst $O/$1/CD_$1.bfres.zst $2
done
