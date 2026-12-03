import sys,random;sys.path.insert(0,'/home/claude/lord195')
from bat2 import *
fn,blk,which=sys.argv[1:4]; path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read(); random.seed(1953)
store=(lambda f:core.reliquary_store(f)) if which=='reliq' else (lambda f:core.party_store(f))
f=core.SaveFile(core.unpack(raw))
row=ROWID[PLAN['Credna']]; pool=core.legions(f,store(f)[2])
p=f.payload; used=set()
for u in real_records(f,blk):
    a=slot(p,u)
    if a is not None and p[a]==1: used.add(struct.unpack_from('<Q',p,a+9)[0])
inst=next((l for l in pool if l.row==row and l.id not in used),None)
if inst is None:
    inst=core.Legion(row,0,random.getrandbits(63)); pool.append(inst); f=core.SaveFile(core.with_legions(f,store(f)[2],pool)); print('new pool entry')
p=f.payload
u=[u for u in real_records(f,blk) if NAME[u.person]=='Credna'][0]
j=next(x for x in range(u.end-5,u.start+10,-1) if p[x]==0x43 and p[x-5]==0x43 and p[x-10]==0x43)+5
x=j
while p[x]==0: x+=1
assert p[x]==0x43 and p[x+5]==0 and p[x+6]==1, p[x:x+8].hex()
a=x+6; tail=a+17          # "00 <number> 00 03 ..." follows the battalion entry
assert p[tail]==0 and p[tail+2]==0 and p[tail+3]==3, p[tail:tail+4].hex()
roster=(blk=='GameUserData')
if roster: p[tail+1]=0
owner=p[tail+1]
p[a:a+17]=core.Legion(row,owner,inst.id).bytes()
open(path,'wb').write(core.pack(raw,f.payload))
print(fn,'Credna ->',PLAN['Credna'],'owner/number',owner)
