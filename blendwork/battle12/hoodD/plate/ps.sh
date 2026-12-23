cd /home/claude/deliver195/native12/credna-snug; B=${B:-p16j}; OUTF=${OUTF:-ps_$B.log}
run(){ for c in $(sed -n "$1~6p" clips.txt); do BACK=0.11,1.15,1.46 CLIP=$c EVERY=1 taskset -c $2 blender -b --factory-startup --disable-autoexec $B.blend --python plate_sink.py 2>&1 | grep -E "^PLATE|Error|Trace"; done; }
run 1 2 > ps1.log & run 2 3 > ps2.log & run 3 4 > ps3.log & run 4 5 > ps4.log & run 5 6 > ps5.log & run 6 7 > ps6.log & wait
cat ps[1-6].log > $OUTF; echo done $(wc -l < $OUTF)
