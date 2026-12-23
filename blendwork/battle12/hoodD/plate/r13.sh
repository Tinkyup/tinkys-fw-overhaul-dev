cd /home/claude/deliver195/native12/credna-snug
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
R p32_414MA_W3_IdleLoop_-1 414MA_W3_IdleLoop:-1 0 p32 & R p32_999MA_W3_Charge_25 999MA_W3_Charge:25 1 p32 & wait
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'; O='/home/claude/deliver195/native12/credna-snug/'
for c,lab in [('414MA_W3_IdleLoop_-1','rest'),('999MA_W3_Charge_25','charge')]:
    rows=[('p16j','before (installed)'),('p22','first fix (specks)'),('p32','now')]
    s=Image.new('RGB',(3*500,len(rows)*530),(30,30,30)); d=ImageDraw.Draw(s)
    for j,(b,t) in enumerate(rows):
        d.text((6,4+j*530),t+'  '+c,fill=(255,255,255))
        for i,a in enumerate(['back','overR','overL']): s.paste(Image.open(D+f'{b}_{c}_close_{a}_revised.png').convert('RGB').resize((500,500)),(i*500,24+j*530))
    s.save(O+f'credna-plate4-{lab}.jpg',quality=88)
c='999MA_W3_Charge_25'; s=Image.new('RGB',(3*540,2*440),(30,30,30)); d=ImageDraw.Draw(s)
for j,(b,t) in enumerate([('p16j','before'),('p22','first fix'),('p32','now')]):
    for i,(v,box) in enumerate([('overR',(180,400,360,540)),('overL',(360,380,540,520))]):
        im=Image.open(D+f'{b}_{c}_close_{v}_revised.png').convert('RGB').crop(box).resize((540,420),Image.NEAREST); s.paste(im,(j*540,i*440+20))
    d.text((j*540+6,2),t,fill=(255,255,255))
s.save(O+'credna-plate4-specks-closeup.jpg',quality=92)
P
