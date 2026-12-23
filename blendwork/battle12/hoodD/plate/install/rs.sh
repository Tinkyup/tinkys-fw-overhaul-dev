cd /home/claude/deliver195/native12; S=credna-plate-wjjktvax
cat $S/before-latest.txt; sha256sum $S/before-manifest.csv manifest.csv romfs.csv $S/before-romfs.csv $S/preview-romfs.csv | cut -c1-20
