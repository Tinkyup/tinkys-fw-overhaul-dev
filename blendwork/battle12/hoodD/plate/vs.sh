cd /home/claude/deliver195/native12/credna-snug; B=${B:-p16j}
run(){ for c in $(sed -n "$1~6p" clips.txt); do CLIP=$c EVERY=5 taskset -c $2 blender -b --factory-startup --disable-autoexec $B.blend --python vsweep.py 2>&1 | grep -E "^VS|Error|Trace"; done; }
run 1 2 > v1_$B.log & run 2 3 > v2_$B.log & run 3 4 > v3_$B.log & run 4 5 > v4_$B.log & run 5 6 > v5_$B.log & run 6 7 > v6_$B.log & wait; cat v[1-6]_$B.log > vs_$B.log; rm -f v[1-6]_$B.log; echo VSDONE $B
