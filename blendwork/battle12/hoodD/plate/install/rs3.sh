set -e
cd /home/claude/deliver195/native12; S=credna-plate-9eur_jzs
bash /home/claude/deliver195/native12/credna-chain/export.sh 2>&1 | tail -4
[ "$(cat latest.txt)" = $S ]
for n in latest.txt romfs.csv; do cp -p $n $S/superseded-$n; cp -p $S/before-$n $n; done
cp -p manifest.csv $S/superseded-manifest.csv; cp -p $S/before-manifest.csv manifest.csv
cat latest.txt; sha256sum manifest.csv | cut -c1-16
cd /home/claude/native12 && PYTHONMALLOC=malloc taskset -c 0,1 python3 -B stage_credna_plate.py demoground-d7khqn6o 2>&1 | tail -3
