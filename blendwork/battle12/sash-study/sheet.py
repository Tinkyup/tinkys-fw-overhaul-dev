from PIL import Image,ImageDraw
import sys
R='/home/claude/deliver195/native12/sash-study/ro/'; D='/home/claude/blendwork/battle12/review-2026-12-23/'
V=['front','threequarter-left','threequarter-right','back']
for pre,out in (('','sash-mars-standing.jpg'),('close_','sash-mars-closeups.jpg')):
    ims=[[Image.open(R+pre+v+'_'+s+'.png').convert('RGB') for s in ('before','after')] for v in V]
    w,h=ims[0][0].size; sc=Image.new('RGB',(w*4,(h+22)*2),(30,30,30)); d=ImageDraw.Draw(sc)
    for c,(v,(b,a)) in enumerate(zip(V,ims)):
        for r,(im,lab) in enumerate(((b,'Before (staged CD_x04)'),(a,'After: sash removed'))):
            sc.paste(im,(c*w,r*(h+22)+22)); d.text((c*w+6,r*(h+22)+5),'%s | %s%s (skin: game BodyMuscle_BC + MB_004_CM, tattoo colour approximate)'%(lab,'close-up ' if pre else '',v),fill=(255,255,0))
    sc.save(D+out,quality=86); print(D+out,sc.size)
