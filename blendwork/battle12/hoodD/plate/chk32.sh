cd /home/claude/deliver195/native12/credna-snug
B=p32 bash ps.sh
B=p32 bash psw.sh
B=p32 bash bs.sh
run(){ for c in $(sed -n "$1~6p" clips.txt); do CLIP=$c taskset -c $2 blender -b --factory-startup --disable-autoexec $B.blend --python chaingap5.py 2>&1 | grep -E "^LINK|Error|Trace"; done; }
B=p32; run 1 2 > g1.log & run 2 3 > g2.log & run 3 4 > g3.log & run 4 5 > g4.log & run 5 6 > g5.log & run 6 7 > g6.log & wait; cat g[1-6].log > motion_p32.log
runs(){ for c in $(sed -n "$1~6p" clips.txt); do CLIP=$c EVERY=2 taskset -c $2 blender -b --factory-startup --disable-autoexec $B.blend --python chainsink2.py 2>&1 | grep -E "^SINK2|Error|Trace"; done; }
for b in p32; do B=$b; runs 1 2 > s1.log & runs 2 3 > s2.log & runs 3 4 > s3.log & runs 4 5 > s4.log & runs 5 6 > s5.log & runs 6 7 > s6.log & wait; cat s[1-6].log > sink_$b.log; done
B=p32 bash vs.sh
echo CHKDONE
