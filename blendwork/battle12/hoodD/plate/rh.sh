cd /home/claude/deliver195/native12/credna-snug
TAG=p22h_999MA_W3_Charge_25 HIDE='Credna • CD_414a_Dress' PANELS=revised CLIPF=999MA_W3_Charge:25 CULL=1 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c 2,3 blender -b p22.blend --python rclip_hide.py 2>&1 | grep -E "Error:|Trace"
python3 - <<'P'
from PIL import Image
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
a=[Image.open(D+f'{t}_999MA_W3_Charge_25_close_{v}_revised.png').convert('RGB') for t in ('p16j','p22','p22h') for v in ('overR','overL')]
w,h=a[0].size; s=Image.new('RGB',(2*w,3*h))
for i,im in enumerate(a): s.paste(im,((i%2)*w,(i//2)*h))
s.save('/home/claude/deliver195/native12/credna-snug/specks.jpg',quality=90); print(w,h)
P
