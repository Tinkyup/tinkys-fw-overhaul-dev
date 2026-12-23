cd /home/claude/deliver195/native12/credna-snug
R(){ TAG=$1 PANELS=revised CLIPF=$2 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c $3 blender -b $4.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; }
i=0; for b in p24s p27s; do for f in 25 40 75; do R ${b}_999MA_W3_Charge_$f 999MA_W3_Charge:$f $i $b & i=$(( (i+1)%8 )); done; done; wait
python3 - <<'P'
from PIL import Image
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
ims=[Image.open(D+f'{b}_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB').crop(box).resize((450,390),Image.NEAREST) for b in ('p16j','p22','p24s','p27s') for v,box in (('back',(300,330,450,460)),('overR',(180,380,330,510)))]
s=Image.new('RGB',(900,1560))
for i,im in enumerate(ims): s.paste(im,((i%2)*450,(i//2)*390))
s.save('/home/claude/deliver195/native12/credna-snug/z27s.jpg')
P
