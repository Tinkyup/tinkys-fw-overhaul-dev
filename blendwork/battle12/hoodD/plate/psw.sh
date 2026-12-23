cd /home/claude/deliver195/native12/credna-snug; B=${B:-p16j}; OUTF=${OUTF:-psw_$B.log}
run(){ for c in $(sed -n "$1~6p" clips.txt); do BACK=9,1.15,9 CLIP=$c EVERY=1 taskset -c $2 blender -b --factory-startup --disable-autoexec $B.blend --python plate_sink.py 2>&1 | grep -E "^PLATE|Error|Trace"; done; }
run 1 2 > pw1.log & run 2 3 > pw2.log & run 3 4 > pw3.log & run 4 5 > pw4.log & run 5 6 > pw5.log & run 6 7 > pw6.log & wait
cat pw[1-6].log > $OUTF; echo done $(wc -l < $OUTF)
