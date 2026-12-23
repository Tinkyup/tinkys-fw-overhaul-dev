cd /home/claude/deliver195/native12/credna-snug; mkdir -p rsk
R(){ RDIR=rsk/ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back ZC=-0.72 ORTHO=1.0 RESY=700 taskset -c 0,1 blender -b p16j.blend --python rclip_sk.py 2>&1 | grep -E "Error:|Trace"; }
for c in 414MA_W3_IdleLoop:-1 999MA_W5_IdleLoop:0 999MA_W3_IdleLoop:0 414MA_W5_IdleLoop:0 999MA_W5_AttackS1:6 999MA_W1_Attack3:29 999MA_W3_Charge:25 999MA_W5_AttackC:40; do R sk_${c%%:*}_${c##*:} $c; done
