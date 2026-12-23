# hood+plate symmetric pipeline: TAG Y0 Y1 [BASE]
cd /home/claude/deliver195/native12/credna-up; T=$1; B=${4:-../credna-snug/p32}; BL="blender -b --factory-startup --disable-autoexec"
SIDE=R Y0=$2 Y1=$3 OUT=$PWD/h1_$T.blend $BL $B.blend --python hoodsym.py 2>&1 | grep -E "HSYM changed|lower corner|Error|Trace" | sed "s/^/$T /"
BEFORE=$PWD/bp.npz OUT=$PWD/h2_$T.blend $BL h1_$T.blend --python dressym.py 2>&1 | grep -E "DSYM left vertices set|Error|Trace" | sed "s/^/$T /"
SEEDS=3020,1323 TAGK=fw_plate_speck3 R=0.015 OUT=$PWD/h3_$T.blend $BL h2_$T.blend --python ../credna-plate/speck.py 2>&1 | grep -E "SPECK rew|Error|Trace" | sed "s/^/$T /"
VS=8776,8826 TK=0.0025 OUT=$PWD/h_$T.blend $BL h3_$T.blend --python tuckv.py 2>&1 | grep -E "TUCK|Error|Trace" | sed "s/^/$T /"
