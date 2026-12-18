"""Build secondary/tertiary mask for P2 Agarthan uniforms from their original material."""
from preview12_layout import p,out,msbtx,write
import bfresw as B
from divine_armor_colour import dec,down,pad
import numpy as np
import copy,hashlib
def encode(t,em):
 assert t.fmt==0x3406
 rgb=dec(t,0)[:t.h,:t.w,:3].astype(np.float32)
 r,g,b=rgb.transpose(2,0,1)
 # Use the authored glow map, including red tracery painted into the base.
 ramp=lambda v:np.clip(v,0,1)
 glow=dec(em,0)[:t.h,:t.w,:3].max(2).astype(np.float32)/255
 red=ramp((r-np.maximum(g,b)-10)/20)*(1-glow)
 lilac=ramp((b-g-4)/7)*ramp((b-r-1)/4)*ramp((b-46)/22)*(1-glow)
 mask=np.stack((glow,red,lilac),axis=-1)
 gray=glow*174+red*np.minimum(224,1.21*r+40)+lilac*np.minimum(225,b*1.08+25)
 delta=gray[...,None]-rgb*(glow+red+lilac)[...,None]
 bc=cm=t.data
 for lv in range(t.mips):
  w,h=max(1,t.w>>lv),max(1,t.h>>lv)
  a=dec(t,lv);H,W=a.shape[:2]
  m=np.full_like(a,255);m[:,:,:3]=np.rint(pad(down(mask,w,h),H,W)*255)
  n=a.copy()
  n[:,:,:3]=np.clip(a[:,:,:3]+pad(down(delta,w,h),H,W)+.5,0,255)
  blocks=B.level_blocks(t,lv).copy()
  touched=(a!=n).reshape(H//8,8,W//8,8,4).any((1,3,4))
  blocks[touched]=B.astc_encode(n,quality='-medium')[touched]
  bc=B.put_level_blocks(bc,t,lv,blocks)
  encoded=B.astc_encode(m,quality='-medium')
  cm=B.put_level_blocks(cm,t,lv,encoded)
  if lv==0:
   decoded=B.astc_decode(encoded)[:t.h,:t.w]
   for i,k in enumerate([glow,red,lilac]):
    assert (k>.95).sum()>5000 and decoded[:,:,i][k>.95].mean()>220
    print(i,int((k>.95).sum()),round(decoded[:,:,i][k>.95].mean(),2),flush=True)
 return bc,cm
def build():
 cache={}
 files=sorted(p.glob('Character/CD/19[23]*/*.bfres.zst'))
 assert len(files)==8
 for f in files:
  mat=f.with_name(f.name.replace('bfres','matb'))
  d=msbtx.raw(str(f));_,o,n=B.bfres_bntx(d);bx=B.bntx_parse(d[o:o+n])
  bc,=[t for t in bx['texs'] if t.name.endswith(b'_BC')]
  em,=[t for t in bx['texs'] if t.name.endswith(b'_EM')]
  key=hashlib.sha256(bc.data+em.data).digest()
  if key not in cache:cache[key]=encode(bc,em)
  keep={t.name:t.data for t in bx['texs'] if t!=bc}
  cm=copy.deepcopy(bc);cm.name=bc.name[:-2]+b'CM'
  bc.data,cm.data=cache[key]
  bx['order'].insert(bx['order'].index(bc.name),cm.name)
  bx['texs']=sorted(bx['texs']+[cm],key=lambda t:t.name)
  rebuilt=B.bfres_replace_bntx(d,B.bntx_build(bx))
  B.bfres_check(rebuilt)
  _,j,l=B.bfres_bntx(rebuilt)
  assert {t.name:t.data for t in B.bntx_parse(rebuilt[j:j+l])['texs']}=={**keep,bc.name:bc.data,cm.name:cm.data}
  mb=B.matb_parse(msbtx.raw(str(mat)))
  m,=[m for m in mb['mats'] if m['shader']==b'DressEM']
  m['shader']=b'Dress_ColorMaskEM'
  params=[(b'ChangeColor'+k+b'0',v,None) for k,v in zip([b'R',b'G',b'B'],[[1.,1.,1.],[.46,.08,.08],[.6,.5,.74]])]
  m['params'][0:0]=params
  hashes={e[44:52] for e in m['texs']};assert len(hashes)==1
  m['texs'].insert(3,B.matb_tex_entry(0xc06202d8,cm.name,hashes.pop()))
  binary=B.matb_build(mb);assert B.matb_build(B.matb_parse(binary))==binary
  write(out/f.relative_to(p),rebuilt);write(out/mat.relative_to(p),binary)
  print(f.name,'validated',flush=True)
if __name__=='__main__':build()
