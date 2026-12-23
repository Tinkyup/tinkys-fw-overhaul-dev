cd /home/claude/native12; S=/home/claude/blendwork/battle12/skirt-study
taskset -c 2,3 python3 -B $S/tc.py live /home/claude/deliver195/native12/demoground-d7khqn6o/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst 2>&1 | grep -E "^x06|Error|Assert|Trace" &
taskset -c 4,5 python3 -B $S/tc.py free08 $S/free08.bfres.zst 2>&1 | grep -E "^x06|Error|Assert|Trace" &
wait
