cd /home/claude/deliver195/native12/credna-snug; B=${B:-p16j}; OUTF=${OUTF:-bs_$B.log}
run(){ for c in $(sed -n "$1~6p" clips.txt); do BACK=0.2,1.1,1.6 CLIP=$c EVERY=1 taskset -c $2 blender -b --factory-startup --disable-autoexec $B.blend --python body_sink.py 2>&1 | grep -E "^BODY|Error|Trace"; done; }
run 1 2 > bs1.log & run 2 3 > bs2.log & run 3 4 > bs3.log & run 4 5 > bs4.log & run 5 6 > bs5.log & run 6 7 > bs6.log & wait
cat bs[1-6].log > $OUTF; echo done $(wc -l < $OUTF)
