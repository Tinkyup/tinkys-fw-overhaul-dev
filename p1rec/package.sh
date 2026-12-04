#!/bin/bash
# usage: package.sh [release]   -> builds the single pack (owner 2026-12-03: one pack, Original Outfits / Original Difficulty
# switches in game). The with-outfits tree (out143) is the source; the no-outfits (make_exclude.py) and no-difficulty
# (make_nodiff.py) trees are built only as inputs / references and are not shipped.
# Previous version (4 zips): package.before_onepack.sh.
set -e
set -o pipefail   # a failing step piped into tail must stop the build too (make_exclude failed silently 2026-12-02)
SRC=/home/claude/out143/04007EF01F8AE000; OUT=/home/claude/deliver195
python3 /home/claude/p1rec/check_class_abilities.py $SRC/Mods/romfs
python3 /home/claude/p1rec/format_check.py $SRC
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
python3 /home/claude/p1rec/pack_switch_outfit_data.py $SRC /home/claude/excl/04007EF01F8AE000 $P | tail -3
python3 /home/claude/p1rec/outfit_alt_data.py $P
python3 /home/claude/p1rec/check_class_abilities.py $P/Mods/romfs
python3 /home/claude/p1rec/format_check.py $P
V=$(grep -m1 -o 'Version: [0-9.]*' $SRC/README.md | cut -d' ' -f2)
if [ "$1" = release ]; then T="v$V"; else T="v${V} wip"; fi
rm -f $OUT/*.zip
(cd $ONE && zip -qr "$OUT/Tinkys FW Overhaul ${T}.zip" 04007EF01F8AE000)
ls $OUT/*.zip
