cd /home/claude/deliver195/native12/credna-snug
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
i=0; for b in p16j p27; do for f in 25 40 75; do R ${b}_999MA_W3_Charge_$f 999MA_W3_Charge:$f $i $b & i=$(( (i+1)%8 )); done; done; wait
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'; O='/home/claude/deliver195/native12/credna-snug/'
for f in (25,40,75):
    s=Image.new('RGB',(3*600,2*620),(30,30,30)); d=ImageDraw.Draw(s)
    for j,b in enumerate(['p16j','p27']):
        d.text((6,4+j*620),b+f' Charge {f}',fill=(255,255,255))
        for i,a in enumerate(['back','overR','overL']): s.paste(Image.open(D+f'{b}_999MA_W3_Charge_{f}_close_{a}_revised.png').convert('RGB'),(i*600,20+j*620))
    s.save(O+f'cmp27_{f}.jpg',quality=92)
P
