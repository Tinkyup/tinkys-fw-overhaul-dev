from preview12_layout import v,out,msbtx,write,base
from preview12_data import regular
from divine_armor_colour import dec,down,pad
import bfresw as B
from pathlib import Path
import copy,shutil
import numpy as np

def read(rel):
 return msbtx.raw(str(next(root/rel for root in (regular,v) if (root/rel).exists())))
def get(rel):
 d=read(rel.with_suffix('.bfres.zst'));_,o,n=B.bfres_bntx(d)
 return d,B.bntx_parse(d[o:o+n]),B.matb_parse(read(rel.with_suffix('.matb.zst')))
files=[f.relative_to(v)/f.name for f in sorted((v/'Character/W').glob('*_Qv'))]+[f.relative_to(v).with_suffix('').with_suffix('') for f in sorted((v/'Character/CD').glob('119*/*.bfres.zst'))]+[Path('Character/CD/z19/CD_z19')]
def region(rel,tex):
 r,g,b=tex[:,:,:3].astype(np.float32).transpose(2,0,1)
 y,x=np.ogrid[:len(r),:r.shape[1]]
 x=x/r.shape[1];y=y/len(r)
 if rel.name.startswith('CD_'):return (x>.86)&(y>.863)&(g>r+9)&(b>r+10)
 n=rel.name.split('_')[1]
 if n=='000':return (x<.47)&(y<.78)
 if n in ('001','006','007','009'):return (y>.79)&(x<.8)&(r>b+5)&(r<185)
 if n in ('002','011'):return ((x<.47)&(y>.26))|((x<.735)&(y>.83))
 if n=='003':return (r>g+20)&(r>b+15)&(x>.48)&(y<.52)
 if n=='004':return (g>r+17)&(b>g+9)&(r<120)
 if n=='005':return (x>.09)&(x<.49)&(y>.21)&(r<85)&(b<58)&(r>=b)
 if n=='008':return (x<.65)&(y>.13)&(r>b+6)&(r<118)
 if n=='010':return (g>r+18)&(g>b+9)&(x>.55)
 if n in ('013','014','015','018'):
  return (x>.49)&(y>.2)&(r<150)&(g<87)&(b<140)&((r>g+12)|(b>g+12))&~((x<.64)&(y>.56))
 if n=='016':return (x>.65)&(y>.16)&(r>b+31)&(g>b+24)&(r<197)&(g>59)
 if n=='017':return (g>r+9)&(b>r+6)&(x<.75)&(y>.4)
 if n=='054y':return (b>r+13)&(b>g+14)&(g<125)&(r<134)
 if n=='300':return (y>.26)&(y<.79)&(r>130)&(abs(r-b)<21)
 if n=='555':return (x<.45)&(y>.13)&(r<85)
 raise ValueError(rel)

def build():
 assert len(files)==23
 bak=out.parents[1]/'before-quivers'
 for f in files:
  d,bx,mb=get(f)
  dress=f.name.startswith('CD_')
  mat,=[m for m in mb['mats'] if B._cs(m['name'])==(b'Mat_Dress' if dress else b'Mat_Wep')]
  bc,=[t for t in bx['texs'] if t.name==B._cs(mat['texs'][0][4:44])]
  assert bc.fmt==0x3406 and bc.name.endswith(b'_BC')
  keep={t.name:t.data for t in bx['texs'] if t!=bc}
  cm=copy.deepcopy(bc);cm.name=bc.name[:-2]+b'CM'
  assert cm.name not in keep
  a=dec(bc,0)[:bc.h,:bc.w,:3].astype(np.float32)
  sel=region(f,a)
  assert sel.sum()>800,(f,sel.sum())
  # Match the grip builder's brightness curve and subtle residual chroma.
  rgb=a[sel]/255
  lum=rgb@np.array([.299,.587,.114],np.float32)
  avg=lum.mean()
  lift=np.clip(max(.62,avg)*(np.maximum(lum,.001)/avg)**.85,.04,1)
  neutral=np.clip(lift[:,None]*(.8+.2*rgb/np.maximum(lum,.001)[:,None]),0,1)
  change=np.zeros_like(a);change[sel]=255*(neutral-rgb)
  mask=np.zeros_like(a);mask[sel,0]=255
  for lv in range(bc.mips):
   w,h=max(1,bc.w>>lv),max(1,bc.h>>lv)
   orig=dec(bc,lv);H,W=orig.shape[:2]
   after=orig.copy()
   after[:,:,:3]=np.clip(orig[:,:,:3]+pad(down(change,w,h),H,W)+.5,0,255)
   blocks=B.level_blocks(bc,lv).copy()
   diff=(orig!=after).reshape(H//8,8,W//8,8,4).any((1,3,4))
   blocks[diff]=B.astc_encode(after,quality='-medium')[diff]
   bc.data=B.put_level_blocks(bc.data,bc,lv,blocks)
   m=np.full_like(orig,255);m[:,:,:3]=np.rint(pad(down(mask,w,h),H,W))
   cm.data=B.put_level_blocks(cm.data,cm,lv,B.astc_encode(m,quality='-medium'))
  decoded=dec(cm,0)[:bc.h,:bc.w,0]
  assert decoded[sel].mean()>215 and decoded[~sel].mean()<5,(f,decoded[sel].mean())
  bx['texs']=sorted(bx['texs']+[cm],key=lambda t:t.name)
  bx['order'].insert(bx['order'].index(bc.name),cm.name)
  new=B.bfres_replace_bntx(d,B.bntx_build(bx));B.bfres_check(new)
  _,o,n=B.bfres_bntx(new)
  assert {t.name:t.data for t in B.bntx_parse(new[o:o+n])['texs']}=={**keep,bc.name:bc.data,cm.name:cm.data}
  if not dress:
   assert mat['shader']==b'Dress'
   mat['shader']=b'Dress_ColorMask'
   default=np.clip(rgb.mean(0)/neutral.mean(0),0,1).tolist()
   mat['params'][:0]=[(b'ChangeColor'+k+b'0',default,None) for k in (b'R',b'G',b'B')]
  assert mat['shader']==b'Dress_ColorMask' and any(k==b'ChangeColorR0' for k,_,_ in mat['params'])
  hashes={e[44:52]for e in mat['texs']};assert len(hashes)==1
  mat['texs'].insert(3,B.matb_tex_entry(0xc06202d8,cm.name,hashes.pop()))
  binary=B.matb_build(mb);assert B.matb_build(B.matb_parse(binary))==binary
  for ext,data in [('bfres',new),('matb',binary)]:
   rel=f.with_suffix('.'+ext+'.zst')
   if not (bak/rel).exists():
    (bak/rel).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(next(root/rel for root in (out,regular,v) if (root/rel).exists()),bak/rel)
   write(out/rel,data)
  print(f.name,sel.sum(),round(decoded[sel].mean(),1),flush=True)
if __name__=='__main__':build()
