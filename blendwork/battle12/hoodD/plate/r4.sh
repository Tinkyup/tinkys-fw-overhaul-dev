cd /home/claude/deliver195/native12/credna-snug
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
i=2; for b in p22; do for c in 414MA_W3_IdleLoop:-1 999MA_W3_Charge:25 999MA_W1_Attack3:29 999MA_W5_AttackR:27; do t=$(echo $c | tr ':' '_'); R ${b}_$t $c $i $b & i=$((i%6+2)); done; done
for b in p16j p22; do t=999MA_W5_Attack2_19; R ${b}_$t 999MA_W5_Attack2:19 $i $b & i=$((i%6+2)); done; wait
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'; O='/home/claude/deliver195/native12/credna-snug/'
for c,lab in [('414MA_W3_IdleLoop_-1','rest'),('999MA_W3_Charge_25','charge'),('999MA_W1_Attack3_29','attack3'),('999MA_W5_AttackR_27','attackR'),('999MA_W5_Attack2_19','attack2')]:
    rows=[('p16j','before (installed)'),('p22','after')]
    s=Image.new('RGB',(3*500,len(rows)*530),(30,30,30)); d=ImageDraw.Draw(s)
    for j,(b,t) in enumerate(rows):
        d.text((6,4+j*530),t+'  '+c,fill=(255,255,255))
        for i,a in enumerate(['back','overR','overL']): s.paste(Image.open(D+f'{b}_{c}_close_{a}_revised.png').convert('RGB').resize((500,500)),(i*500,24+j*530))
    s.save(O+f'credna-plate-{lab}.jpg',quality=88)
P
