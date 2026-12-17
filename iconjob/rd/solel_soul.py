"""After crests.py and all Person/Skill passes. Keep the scenario skill intact."""
import crests as C
from crest_render import *
from sk import SK

C.BACK=ROOT/'p1rec/bak_solsoul'
C.BACK.mkdir(exist_ok=True)
files=[C.BIN,'GameData/Person.bin',C.ARC]
for rel in files:
    dest=C.BACK/Path(rel).name
    if not dest.exists(): shutil.copy2(MOD/rel,dest)
old='SID_魂の漲り'
new='SID_FW_SolSoul'
pid='PID_ソレル'
icon='IconRD_SolSoul'
s=SK(C.BACK/'Skill.bin')
p=SK(C.BACK/'Person.bin')
assert s.get(old,8)==11 and p.get(pid,13).count(old)==1
sys.path.insert(0,str(ROOT/'p1rec'))
from lind_data import insert, key, PAD, u, setu
pad=s.o(PAD)
number=u(s.K,pad+22)
insert(s.K,'スキル',lambda o:key(s.K,o)==old,new,s.i['count']-1,number)
setu(s.K,pad+s.t['rs']+22,number+1)
s.reload()
s.num(new,8,10)
s.sptr(new,154,icon)
# Replace only the SID pointer, retaining the paired data in this 16-byte entry.
a=p.o(pid)+p.F[13][3]
count,stride=struct.unpack_from('<HH',p.K.data,a)
assert stride==16 and count==len(p.get(pid,13))
entry=p.K.target(a+8)[1]+stride*p.get(pid,13).index(old)
assert p.K.target(entry)==('s',old)
p.K.set_ptr(entry,('s',new))
paths['solsoul']=[
    'M21 1C24 9 34 12 27 21Q20 28 13 21Q8 16 14 9L15 14Q21 9 21 1Z M3 16Q8 26 20 27Q32 26 37 16Q35 29 23 32L27 37H13L17 32Q5 29 3 16Z M5 4L6 8L10 9L6 10L5 14L4 10L1 9L4 8Z M34 2L35 6L39 7L35 8L34 12L33 8L29 7L33 6Z',
    'M20 10L22 15L26 16L22 18L20 23L18 18L14 16L18 15Z',
    'M7 24Q20 35 33 24Q20 40 7 24Z']
img=render('a solsoul')
sheet([img],6,ROOT/'deliver195/Overflowing Soul.png',1)
stage=ROOT/'deliver195/solsoul'
stage.mkdir(exist_ok=True)
sk,person,arc=[stage/Path(x).name for x in files]
s.save(sk)
p.save(person)
arc.write_bytes(C.archive({icon:img}))
s=SK(sk)
assert all(s.get(new,j)==s.get(old,j) for j in range(len(s.F)) if j not in (8,154))
assert s.get(new,8)==10 and s.get(new,154)==icon
before=SK(C.BACK/'Person.bin')
after=SK(person)
assert after.get(pid,13)==[new if k==old else k for k in before.get(pid,13)]
assert all(after.get(k,13)==before.get(k,13) for k in before.rows if k and k!=pid)
_,_,_,_,x,ts=read(arc)
orig=read(C.BACK/arc.name)[-1]
assert lookup_ok(x) and len(ts)==len(orig)+1
assert all(a.name==b.name and a.data==b.data for a,b in zip(ts,orig))
assert ts[-1].name==(icon+'^q').encode() and np.array_equal(np.array(bc7view.decode_any(ts[-1]),np.uint8),img)
for rel in files:
    name=Path(rel).name
    assert (MOD/rel).read_bytes() in ((C.BACK/name).read_bytes(),(stage/name).read_bytes())
for rel in files: shutil.copy2(stage/Path(rel).name,MOD/rel)
print('Solel personal, original effects and',len(orig),'prior icons verified')
