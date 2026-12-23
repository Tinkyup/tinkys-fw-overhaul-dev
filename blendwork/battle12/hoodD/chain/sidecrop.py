from PIL import Image,ImageDraw
H='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
out='/home/claude/blendwork/battle12/review-2026-12-22/credna-chain2-side.jpg'
rows=[('right',(0,60,300,600)),('left',(300,60,600,600))]
cols=[('c8','Previous: rigid port'),('c9','New: bent to lie closer to the back')]
ims=[[Image.open(H+'%s_close_%s_revised.png'%(t,a)).convert('RGB').crop(b).resize(((b[2]-b[0])*2,(b[3]-b[1])*2)) for t,_ in cols] for a,b in rows]
w=600;h=1080
s=Image.new('RGB',(w*2,(h+22)*2),(30,30,30)); d=ImageDraw.Draw(s)
for r,(row,(a,_)) in enumerate(zip(ims,rows)):
    for c,(im,(_,l)) in enumerate(zip(row,cols)):
        s.paste(im,(c*w,r*(h+22)+22)); d.text((c*w+6,r*(h+22)+5),l+'  |  true side (%s), rest pose, enlarged 2x: gap between chain and back'%a,fill=(255,255,0))
s.save(out,quality=86); print(out,s.size)
