"""Build a separate P2 overlay from the validated 131072 pack."""
from preview12_layout import base,out,p,write,msbtx,sys
sys.path[:0]=[str(base/d) for d in ('gd','work72')]
from sk import SK,cell
from transplant import Merger
import csv
regular=base/'onepack/04007EF01F8AE000/Mods/romfs'
def stage(rel,data):
 dest=out/rel
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists() and dest.read_bytes()!=data:
  bak=base/'deliver195/preview12/before-p2'/rel
  if not bak.exists():bak.parent.mkdir(parents=True,exist_ok=True);bak.write_bytes(dest.read_bytes())
 dest.write_bytes(data)
 assert dest.read_bytes()==data
def merge(name,indices):
 rel='GameData/'+name+'.bin'
 old=SK(regular/rel);new=SK(p/rel.replace('.bin','_P2.bin'))
 assert [f[:4] for f in old.F]==[f[:4] for f in new.F]
 rs=old.t['rs']
 offsets=Merger(old.K,new.K).insert_rows(old.i['name'],None,[new.i['rows']+rs*i for i in indices],rs)
 return old,offsets
def save(t,n):
 rel='GameData/'+n+'.bin'
 stage(rel,t.K.encode())
 return SK(out/rel)
def wardrobe():
 t,rows=merge('AssetTable',[108,111,*range(45,273)])
 for i,o in enumerate(rows):
  c=cell(t.K,o,t.F[0])
  if i<2:c=[['IID_耳A_垂れ耳',['男','女'][i]]]
  t.rows[i]=o
  t.nested(i,0,[[x.replace('3部','FWT3') for x in alt]+['!デモ'] for alt in c])
  assert not any(cell(t.K,o,t.F[j]) for j in (27,28,29))
 a=save(t,'AssetTable')
 assert a.i['count']==t.i['count']+len(rows)
 files=[*p.glob('Character/CD/19[0-7]*/*'),*p.glob('Character/AC/Animal*/*')]
 for f in files:stage(f.relative_to(p),f.read_bytes())
 print(len(rows),'conditional rows',len(files),'model files')
 people=SK(regular/'GameData/Person.bin')
 with (out.parents[1]/'variants.csv').open('w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Person','Gender code','Asset','Build codes','Mask 0/1/2','Conditional models'])
  for pid in people.rows:
   if not pid or not pid.startswith('PID_') or not people.get(pid,3)&1:continue
   aid=people.get(pid,137) or pid.replace('PID_','AID_')
   matches=[a.i['rows']+j*a.t['rs'] for j in range(t.i['count']) if any(aid in alt for alt in cell(a.K,a.i['rows']+j*a.t['rs'],a.F[0]) or [])]
   def vals(j):return sorted(set(cell(a.K,o,a.F[j]) for o in matches if cell(a.K,o,a.F[j])))
   w.writerow([pid,people.get(pid,32),aid,vals(2),[list(map(hex,vals(j))) for j in (27,28,29)],'CD_191g/193g/195g/197g' if aid=='AID_タホウニア' else ' / '.join('CD_'+str(i)+'#' for i in range(189+people.get(pid,32),198,2))])
if __name__=='__main__':wardrobe()

def finish_skills(s):
 # Keep the preview's eight skill numbers stable for existing saves.
 import struct
 key='SID_[e]FW_zz_exclpad'
 f=s.K
 start=s.o(key)
 size=s.t['rs']
 end=s.i['rows']+s.i['count']*size
 assert end-start==9*size and s.o('SID_FW_GaleEye')==end-size
 def move(a):
  if start<=a<end:return a+8*size if a<start+size else a-size
  return a
 number=lambda o:struct.unpack_from('<H',f.data,o+22)[0]
 ids={k:number(o) for k,o in s.rows.items() if k!=key}
 last=max(ids.values())+1
 assert last<32768
 f.data[start:end]=f.data[start+size:end]+f.data[start:start+size]
 f.ptr={move(a):(kind,move(v) if kind=='d' else v) for a,(kind,v) in f.ptr.items()}
 f.labels=sorted([move(a),label] for a,label in f.labels)
 f.slot_order=sorted(move(a) for a in f.slot_order)
 for o in range(start,end,size):
  struct.pack_into('<H',f.data,o+16,(o-s.i['rows'])//size)
 struct.pack_into('<H',f.data,end-size+22,last)
 s.reload()
 assert s.o(key)==end-size
 assert all(struct.unpack_from('<H',s.K.data,s.o(k)+22)[0]==v for k,v in ids.items())

def gods():
 import preview12_dawn as dawn
 import preview12_personals as personal
 from preview12_layout import v
 names=['アウロラ','ジュラ','スミルノス']
 skills=['神秘の加護（加入）','女神の結界','魔術の神智']
 s,rows=merge('Skill',[1,2,3,4])
 s.reload()
 t=SK(regular/'GameData/Person.bin')
 labels={}
 for who,skill in zip(names,skills):
  pid='PID_'+who;sid='SID_'+skill
  assert s.get(sid,8)==10
  before=t.get(pid,13)
  assert sid not in before
  # pslots and ability_views_code collect type 10 first, then 0xED
  # in forced-list order. Keep the added personal ahead of the aura.
  aura='SID_[e]FW_disp_'+dict(zip(names,['Aurora','Jurah','Smyrnos']))[who]
  idx=before.index(aura)
  assert s.get(aura,130)==0xed and not s.get(sid,130)
  assert not any(s.get(k,130)==0xed for k in before[:idx])
  s.num(sid,8,0)
  s.num(sid,130,0xed)
  t.strs(pid,13,before[:idx]+[sid]+before[idx:])
  if sid==dawn.sid:
   dawn.apply(s)
   continue
  key=s.get(sid,0)
  labels[key+'_FW12']=key
  s.sptr(sid,0,key+'_FW12')
  labels[s.get(sid,2)]=s.get(sid,2)
  for dep in s.get(sid,120):assert dep in s.rows
  assert ('IconSkill_SID_'+skill.split('（')[0]).encode() in msbtx.raw(str(v/'Layout/Textures/Icon_Skill.arc.zst'))
 personal.adjust(s)
 import preview12_blessing as blessing
 blessing.data(s,t,regular,out,stage,save)
 personal.add(s,t)
 finish_skills(s)
 s=save(s,'Skill');t=save(t,'Person')
 for name,tag in zip(blessing.names[:3],personal.tags,strict=True):
  sid='SID_FW_'+tag
  forced=t.get('PID_'+name,13)
  assert [k for k in forced if s.get(k,130)==237][0]==sid
  assert forced.count(sid)==1 and s.get(sid,154)=='IconRD_'+tag
 assert [s.get('SID_FW_ForgeBook',j) for j in (19,21,23,40,68,69)]==[8,1,0,1,0x3f400000,0x3f400000]
 assert [s.get('SID_FW_Warpath',j) for j in (19,23,24,25,38)]==[6,1017,5,1001,1]
 assert [s.get('SID_FW_GaleEye',j) for j in (23,24,25,61,63)]==[1020,4,2,30,15]
 for f in p.glob('Msg/*/Skill.msbt.zst'):
  rel=f.relative_to(p)
  if f.parent.name=='EUen':continue
  old,_=msbtx.load(str(regular/rel if (regular/rel).exists() else v/rel))
  new,_=msbtx.load(str(f))
  system,_=msbtx.load(str(f.with_name('System.msbt.zst')))
  dawn.messages(old,f.parent.name)
  label,helptext=blessing.text(f.parent.name,system)
  old.add('MSID_FW_Blessing',label,'MSID_MysticalProtection')
  old.add('MSID_H_FW_Blessing',helptext,'MSID_H_MysticalProtection')
  for k,source in labels.items():
   value=new.texts[new.labels[source]]
   if k in old.labels:old.texts[old.labels[k]]=value
   else:old.add(k,value,'MSID_MysticalProtection')
  personal.messages(old,f.parent.name)
  write(out/rel,old.encode())
  check,_=msbtx.load(str(out/rel))
  assert check.texts==old.texts
 stage('Msg/EUen/Skill.msbt.zst',(out/'Msg/USen/Skill.msbt.zst').read_bytes())
 print('Validated additive personal rows',labels)
if __name__=='__main__':gods()
