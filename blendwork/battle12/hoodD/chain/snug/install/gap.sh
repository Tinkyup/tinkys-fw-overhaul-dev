cd /home/claude/deliver195/native12/credna-snug
blender -b --factory-startup --disable-autoexec ../credna-hood/blender/p16.blend --python mkj.py 2>&1 | grep -E "JOINED|Error|Trace"
run(){ for c in $(sed -n "$1~4p" clips.txt); do CLIP=$c taskset -c $2 blender -b --factory-startup --disable-autoexec p16j.blend --python chaingap5.py 2>&1 | grep -E "^LINK|Error|Trace"; done; }
run 1 4 > g1.log & run 2 5 > g2.log & run 3 6 > g3.log & run 4 7 > g4.log &
wait; cat g1.log g2.log g3.log g4.log > motion_p16j.log; python3 gapsum5.py motion_p16j.log; echo GAPDONE
