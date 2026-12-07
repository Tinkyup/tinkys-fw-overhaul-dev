#!/bin/bash
# Owner 2026-12-07 ("option 1"): after each build, copy the built pack (onepack, the zip's content) into the owner's
# ObeliskChamber mods folder. Copies only files that differ; never deletes anything there (the owner's own folders stay).
# Prints the copied files and whether "Set up" must run again (any exefs file changed).
set -e
SRC=/home/claude/onepack/04007EF01F8AE000
DST="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods"
[ -d "$SRC" ] || { echo "no build in $SRC: run package.sh first"; exit 1; }
[ -d "$DST" ] || { echo "mods folder not found: $DST"; exit 1; }
n=0; setup=0
while IFS= read -r -d '' f; do
  r="${f#$SRC/}"
  if ! cmp -s "$f" "$DST/$r"; then
    mkdir -p "$(dirname "$DST/$r")"; cp "$f" "$DST/$r"; echo "copied: $r"; n=$((n+1))
    case "$r" in */exefs/*) setup=1;; esac
  fi
done < <(find "$SRC" -type f -print0)
echo "files copied: $n"
if [ $setup = 1 ]; then echo "SETUP NEEDED: exefs changed, run Set up again"; else echo "no exefs change: Set up not needed"; fi
