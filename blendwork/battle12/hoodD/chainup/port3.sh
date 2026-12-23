set -eo pipefail
cd /home/claude/deliver195/native12/credna-up; C=/home/claude/blendwork/battle12/Credna.blend; BL="taskset -c 26,27 blender -b --factory-startup --disable-autoexec"
cp q4.blend $C
ROBE='Credna • Original • CD_006_Dress' DZ=0.015 FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0 MIRROR=1 $BL $C --python up.py 2>&1 | grep -E "mirror check pieces 117|UP saved|Error|Trace"
$BL $C --python img.py 2>&1 | grep IMG | head -2
$BL $C --python ../credna-plate/dump.py -- $PWD/port2.npz 2>&1 | grep DUMP; python3 cmp3.py
bash ../credna-chain/export.sh 2>&1 | tee export2.log | tail -8
