#!/bin/bash
# Owner 2026-12-08: Halvin as Battlemaster, sleeves clip. Part 3 outfit CD_054y: sleeve flaps get collision and +-20 degree
# bend limits, skirt flaps get collision. Always from the game's model; idempotent. No backup needed (no pack file before).
set -e
V=/mnt/user-data/uploads/131072/romfs/Character/CD/054y/CD_054y.bfres.zst
O=/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/054y
T=$(mktemp -d); G=/home/claude/capework/cape_eshmel_grow.py
python3 $G --collide 0.02 --limit 20 $V $T/a.bfres.zst __Gl_ __Gr_ __Hl_ __Hr_ __Il_ __Ir_ __Jl_ __Jr_
python3 $G --collide 0.02 $T/a.bfres.zst $O/CD_054y.bfres.zst __El_ __Er_ __Fl_ __Fr_
rm -r $T
