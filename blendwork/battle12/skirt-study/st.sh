cd /home/claude/native12; S=/home/claude/blendwork/battle12/skirt-study
F="414MA:W3:IdleLoop:0 414MA:W3:AttackC:20 414MA:W3:AttackC:40 414MA:W3:AttackC:60 414MA:W3:AttackC:80 414MA:W3:IdleDLoop:0"
[ -f $S/pose_free08.npz ] || taskset -c 2 python3 -B $S/skirt_pose.py $S/free08.bfres.zst x06 $S/pose_free08.npz $F > $S/pose_free08.log 2>&1
python3 -B $S/stretch.py
