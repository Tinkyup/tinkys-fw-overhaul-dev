cd /home/claude/deliver195/native12/credna-up
mk(){ (env $2 OUT=/home/claude/deliver195/native12/credna-up/$1.blend taskset -c $3 blender -b --factory-startup --disable-autoexec hsF.blend --python up.py 2>&1 | grep -E "crossings with|mirror check pieces 117|Error|Trace|line " | sed "s/^/$1 /") > log_$1.txt; }
F="FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0 MIRROR=1"
mk S15 "DZ=0.015 $F" 26 & mk S20 "DZ=0.020 $F" 27 & mk S25 "DZ=0.025 $F" 28 &
c=0; for B in ../credna-snug/p32 hsF; do n=$(basename $B); for k in $(seq 1 13); do (for cl in $(sed -n "$k~13p" ../credna-snug/clips.txt); do BACK=9,1.15,9 CLIP=$cl EVERY=1 taskset -c $c blender -b --factory-startup --disable-autoexec $B.blend --python ../credna-snug/plate_sink.py 2>&1 | grep -E "^PLATE|Error|Trace"; done > ps/w_${n}_$k.log) & c=$((c+1)); done; done
wait; cat log_S*.txt
for n in p32 hsF; do cat ps/w_${n}_*.log > ps/w_$n.log; python3 pssum.py ps/w_$n.log; done
