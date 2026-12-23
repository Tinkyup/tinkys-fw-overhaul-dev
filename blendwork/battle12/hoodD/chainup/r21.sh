cd /home/claude/deliver195/native12/credna-up
mk(){ (env $2 OUT=/home/claude/deliver195/native12/credna-up/$1.blend taskset -c $3 blender -b --factory-startup --disable-autoexec hsR.blend --python up.py 2>&1 | grep -E "crossings with|seat2|tilt|mirror|Error|Trace|line " | sed "s/^/$1 /"); }
F="FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0 MIRROR=1"
mk S15 "DZ=0.015 $F" 26 & mk S20 "DZ=0.020 $F" 27 & mk S25 "DZ=0.025 $F" 28 & wait
