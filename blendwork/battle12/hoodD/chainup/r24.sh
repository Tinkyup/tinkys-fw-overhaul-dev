cd /home/claude/deliver195/native12/credna-up
bash hp.sh a 0.03 0.08 & bash hp.sh b 0.0 0.06 & wait
c=0; for n in a b; do for W in back:0.11,1.15,1.46 wide:9,1.15,9; do for k in $(seq 1 8); do (for cl in $(sed -n "$k~8p" ../credna-snug/clips.txt); do BACK=${W#*:} CLIP=$cl EVERY=1 taskset -c $c blender -b --factory-startup --disable-autoexec h_$n.blend --python ../credna-snug/plate_sink.py 2>&1 | grep -E "^PLATE|Error|Trace"; done > ps/${W%%:*}_${n}_$k.log) & c=$((c+1)); done; done; done; wait
for n in a b; do for w in back wide; do cat ps/${w}_${n}_*.log > ps/${w}_$n.log; python3 pssum.py ps/${w}_$n.log | head -2; done; done
