cd /home/claude/deliver195/native12/credna-snug; B=${B:-p16j}; P=${P:-pw}
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $B.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
R ${P}1 999MA_W1_Attack3:29 2 & R ${P}2 999MA_W5_AttackSC:74 3 & R ${P}3 999MA_W3_Charge:25 4 & R ${P}4 999MA_W5_AttackSC:59 5 & R ${P}5 999MA_W5_Special1:7 6 & wait
python3 - <<P
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
tags=['${P}1','${P}2','${P}3','${P}4','${P}5']; angs=['back','overR','overL']
s=Image.new('RGB',(400*len(tags),1200+20),(30,30,30)); d=ImageDraw.Draw(s)
for i,t in enumerate(tags):
    d.text((i*400+5,2),t,fill=(255,255,255))
    for j,a in enumerate(angs): s.paste(Image.open(D+f'{t}_close_{a}_revised.png').convert('RGB').resize((400,400)),(i*400,20+400*j))
s.save('/home/claude/deliver195/native12/credna-snug/${P}_sheet.jpg',quality=85)
P
