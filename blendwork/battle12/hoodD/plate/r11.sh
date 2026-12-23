cd /home/claude/deliver195/native12/credna-snug
R=0.008 DEPTH=0.004 OUT=/home/claude/deliver195/native12/credna-snug/p31.blend blender -b --factory-startup --disable-autoexec p27.blend --python ../credna-plate/tuck2.py 2>&1 | grep -E "TUCK2|Error"
TAG=p31_999MA_W3_Charge_25 PANELS=revised CLIPF=999MA_W3_Charge:25 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c 0,1 blender -b p31.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"
python3 - <<'P'
from PIL import Image
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
ims=[Image.open(D+f'{b}_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB').crop(box).resize((540,420),Image.NEAREST) for b in ('p22','p29','p31') for v,box in (('back',(300,330,450,460)),('overR',(180,400,360,540)),('overL',(360,380,540,520)))]
s=Image.new('RGB',(1620,1260))
for i,im in enumerate(ims): s.paste(im,((i%3)*540,(i//3)*420))
s.save('/home/claude/deliver195/native12/credna-snug/z30.jpg')
P
