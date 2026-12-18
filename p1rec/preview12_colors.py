"""Complete the three unit palette channels on P2 finery, robes and armor."""
from preview12_layout import p,out,msbtx,write
from divine_armor_colour import dec,down,pad
import bfresw as B
import numpy as np
import hashlib,shutil

def ramp(a):return np.clip(a,0,1)

def layers(group,rgb):
 r,g,b=rgb.transpose(2,0,1)
 if group==190:
  # Vermilion fabric and the ivory drape. Keep yellow metal and its engraving.
  secondary=ramp((r-np.maximum(g,b)-8)/15)*ramp((2*r-5*g+3*b-5)/30)
  tertiary=ramp((g-b-4)/8)*ramp((16-(r-g))/9)*ramp((g-75)/40)
  return secondary,tertiary,np.minimum(230,r*1.12+33),np.minimum(232,g*1.05)
 if group==194:
  # Blue-green cloth and olive embroidery, excluding near-black straps.
  secondary=ramp((g-r-13)/20)*ramp((b-g-1)/7)*ramp((b-30)/24)
  tertiary=ramp((g-b-12)/18)*ramp((g-r+3)/10)*ramp((r-30)/30)
  return secondary,tertiary,np.minimum(222,b*1.8+28),np.minimum(226,g*1.37+20)
 # The original green mask already handles the collar. Tint bronze plates.
 bronze=ramp((r-b-16)/22)*ramp((g-b-6)/12)*ramp((r-64)/32)
 return r*0,bronze,r,np.minimum(226,r*1.18+15)

def encode(group,bc,cm):
 assert bc.fmt==cm.fmt==0x3406 and (bc.w,bc.h,bc.mips)==(cm.w,cm.h,cm.mips)
 rgb=dec(bc,0)[:bc.h,:bc.w,:3].astype(np.float32)
 old=dec(cm,0)[:cm.h,:cm.w,:3].astype(np.float32)/255
 free=1-old.max(2)
 g,b,sg,sb=layers(group,rgb)
 g*=free
 b*=free*(1-g)
 mask=np.stack((g*0,g,b),axis=-1)
 delta=(sg*g+sb*b)[...,None]-rgb*(g+b)[...,None]
 result=[]
 for t,offset in [(bc,delta),(cm,mask*255)]:
  data=t.data
  for lv in range(t.mips):
   w,h=max(1,t.w>>lv),max(1,t.h>>lv)
   a=dec(t,lv);H,W=a.shape[:2]
   n=a.copy()
   n[:,:,:3]=np.clip(a[:,:,:3]+pad(down(offset,w,h),H,W)+.5,0,255)
   blocks=B.level_blocks(t,lv).copy()
   touched=(a!=n).reshape(H//8,8,W//8,8,4).any((1,3,4))
   if touched.any():blocks[touched]=B.astc_encode(n,quality='-medium')[touched]
   data=B.put_level_blocks(data,t,lv,blocks)
   if lv==0 and t is cm:
    check=B.astc_decode(blocks)[:h,:w,:3]
    for i,k in enumerate((old+mask).transpose(2,0,1)):
     area=k>.94
     assert area.sum()>5000 and check[:,:,i][area].mean()>215,(t.name,i,area.sum())
    print(t.name,(check>220).sum((0,1)),flush=True)
  result.append(data)
 return result

def build(groups=(190,194,196)):
 cache={}
 files=sorted(p.glob('Character/CD/19[014567]*/*.bfres.zst'))
 assert len(files)==26
 for f in files:
  group=int(f.name[3:6])&~1
  if group not in groups:continue
  mat=f.with_name(f.name.replace('bfres','matb'))
  for src in (f,mat):
   backup=out.parents[1]/'before-colors'/src.relative_to(p)
   if not backup.exists():
    backup.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(out/src.relative_to(p),backup)
  d=msbtx.raw(str(f));_,o,n=B.bfres_bntx(d);bx=B.bntx_parse(d[o:o+n])
  bc,cm=bx['texs'][:2]
  assert bc.name.endswith(b'_BC') and cm.name==bc.name[:-2]+b'CM'
  key=group,hashlib.sha256(bc.data+cm.data).digest()
  if key not in cache:cache[key]=encode(group,bc,cm)
  bc.data,cm.data=cache[key]
  rebuilt=B.bfres_replace_bntx(d,B.bntx_build(bx))
  B.bfres_check(rebuilt)
  _,j,l=B.bfres_bntx(rebuilt)
  assert [(t.name,t.data) for t in B.bntx_parse(rebuilt[j:j+l])['texs']]==[(t.name,t.data)for t in bx['texs']]
  mb=B.matb_parse(msbtx.raw(str(mat)))
  dress,=[m for m in mb['mats'] if any(e[4:44].split(bytes(1))[0]==cm.name for e in m['texs'])]
  params=dress['params']
  names=[k for k,_,_ in params]
  assert b'ChangeColorR0' in names and b'ChangeColorG0' in names
  if b'ChangeColorB0' not in names:
   params.insert(names.index(b'ChangeColorG0')+1,(b'ChangeColorB0',[1.,1.,1.],None))
   binary=B.matb_build(mb)
   assert B.matb_build(B.matb_parse(binary))==binary
   write(out/mat.relative_to(p),binary)
  write(out/f.relative_to(p),rebuilt)
  print(f.name,'validated',flush=True)
if __name__=='__main__':build()
