cd /home/claude/deliver195/native12/credna-snug
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=overR,overL,back ZC=0.0 taskset -c $3 blender -b p16j.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
R pl_rest 414MA_W3_IdleLoop:-1 2 & R pl_w3i 414MA_W3_IdleLoop:0 3 & R pl_w5i 414MA_W5_IdleLoop:0 4 & R pl_w1i 999MA_W1_IdleLoop:0 5 & wait
R pl_w3d 999MA_W3_IdleDLoop:0 2 & R pl_w5d 999MA_W5_IdleDLoop:0 3 & R pl_w3x 999MA_W3_IdleLoop:0 4 & R pl_w5x 999MA_W5_IdleLoop:0 5 & wait
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
tags=['pl_rest','pl_w3i','pl_w5i','pl_w1i','pl_w3d','pl_w5d','pl_w3x','pl_w5x']; angs=['overR','overL','back']
ims=[[Image.open(D+f'{t}_close_{a}_revised.png').convert('RGB').resize((300,300)) for a in angs] for t in tags]
s=Image.new('RGB',(300*len(tags),900+20),(30,30,30)); d=ImageDraw.Draw(s)
for i,t in enumerate(tags):
    d.text((i*300+5,2),t,fill=(255,255,255))
    for j,im in enumerate(ims[i]): s.paste(im,(i*300,20+300*j))
s.save('/home/claude/deliver195/native12/credna-snug/pl_sheet1.jpg',quality=85)
P
