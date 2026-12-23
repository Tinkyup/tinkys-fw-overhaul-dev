cd /home/claude/deliver195/native12/credna-snug
SEEDS=8753,8748,8751 TAGK=fw_plate_speck2 R=0.015 OUT=/home/claude/deliver195/native12/credna-snug/p32.blend blender -b --factory-startup --disable-autoexec p27.blend --python ../credna-plate/speck.py 2>&1 | grep -E "SPECK|Error"
TAG=p32_999MA_W3_Charge_25 PANELS=revised CLIPF=999MA_W3_Charge:25 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c 0,1 blender -b p32.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"
python3 - <<'P'
from PIL import Image
import numpy as np
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
for v in ('back','overR'):
    a=np.asarray(Image.open(D+f'p27_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB'),int); c=np.asarray(Image.open(D+f'p32_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB'),int)
    d=np.abs(a-c).sum(2)>40; ys,xs=np.nonzero(d); print(v,d.sum(),sorted(set(zip((xs//10*10).tolist(),(ys//10*10).tolist())))[:20])
ims=[Image.open(D+f'{b}_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB').crop(box).resize((540,420),Image.NEAREST) for b in ('p16j','p22','p32') for v,box in (('back',(300,330,450,460)),('overR',(180,400,360,540)),('overL',(360,380,540,520)))]
s=Image.new('RGB',(1620,1260))
for i,im in enumerate(ims): s.paste(im,((i%3)*540,(i//3)*420))
s.save('/home/claude/deliver195/native12/credna-snug/z32.jpg')
P
