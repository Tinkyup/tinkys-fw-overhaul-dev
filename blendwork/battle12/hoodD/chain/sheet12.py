import sys
from PIL import Image,ImageDraw
H='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
out=sys.argv[1]; rows=sys.argv[2:]   # each row: pre:angle:label
COLS=[('c7','orig','Original (vanilla CD_006)'),('c9','revised','Previous: bent'),('c12','revised','New: shells tilted 12 deg toward the back')]
ims=[]
for r in rows:
    pre,a,lab=r.split(':',2); ims.append((lab+' ['+a+']',[Image.open(H+'%s_%s%s_%s.png'%(t,pre,a,p)).convert('RGB') for t,p,_ in COLS]))
w=max(im[1][0].size[0] for im in ims); hs=[im[1][0].size[1] for im in ims]
s=Image.new('RGB',(w*3,sum(h+22 for h in hs)),(30,30,30)); d=ImageDraw.Draw(s); y=0
for (lab,row),h in zip(ims,hs):
    for c,(im,(_,_,l)) in enumerate(zip(row,COLS)): s.paste(im,(c*w,y+22)); d.text((c*w+6,y+5),l+'  |  '+lab,fill=(255,255,0))
    y+=h+22
s.save(out,quality=84); print(out,s.size)
