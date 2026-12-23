cd /home/claude/deliver195/native12/credna-hood/blender
for B in p9 p16; do TAG=ov_$B PANELS=revised CLIPF=414MA_W3_IdleLoop:0 CULL=1 CLOSE=1 CANGS=overR,overL ZC=0.0 taskset -c 4,5 blender -b $B.blend --python rclip_c4.py 2>&1 | grep -E "Error:|Trace"; done
python3 - <<'P'
from PIL import Image,ImageDraw
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'; fs=[('ov_p9_close_overR_revised.png','installed (bent), over the right shoulder'),('ov_p16_close_overR_revised.png','new snug, over the right shoulder'),('ov_p9_close_overL_revised.png','installed (bent), over the left shoulder'),('ov_p16_close_overL_revised.png','new snug, over the left shoulder')]
ims=[Image.open(D+f).convert('RGB') for f,_ in fs]; W,H=ims[0].size; s=Image.new('RGB',(W*4,H+28),(30,30,30)); d=ImageDraw.Draw(s)
for i,(im,(f,l)) in enumerate(zip(ims,fs)): s.paste(im,(i*W,28)); d.text((i*W+8,8),l,fill=(255,255,255))
s.save('/home/claude/deliver195/native12/credna-hood/blender/c4out/credna-chain4-over-shoulders.jpg',quality=88)
P
