"""Backport EquipPreview resources and bind their panes to the 131072 class screen."""
from pathlib import Path
import sys,struct,os,zstandard,shutil,re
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
def original(rel):
 return src/rel if (src/rel).exists() else v/rel
aliases={k:'MID_FWLook'+str(i) for i,k in enumerate(
 ['MID_KeyHelp_EquipPreview','MID_EquipPreview_Confirm','MID_EquipPreview_Asset','MID_EquipPreview_Costume',
  *('MID_EquipPreview_'+v for v in keys.values())])}
aliases['MID_EquipPreview_HeadGear']='MID_FWH'
aliases['MID_EquipPreview_Costume_Default']='MID_FWN'
def messages():
 for table,count in [('System',16),('Tutorial',8)]:
  files=sorted((p/'Msg').glob('*/'+table+'.msbt.zst'))
  assert len(files)==12
  for f in files:
   rel=f.relative_to(p)
   if f.parent.name=='EUen':continue
   m,_=msbtx.load(str(original(rel)))
   native,_=msbtx.load(str(f))
   changes={k:native.texts[i] for k,i in native.labels.items() if 'EquipPreview' in k}
   assert len(changes)==count and all(t.strip(bytes(1)) for t in changes.values()),(rel,changes.keys())
   if table=='System':
    changes['MID_KeyHelp_Costume']=changes['MID_KeyHelp_EquipPreview']
    item,_=msbtx.load(str(f.with_name('Item.msbt.zst')))
    for n in range(1,9):
     changes['MID_FWItem'+str(n)]=item.texts[item.labels['MIID_Extra0'+str(n)]]
     assert changes['MID_FWItem'+str(n)].strip(bytes(1))
    for key,alias in aliases.items():
     changes[alias]=changes[key]
    for k,button in [('Decide',0xe0e0),('Cancel',0xe0e1)]:
     changes['MID_FW'+k]=chr(button).encode()+b'  '+native.texts[native.labels['MID_Menu_'+k]]
   for k,t in changes.items():
    if k in m.labels:m.texts[m.labels[k]]=t
    else:m.add(k,t,'MID_Menu_Decide' if table=='System' else next(iter(m.labels)))
   write(out/rel,m.encode())
   check,_=msbtx.load(str(out/rel))
   assert check.labels==m.labels and check.texts==m.texts
  write(out/'Msg/EUen'/f.name,msbtx.raw(str(out/'Msg/USen'/f.name)))
  print(table,count,'native messages per locale')
 # Retire the old one-line prototype hints. Keep other Hub messages intact.
 for f in (out/'Msg').glob('*/System_Hub.msbt.zst'):
  m,_=msbtx.load(str(f))
  assert 'MID_FWLookHelp' in m.labels
  f.unlink()

def unpack(d):
 return {n:d[a:b] for n,h,a,b in sarc.parse(d)[0]}
def archive(d,files):
 # Rebuild SFAT/SFNT in hash order. Preserve section alignment for GPU data.
 _,_,mult=sarc.parse(d)
 def hashname(n):
  h=0
  for c in n.encode():h=(h*mult+c)&0xffffffff
  return h
 names=bytearray();payload=bytearray()
 head=bytearray(d[:32]);struct.pack_into('<H',head,26,len(files))
 for n in sorted(files,key=hashname):
  at=len(names)//4
  names+=n.encode()+b'\0';names+=bytes(-len(names)%4)
  payload+=bytes(-len(payload)%(4096 if n.startswith(('timg/','bgsh/')) else 16))
  start=len(payload);payload+=files[n]
  head+=struct.pack('<4I',hashname(n),0x1000000|at,start,len(payload))
 head+=b'SFNT\x08\0\0\0'+names
 head+=bytes(-len(head)%4096)
 struct.pack_into('<II',head,8,len(head)+len(payload),len(head))
 result=bytes(head+payload)
 assert unpack(result)==files
 return result
def pane(q):
 return bytes(q[12:36]).split(b'\0')[0].decode()
def parts(z):
 return [bytearray(z[a:a+l])for m,a,l in bflyt.sections(z)]
def section(z,name):
 return next(q for q in parts(z) if q[:4] in panes and pane(q)==name)
panes=(b'txt1',b'pic1',b'pan1',b'prt1',b'ali1',b'wnd1')
def rename(q,n):
 assert len(n)<24
 q[12:36]=n.encode().ljust(24,b'\0')
 return q
def pos(q,x,y,w=None,h=None):
 struct.pack_into('<ff',q,44,x,y)
 if w:struct.pack_into('<ff',q,76,w,h)
 return q
def visible(q,on):
 q[8]=(q[8]&254)|int(on)
 return q
def label(q,key,size=25):
 assert q[:4]==b'txt1' and struct.unpack_from('<I',q,100)[0]==168
 key=aliases.get(key,key)
 q=visible(q[:168],True)+key.encode()+b'\0'
 q[84:88]=bytes(4)
 q[94]=0
 q+=bytes(-len(q)%4)
 struct.pack_into('<I',q,128,168)
 struct.pack_into('<ff',q,112,size*.8,size)
 q[104:112]=b'\xff'*8
 struct.pack_into('<I',q,4,len(q))
 return q
def part(q,target):
 assert q[:4]==b'prt1'
 q=q[:96]+target.encode()+b'\0'
 struct.pack_into('<I',q,84,0)
 q+=bytes(-len(q)%4);struct.pack_into('<I',q,4,len(q))
 return q
def finish(z,seq):
 result=bytearray(z[:20]+b''.join(seq))
 struct.pack_into('<IH',result,12,len(result),len(seq))
 level=0
 for m,a,l in bflyt.sections(result):
  level+=(m=='pas1')-(m=='pae1')
  assert level>=0
 assert level==0 and a+l==len(result)
 return bytes(result)
begin=b'pas1\x08\0\0\0'
end=b'pae1\x08\0\0\0'
def layout():
 rel='Layout/CommonMenu.arc.zst'
 d=msbtx.raw(str(original(rel)));old=unpack(d)
 updated=unpack(msbtx.raw(str(p/rel)))
 for n in old:
  if n.startswith(('bgsh/','timg/')):assert updated[n]==old[n]
 additions={n:z for n,z in updated.items() if n.startswith(('blyt/Common_EquipPreview','anim/Common_EquipPreview','blyt/Common_Dialog_Preview','anim/Common_Dialog_Preview'))}
 assert len(additions)==38 and not additions.keys()&old.keys(),len(additions)
 old.update(additions)
 def native(k):return additions['blyt/Common_'+k+'.bflyt']
 def create(name,z,children):
  seq=parts(z)
  i=next(i for i,q in enumerate(seq) if q[:4]==b'pan1')
  head=seq[:i+1]
  # The inline name follows the layout and part dimensions. The donor's
  # animation list refers to its original pane tree, not this static view.
  assert head[0][28:].startswith(b'Common_')
  head=[q for q in head if q[:4]!=b'usd1']
  l=head[0][:28]+name.encode()+b'\0'
  l+=bytes(-len(l)%4);struct.pack_into('<I',l,4,len(l))
  head[0]=l
  old['blyt/'+name+'.bflyt']=finish(z,head+[begin]+children+[end])
 root=native('EquipPreview');status=native('EquipPreview_StatusInfo')
 menu=native('EquipPreview_Menu');row=native('EquipPreview_Menu_MenuItem')
 tab=native('EquipPreview_MenuItemChange_TxtTab');btn=native('EquipPreview_SubMenu_DecideItem')
 dialog=native('Dialog_Preview')
 def link(n,target,x,y):
  return pos(rename(part(section(root,'L_Menu'),target),n),x,y)
 def caption(z,name,key,x,y,w,h,size=25):
  q=rename(label(section(z,'T_Txt'),key,size),name)
  q[9]=0;q[92]=0
  return pos(q,x,y,w,h)
 # Reuse shared status components and the six regular inventory slots.
 create('FWStats',status,[pos(section(status,'Bg'),0,8,558,602),
   pos(section(status,'L_BattleStatus'),-234,-42),
   pos(section(status,'L_BasicStatus'),-234,-338)])
 inventory=old['blyt/Common_ItemList.bflyt']
 itemrows=[pos(section(inventory,'L_Item%02d'%i),-886,154-48*i) for i in range(6)]
 create('FWLook',root,[pos(section(root,'L_UnitInfo'),-652,444),
   pos(section(root,'MasteryInfo_Wdw'),-652,254,560,630),
   link('Header','FWInventory',-652,209),*itemrows,
   pos(section(root,'L_MasteryInfo'),-652,-242),
   pos(part(section(root,'L_Status'),'FWStats'),652,444)])
 # The inventory caption uses the native tab font.
 create('FWInventory',tab,[caption(tab,'Heading','MID_SysMenu_Inventory',0,0,450,40,29)])
 # Reuse native window materials, tabs and cursor. The old program owns
 # per-person outfit IDs, so only choices returned by its cycle are shown.
 options={'R'+str(k):'MID_EquipPreview_'+v for k,v in keys.items()}
 options['R0']='MID_EquipPreview_Costume_Default'
 options.update({'R'+str(i+5):'MID_FWItem'+str(i+4) for i in range(1,5)})
 options.update({'A'+str(i):'MID_FWItem'+str(i) for i in range(1,5)})
 options['A0']='MID_EquipPreview_Costume_Default'
 for code,value in options.items():
  tabname='FWTab'+code
  create(tabname,tab,[section(tab,'Bg'),caption(tab,'T_Txt',value,0,1,390,36,26)])
  category='HeadGear' if code[0]=='A' else ('Costume' if code in ('R1','R3','R4','R5') else 'Dress')
  create('FWRow'+code,row,[section(row,'Frm'),
    caption(row,'T_Txt','MID_EquipPreview_'+category,82,0,150,36,23),
    part(section(row,'L_Change'),tabname)])
 for k in ['Decide','Cancel']:
  create('FW'+k,btn,[pos(section(btn,'Wdw'),-150,0,300,54),
    caption(btn,'T_Txt','MID_FW'+k,0,0,280,42,28)])
 # Match Common_EquipPreview_Menu's 48-unit pitch and active tab arrows.
 items=[pos(section(menu,'Wdw'),0,8,782,264)]
 ys=[-46,-94,-142]
 for code in options:
  index=0 if code.startswith('A') else 2 if code in ('R1','R3','R4','R5') else 1
  items.append(visible(link(code,'FWRow'+code,-346,ys[index]),False))
 # L_Cursor artwork extends above its anchor. Align its center to the tab.
 create('FWFocus',menu,[pos(visible(section(menu,'L_Cursor'),True),-352,-26),
    *[pos(visible(section(tab,'L_Arrow'+side),True),68+x,0) for side,x in [('L',-200),('R',200)]]])
 for i,y in enumerate(ys):
  items.append(visible(link('C'+str(i),'FWFocus',0,y),False))
 items.append(link('Decide','FWDecide',162,-207))
 create('FWMenu',menu,items)
 # Use the native preview dialog, with the pending look and actual button icons.
 q=label(section(dialog,'T_Text'),'MID_EquipPreview_Confirm',32)
 dialogparts=[pos(section(dialog,'Wdw'),0,0,940,334),pos(q,0,92,890,68),
  pos(section(dialog,'ContentsLine_T'),0,46),pos(section(dialog,'ContentsLine_B'),0,-40)]
 for code in options:
  if code=='R0':continue
  dialogparts.append(visible(link(code.replace('R','D'),'FWTab'+code,0,-18 if code[0]=='A' else 23),False))
 create('FWConfirm',dialog,dialogparts+[link('Back','FWCancel',-169,-97),link('Apply','FWDecide',169,-97)])
 name='blyt/Common_SubMenu.bflyt'
 z=old[name];seq=parts(z)
 last=max(i for i,q in enumerate(seq) if q[:4]==b'pae1')
 first=next(i for i,q in enumerate(seq) if q[:4]==b'pas1')+1
 assert pane(seq[first-2])=='RootPane'
 gate=rename(pos(section(menu,'N_Menu'),0,0,1920,1080),'K0')
 seq[first:last]=[gate,begin,*seq[first:last],end,visible(link('M0','FWMenu',0,80),False),visible(link('D0','FWConfirm',0,-84),False)]
 old[name]=finish(z,seq)
 # All parts must be resolvable from common resources.
 names=set(old)|set(unpack(msbtx.raw(str(original('Layout/Common.arc.zst')))))
 for n,z in old.items():
  if not n.startswith('blyt/FW'):continue
  assert parts(z)[0][28:].rstrip(bytes(1)).decode()==Path(n).stem
  for q in parts(z):
   if q[:4]!=b'prt1':continue
   off=96+40*struct.unpack_from('<I',q,84)[0]
   dependency=q[off:].split(bytes(1))[0].decode()
   assert 'blyt/'+dependency+'.bflyt' in names,(n,dependency)
 write(out/rel,archive(d,old))
 rel='Layout/Hub.arc.zst';d=msbtx.raw(str(original(rel)));files=unpack(d)
 name='blyt/Hub_Temple_JobSelect.bflyt';z=files[name];seq=parts(z)
 # K0 is visible precisely when the preview byte is zero. Keep the entire
 # original page under that gate, including panes animated by the examiner.
 first=next(i for i,q in enumerate(seq) if q[:4]==b'pas1')+1
 last=max(i for i,q in enumerate(seq) if q[:4]==b'pae1')
 assert pane(seq[first-2])=='RootPane' and pane(seq[first])=='Left'
 gate=rename(pos(section(menu,'N_Menu'),0,0,1920,1080),'K0')
 seq[first:last]=[gate,begin,*seq[first:last],end,
   visible(link('F0','FWLook',0,0),False),visible(link('M0','FWMenu',556,-205),False),
   visible(link('D0','FWConfirm',0,0),False)]
 files[name]=finish(z,seq)
 # Check the serialized hierarchy for closed, browsing and confirming states.
 parents=[];paths={}
 for q in parts(files[name]):
  if q[:4] in panes:
   current=pane(q)
   paths[current]=tuple(parents)
  elif q[:4]==b'pas1':parents.append(current)
  elif q[:4]==b'pae1':parents.pop()
 assert not parents and gate[8]&1
 for q in parts(z):
  if q[:4] in panes and pane(q)!='RootPane':
   assert paths[pane(q)][:2]==('RootPane','K0'),pane(q)
 for n in ('F0','M0','D0'):
  assert paths[n]==('RootPane',) and not section(files[name],n)[8]&1
 write(out/rel,archive(d,files))
 print(len(additions),'native layouts and animations,',sum(n.startswith('blyt/FW') for n in old),'bound layouts')
if __name__=='__main__':layout();messages()
