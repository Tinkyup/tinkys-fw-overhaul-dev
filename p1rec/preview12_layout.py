"""Stage the native 1.2 choice tab in the 131072 class preview layout."""
from pathlib import Path
import sys,struct,os,zstandard
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/'exefs'),str(base)]
import sarc,bflyt,msbtx
src=base/'out143/04007EF01F8AE000/Mods/romfs'
out=base/'deliver195/preview12/Mods/romfs'
v=Path('/mnt/user-data/uploads/131072/romfs')
p=Path(os.environ.get('FW12',"/mnt/c/Switch/Fire Emblem Fortune's Weave/patch 1.2"))/'romfs'
keys={1:'Costume_Job',3:'Asset_Past',4:'Asset_Now',5:'Dress'}
def write(path,d):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_bytes(zstandard.ZstdCompressor(level=14).compress(d))
 assert msbtx.raw(str(path))==d
def messages():
 for lang in sorted((p/'Msg').glob('*/System.msbt.zst')):
  loc=lang.parent.name
  native,_=msbtx.load(str(lang))
  rel=Path('Msg')/loc/'System_Hub.msbt.zst'
  if loc=='EUen':continue
  old,_=msbtx.load(str(src/rel if (src/rel).exists() else v/rel))
  for n,k in keys.items():
   value=native.texts[native.labels['MID_EquipPreview_'+k]].split(bytes(1))[0]
   assert value and b'\x0e' not in value
   old.add('MID_FWLook'+str(n),value+bytes(1),'MID_HubMenu_RouteSelect')
  hint={'USen':'A  Apply     B  Cancel','EUen':'A  Apply     B  Cancel','CNzh':'Ⓐ 确定　Ⓑ 取消','TWzh':'Ⓐ 確定　Ⓑ 取消','JPja':'A 決定　B キャンセル','KRko':'A 확인   B 취소','EUfr':'A Valider   B Annuler','USfr':'A Valider   B Annuler','EUde':'A OK   B Zurück','EUit':'A Applica   B Annulla','EUes':'A Aplicar   B Cancelar','USes':'A Aplicar   B Cancelar'}[loc]
  old.add('MID_FWLookHelp',hint.encode()+bytes(1),'MID_HubMenu_RouteSelect')
  write(out/rel,old.encode())
  m,_=msbtx.load(str(out/rel))
  assert m.texts==old.texts and m.labels==old.labels
 write(out/'Msg/EUen/System_Hub.msbt.zst',msbtx.raw(str(out/'Msg/USen/System_Hub.msbt.zst')))
 assert (out/'Msg/USen/System_Hub.msbt.zst').read_bytes()==(out/'Msg/EUen/System_Hub.msbt.zst').read_bytes()
def member(d,name):
 a,b=next((a,b) for n,h,a,b in sarc.parse(d)[0] if n==name)
 return d[a:b]
def section(z,name):
 a,l=next((a,l) for m,a,l in bflyt.sections(z) if z[a+12:a+36].split(bytes(1))[0]==name.encode())
 return bytearray(z[a:a+l])
def rename(part,name):
 part[12:36]=name.encode().ljust(24,b'\0')
 return part
def coords(part,x,y,w,h):
 struct.pack_into('<ff',part,44,x,y);struct.pack_into('<ff',part,76,w,h)
 return part
def layout():
 rel='Layout/Hub.arc.zst'
 d=msbtx.raw(str(src/rel if (src/rel).exists() else v/rel))
 name='blyt/Hub_Temple_JobSelect.bflyt'
 z=member(d,name)
 tab=member(msbtx.raw(str(p/'Layout/CommonMenu.arc.zst')),'blyt/Common_EquipPreview_MenuItemChange_TxtTab.bflyt')
 assert z[:12]==tab[:12] and b'F1\0' not in z
 # Clone the text pane, its arrows and transform. Resolve material and
 # font indices in the host layout and use its existing background.
 def text(n,help):
  q=section(tab,'T_Txt')
  assert len(q)==168
  q[88:92]=section(z,'T_Name')[88:92]
  struct.pack_into('<I',q,128,len(q))
  q+=('MID_FWLook'+('Help' if help else str(n))).encode()+b'\0'
  q+=bytes(-len(q)%4);struct.pack_into('<I',q,4,len(q))
  if help:struct.pack_into('<ff',q,108,18,25)
  return coords(rename(q,('FWHelp' if help else 'FWName')+str(n)),0,-19 if help else 17,360,34)
 chunks=[]
 for n in keys:
  parent=coords(rename(section(tab,'N_Txt'),'F'+str(n)),0,-387,480,90)
  parent[8]&=254
  bg=coords(rename(section(z,'UnitBg'),'FWBg'+str(n)),0,0,660,100)
  chunks.extend([parent,b'pas1\x08\0\0\0',bg,text(n,False),text(n,True)])
  for side in 'LR':
   arrow=rename(section(tab,'L_Arrow'+side),'FWArrow'+side+str(n))
   assert ('Common_Arrow'+side).encode() in z
   chunks.append(arrow)
  chunks.append(b'pae1\x08\0\0\0')
 sec=bflyt.sections(z)
 pos=next(a for m,a,l in sec if z[a+12:a+22]==b'L_KeyHelp\0')
 result=bytearray(z[:pos]+b''.join(chunks)+z[pos:])
 struct.pack_into('<IH',result,12,len(result),len(sec)+len(chunks))
 parsed=bflyt.sections(result);assert parsed[-1][1]+parsed[-1][2]==len(result)
 entries,start,_=sarc.parse(d)
 i=next(i for i,r in enumerate(entries) if r[0]==name)
 _,_,a,b=entries[i]
 pad=bytes((len(z)-len(result))%4096)
 buf=bytearray(d[:a]+result+pad+d[b:]);delta=len(buf)-len(d)
 struct.pack_into('<I',buf,8,len(buf))
 for j,(nm,h,x,y) in enumerate(entries):
  if x>=b:x+=delta;y+=delta
  if j==i:y=a+len(result)
  struct.pack_into('<II',buf,40+16*j,x-start,y-start)
 for (nm,h,x,y),(n2,h2,u,w) in zip(entries,sarc.parse(buf)[0],strict=True):
  assert (nm,h)==(n2,h2) and buf[u:w]==(result if nm==name else d[x:y])
 write(out/rel,bytes(buf))
 print('Hub archive',len(entries),'members, one change',len(chunks),'added sections')
if __name__=='__main__':layout();messages()
