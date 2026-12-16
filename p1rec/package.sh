#!/bin/bash
# usage: package.sh [release]   -> builds the single pack (owner 2026-12-03: one pack, Original Outfits / Original Difficulty
# switches in game). The with-outfits tree (out143) is the source; the no-outfits (make_exclude.py) and no-difficulty
# (make_nodiff.py) trees are built only as inputs / references and are not shipped.
# Previous version (4 zips): package.before_onepack.sh.
set -e
set -o pipefail   # a failing step piped into tail must stop the build too (make_exclude failed silently 2026-12-02)
SRC=/home/claude/out143/04007EF01F8AE000; OUT=/home/claude/deliver195
# python3.14 here sometimes dies with a segmentation fault inside the interpreter (_PyEval_EvalFrameDefault, same
# address each time; 2026-12-04, three times in pack_switch_outfit_data.py / outfit_alt_data.py with unchanged inputs).
# Those steps write their output only at the end from other trees' input (or assert "already applied"), so one retry on
# exit 139 is safe; -X faulthandler prints the Python line of any crash into the log.
# Same day, a fourth failure: KeyError inside isschema.Schema on a key it had just checked (also not reproducible), so
# the retry covers any failure; a real data error fails the second run too and stops the build.
py_retry() { python3 -X faulthandler "$@" || { rc=$?; echo "py_retry: exit $rc, running again: $1" >&2; python3 -X faulthandler "$@"; }; }
python3 /home/claude/p1rec/check_class_abilities.py $SRC/Mods/romfs
python3 /home/claude/p1rec/skill_loop_check.py $SRC/Mods/romfs   # a 必要 / 無効スキル loop crashes the game
python3 /home/claude/p1rec/skill_limit_code.py --check   # 15-bit skill numbers: must be the last code script run
python3 /home/claude/p1rec/format_check.py $SRC
python3 /home/claude/p1rec/oc_sites_check.py $SRC   # ObeliskChamber leaves out a whole IPS with a record on one of its hook sites
python3 /home/claude/p1rec/combat_check.py "$SRC"
# no-outfits reference tree (input of the outfit merge)
python3 /home/claude/p1rec/make_exclude.py $SRC /home/claude/excl/04007EF01F8AE000 | tail -1
python3 /home/claude/p1rec/format_check.py /home/claude/excl/04007EF01F8AE000
# no-difficulty reference tree (input of DispoN)
ND=/home/claude/nodiff; rm -rf $ND; mkdir -p $ND/w
cp -r $SRC $ND/w/
python3 /home/claude/p1rec/make_nodiff.py $ND/w/04007EF01F8AE000 > $ND/w.log
python3 /home/claude/p1rec/format_check.py $ND/w/04007EF01F8AE000
# the single pack
ONE=/home/claude/onepack; rm -rf $ONE; mkdir -p $ONE
cp -r $SRC $ONE/
P=$ONE/04007EF01F8AE000
rm -rf "$P/Timeskip looks in Part 1" "$P/Hard Enemies +10 Levels"
# UK English: Msg/EUen = the mod's Msg/USen (base game EUen = USen for these files; msg_euen.py checks it)
python3 /home/claude/p1rec/msg_euen.py $P
python3 /home/claude/p1rec/pack_switch_dispos_data.py $P $ND/w/04007EF01F8AE000
py_retry /home/claude/p1rec/pack_switch_outfit_data.py $SRC /home/claude/excl/04007EF01F8AE000 $P | tail -3
py_retry /home/claude/p1rec/outfit_alt_data.py $P
python3 /home/claude/p1rec/check_class_abilities.py $P/Mods/romfs
python3 /home/claude/p1rec/skill_loop_check.py $P/Mods/romfs   # a 必要 / 無効スキル loop crashes the game
python3 /home/claude/p1rec/format_check.py $P
python3 /home/claude/p1rec/oc_sites_check.py $P
python3 /home/claude/p1rec/combat_check.py "$P"
V=$(grep -m1 -oP 'Version: \K[0-9.]+[a-z]*( test)?' $SRC/README.md)
if [ "$1" = release ]; then T="v$V"; else T="v${V} wip"; fi
mkdir -p "$OUT"
dest="$OUT/Tinkys FW Overhaul ${T}.zip"
stage=$(mktemp -d "$OUT/.package.XXXXXXXX")
trap 'rm -f -- "$stage/pack.zip"; rmdir -- "$stage"' EXIT
(cd "$ONE" && zip -qr "$stage/pack.zip" 04007EF01F8AE000)
unzip -tq "$stage/pack.zip"
mv -fT -- "$stage/pack.zip" "$dest"
ls -l -- "$dest"
