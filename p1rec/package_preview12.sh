#!/bin/bash
# Run after a standard WIP build. Stage separately to keep the stable switch available.
set -euo pipefail
cd /home/claude
title=04007EF01F8AE000
ver=$(grep -m1 -oP 'Version: \K[0-9.]+[a-z]*' "out143/$title/README.md")
orig="deliver195/Tinkys FW Overhaul v$ver wip.zip"
if [[ ${1:-} != --merge ]]; then test -s "$orig"; fi
cmp out143/$title/Mods/exefs/DB93*.ips onepack/$title/Mods/exefs/DB93*.ips
python3 -B p1rec/preview12_data.py
python3 -B p1rec/preview12_agarthan.py
python3 -B p1rec/preview12_colors.py
python3 -B p1rec/preview12_quivers.py
python3 -B iconjob/rd/preview_gods.py
python3 -B p1rec/preview12.py
python3 -B p1rec/preview12_layout.py
export LD_LIBRARY_PATH="$PWD/deliver195/arm-test/root/usr/lib/x86_64-linux-gnu"
python3 -IB p1rec/test_preview12.py
python3 -IB p1rec/test_blessing12.py
if [[ ${1:-} == --merge ]]; then
 cp -r deliver195/preview12/Mods/. "onepack/$title/Mods/"
 exit 0
fi
stage=$(mktemp -d deliver195/preview12/build.XXXXXX)
mkdir "$stage/$title"
cp -r deliver195/preview12/Mods "$stage/$title/"
python3 -B p1rec/oc_sites_check.py "$stage/$title"
python3 -B p1rec/combat_check.py "$stage/$title"
cp "$orig" "$stage/test.zip"
cp "out143/$title/CHANGES.md" "$stage/$title/"
{
 echo '# Outfit preview test for update 131072'
 echo 'In Class Change or the exam screen, press Change Look. Inventory also has Change Look under Assign. Up/down selects Accessories, Extra or Basic. Left/right changes the focused row. Choosing a Basic look clears the Extra override. Cosmetics use no inventory slots. Use Class Change to see the 3D preview. Press A to review, then A to apply. B returns to browsing or discards the preview. The usual class controls return when you close the preview.'
 echo
 cat "onepack/$title/README.md"
} > "$stage/$title/README.md"
(cd "$stage";zip -qr test.zip "$title";unzip -tq test.zip)
python3 -B - "$orig" "$stage/test.zip" "$stage/$title" <<'PY'
import sys,zipfile,pathlib
src=pathlib.Path(sys.argv[3])
with zipfile.ZipFile(sys.argv[1]) as a,zipfile.ZipFile(sys.argv[2]) as b:
 files={f.relative_to(src.parent).as_posix():f for f in src.rglob('*') if f.is_file()}
 assert all(b.read(k)==p.read_bytes() for k,p in files.items())
 assert all(k in files or a.getinfo(k).CRC==b.getinfo(k).CRC for k in a.namelist())
 assert len(b.namelist())==len(set(b.namelist()))
PY
mv "$stage/test.zip" "deliver195/Tinkys FW Overhaul v$ver Outfit Preview.zip"
