from PIL import Image,ImageDraw
R='/home/claude/deliver195/native12/sash-study/'; D='/home/claude/blendwork/battle12/review-2026-12-23/'
V=['front','threequarter-left','threequarter-right','back']
ROWS=[('ro/','before','Before (staged CD_x04)'),('ro/','after','After: sash and its trims removed'),('rg/','after','After, skin in the material\'s own colours (approx.)')]
for pre,out in (('','sash-mars2-standing.jpg'),('close_','sash-mars2-closeups.jpg')):
    w,h=Image.open(R+'ro/'+pre+'front_before.png').size
    sc=Image.new('RGB',(w*4,(h+22)*3),(30,30,30)); d=ImageDraw.Draw(sc)
    for c,v in enumerate(V):
        for r,(dd,side,lab) in enumerate(ROWS):
            sc.paste(Image.open(R+dd+pre+v+'_'+side+'.png').convert('RGB'),(c*w,r*(h+22)+22)); d.text((c*w+6,r*(h+22)+5),'%s | %s%s'%(lab,'close-up ' if pre else '',v),fill=(255,255,0))
    sc.save(D+out,quality=86); print(out,sc.size)
