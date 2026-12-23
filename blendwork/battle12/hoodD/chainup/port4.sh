set -eo pipefail
cd /home/claude/deliver195/native12/credna-up; C=/home/claude/blendwork/battle12/Credna.blend; BL="taskset -c 26,27 blender -b --factory-startup --disable-autoexec"
$BL before/Credna.blend --python img.py 2>&1 | grep IMG > img_before.txt
$BL $C --python fiximg.py 2>&1 | grep FIXIMG
$BL $C --python img.py 2>&1 | grep IMG > img_after.txt; diff img_before.txt img_after.txt && echo images same as before
$BL $C --python ../credna-plate/dump.py -- $PWD/port2.npz 2>&1 | grep DUMP; python3 cmp3.py
bash ../credna-chain/export.sh 2>&1 | tee export2.log | grep -E "Error|exported|bfres|triangles"
