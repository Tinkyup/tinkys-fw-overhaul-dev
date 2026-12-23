cd /home/claude/deliver195/native12/credna-hood/blender
R(){ TAG=$1 PANELS=$2 ORIG=$3 CLIPF=$4 CULL=1 CLOSE=1 CANGS=$5 ZC=0.0 taskset -c $6 blender -b $7.blend --python rclip.py 2>&1 | grep -E "Error:|Trace"; }


wait
R c4n revised 0 414MA_W3_IdleLoop:0 back,backleft,backright,left,right 2,3 p16 &

wait
for c in 999MA_W5_AttackC:40 998MA_W1_Attack1:40 999MA_W3_Attack2:40; do n=${c%%:*}
R a_${n}_b revised 0 $c back,backleft,backright 2,3 p9 &
R a_${n}_n revised 0 $c back,backleft,backright 4,5 p16 &
wait; done
echo RDONE
