cd /home/claude/deliver195/native12/credna-snug
OUT=/home/claude/deliver195/native12/credna-snug/p29.blend blender -b --factory-startup --disable-autoexec p27.blend --python ../credna-plate/tuck2.py 2>&1 | grep -E "TUCK2|Error|line"
TAG=p29 PX_back="358,363;357,363;359,364" PX_overR="238,507" PANELS=revised CLIPF=999MA_W3_Charge:25 CULL=1 CLOSE=1 CANGS=back,overR ZC=0.0 blender -b p29.blend --python pick.py 2>&1 | grep -E "^PICK|Error" | cut -c1-90
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
i=0; for b in p29; do for f in 25; do R ${b}_999MA_W3_Charge_$f 999MA_W3_Charge:$f $i $b & i=$(( (i+1)%8 )); done; done; wait
python3 - <<'P'
from PIL import Image
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
ims=[Image.open(D+f'{b}_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB').crop(box).resize((450,390),Image.NEAREST) for b in ('p16j','p22','p27','p29') for v,box in (('back',(300,330,450,460)),('overR',(180,380,330,510)))]
s=Image.new('RGB',(900,1560))
for i,im in enumerate(ims): s.paste(im,((i%2)*450,(i//2)*390))
s.save('/home/claude/deliver195/native12/credna-snug/z29.jpg')
P
