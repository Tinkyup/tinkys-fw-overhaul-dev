cd /home/claude/deliver195/native12/credna-snug
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
i=0; for b in p16j p22 p32; do for c in 999MA_W1_AttackM1:55 414MA_W5_IdleDLoop:5; do t=$(echo $c | tr ':' '_'); R ${b}_$t $c $i $b & i=$(( (i+1)%8 )); done; done; wait
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'; O='/home/claude/deliver195/native12/credna-snug/'
for c in ('999MA_W1_AttackM1_55','414MA_W5_IdleDLoop_5'):
    s=Image.new('RGB',(3*600,3*620),(30,30,30)); d=ImageDraw.Draw(s)
    for j,b in enumerate(['p16j','p22','p32']):
        d.text((6,4+j*620),b+' '+c,fill=(255,255,255))
        for i,a in enumerate(['back','overR','overL']): s.paste(Image.open(D+f'{b}_{c}_close_{a}_revised.png').convert('RGB'),(i*600,20+j*620))
    s.save(O+f'cmp32_{c}.jpg',quality=90)
P
