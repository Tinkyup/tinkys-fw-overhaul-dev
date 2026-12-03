#!/bin/bash
# usage: package.sh [release]   -> builds both zips; with "release" the names carry the version from README
set -e
set -o pipefail   # a failing step piped into tail must stop the build too (make_exclude failed silently 2026-12-02)
SRC=/home/claude/out143/04007EF01F8AE000; OUT=/home/claude/deliver195
python3 /home/claude/p1rec/check_class_abilities.py $SRC/Mods/romfs
python3 /home/claude/p1rec/format_check.py $SRC
python3 /home/claude/p1rec/make_exclude.py $SRC /home/claude/excl/04007EF01F8AE000 | tail -1
python3 /home/claude/p1rec/format_check.py /home/claude/excl/04007EF01F8AE000
V=$(grep -m1 -o 'Version: [0-9.]*' $SRC/README.md | cut -d' ' -f2)
if [ "$1" = release ]; then T="v$V"; else T="v${V} wip"; fi
rm -f $OUT/*.zip
(cd /home/claude/out143 && zip -qr "$OUT/Tinkys FW Overhaul ${T} with outfits.zip" 04007EF01F8AE000)
(cd /home/claude/excl && zip -qr "$OUT/Tinkys FW Overhaul ${T} no outfits.zip" 04007EF01F8AE000)
ls $OUT
# no-difficulty versions (make_nodiff.py): same two trees without the Hard buff, enemy skills, 12-enemy skirmishes
ND=/home/claude/nodiff; rm -rf $ND; mkdir -p $ND/w $ND/n
cp -r $SRC $ND/w/; cp -r /home/claude/excl/04007EF01F8AE000 $ND/n/
python3 /home/claude/p1rec/make_nodiff.py $ND/w/04007EF01F8AE000 > $ND/w.log; python3 /home/claude/p1rec/make_nodiff.py $ND/n/04007EF01F8AE000 > $ND/n.log
python3 /home/claude/p1rec/format_check.py $ND/w/04007EF01F8AE000; python3 /home/claude/p1rec/format_check.py $ND/n/04007EF01F8AE000
(cd $ND/w && zip -qr "$OUT/Tinkys FW Overhaul ${T} with outfits no difficulty changes.zip" 04007EF01F8AE000)
(cd $ND/n && zip -qr "$OUT/Tinkys FW Overhaul ${T} no outfits no difficulty changes.zip" 04007EF01F8AE000)
ls $OUT/*.zip
