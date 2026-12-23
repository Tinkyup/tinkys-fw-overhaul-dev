from PIL import Image,ImageDraw
H='/home/claude/deliver195/native12/credna-hood/blender/ro9/'
out='/home/claude/blendwork/battle12/review-2026-12-22/credna-chain3-side.jpg'
rows=[('right',(0,60,300,600)),('left',(300,60,600,600))]
cols=[('c7','orig','Original (vanilla CD_006)'),('c9','revised','Previous: bent'),('c12','revised','New: shells tilted 12 deg toward the back')]
w=600;h=1080
s=Image.new('RGB',(w*3,(h+22)*2),(30,30,30)); d=ImageDraw.Draw(s)
for r,(a,b) in enumerate(rows):
    for c,(t,p,l) in enumerate(cols):
        im=Image.open(H+'%s_close_%s_%s.png'%(t,a,p)).convert('RGB'); W_=im.size[0]
        bb=b if W_>=600 else (0,b[1],W_,b[3])
        im=im.crop(bb).resize((w,h))
        s.paste(im,(c*w,r*(h+22)+22)); d.text((c*w+6,r*(h+22)+5),l+' | true side (%s), rest pose (arms out, none hidden), 2x'%a,fill=(255,255,0))
s.save(out,quality=86); print(out,s.size)
