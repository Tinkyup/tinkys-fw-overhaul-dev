from PIL import Image, ImageDraw
import os
D='/home/claude/deliver195/native12/credna-hood/blender/ro9/'; OUT='/home/claude/deliver195/native12/credna-hood/blender/c4out/'; os.makedirs(OUT,exist_ok=True)
def row(files,labels):
    ims=[Image.open(D+f).convert('RGB') for f in files]; W,H=ims[0].size
    s=Image.new('RGB',(W*len(ims),H+28),(30,30,30)); d=ImageDraw.Draw(s)
    for i,(im,l) in enumerate(zip(ims,labels)): s.paste(im,(i*W,28)); d.text((i*W+8,8),l,fill=(255,255,255))
    return s
def stack(rows):
    W=max(r.size[0] for r in rows); H=sum(r.size[1] for r in rows); s=Image.new('RGB',(W,H),(30,30,30)); y=0
    for r in rows: s.paste(r,(0,y)); y+=r.size[1]
    return s
rows=[row(['c4o_close_%s_orig.png'%a,'c4b_close_%s_revised.png'%a,'c4n_close_%s_revised.png'%a],['original outfit, %s'%a,'installed (bent), %s'%a,'new snug, %s'%a]) for a in ('back','backleft','backright')]
for i,(r,a) in enumerate(zip(rows,('back','backleft','backright'))): r.save(OUT+'credna-chain4-%s.jpg'%a,quality=88)
for a in ('left','right'):
    row(['c4bs_close_%s_revised.png'%a,'c4n_close_%s_revised.png'%a],['installed (bent), side %s'%a,'new snug, side %s (gap to the pauldron)'%a]).save(OUT+'credna-chain4-side-%s.jpg'%a,quality=88)
for n in ('999MA_W5_AttackC','998MA_W1_Attack1','999MA_W3_Attack2'):
    stack([row(['a_%s_b_close_%s_revised.png'%(n,a) for a in ('back','backleft','backright')],['installed (bent) %s f40 %s'%(n,a) for a in ('back','backleft','backright')]),
           row(['a_%s_n_close_%s_revised.png'%(n,a) for a in ('back','backleft','backright')],['new snug %s f40 %s'%(n,a) for a in ('back','backleft','backright')])]).save(OUT+'credna-chain4-pose-%s.jpg'%n,quality=85)
print('ok')
