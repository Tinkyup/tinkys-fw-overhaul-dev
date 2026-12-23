cd /home/claude/deliver195/native12/credna-up
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=backhi,backleft,backright ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_up.py 2>&1 | grep -E "Error:|Trace"; }
i=30; for b in /home/claude/deliver195/native12/credna-snug/p32 L05 M25; do n=$(basename $b); R cu_${n}_I1 999MA_W1_IdleLoop:0 $i $b; R cu_${n}_A3 999MA_W1_Attack3:45 $i $b; R cu_${n}_A1 998MA_W1_Attack1:50 $i $b; done
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
lab={'p32':'installed','L05':'new (right +1.5 cm, left +0.5 cm)','M25':'higher option (right +2.5, left +1.2 cm)'}
for c,cn in (('I1','idle'),('A3','attack 3, frame 45'),('A1','attack 1, frame 50')):
    rows=['p32','L05','M25']; s=Image.new('RGB',(3*500,len(rows)*520),(30,30,30)); d=ImageDraw.Draw(s)
    for j,b in enumerate(rows):
        d.text((6,4+j*520),lab[b]+' - '+cn+' - straight behind / back-left / back-right',fill=(255,255,255))
        for i,a in enumerate(['backhi','backleft','backright']): s.paste(Image.open(D+f'cu_{b}_{c}_close_{a}_revised.png').convert('RGB').resize((500,500)),(i*500,20+j*520))
    s.save(f'/home/claude/deliver195/native12/credna-up/credna-chainup-{c}.jpg',quality=85)
P
ls -la credna-chainup-*.jpg
