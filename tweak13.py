import sys,json,struct,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude')
import fefw_core as core, fefw_save as fs
from wtype import iname
R='/home/claude/repo/fefw-editor/'
S=json.load(open(R+'skill_ids.json',encoding='utf8')); I=json.load(open(R+'item_ids.json',encoding='utf8')); U=json.load(open(R+'unit_ids.json',encoding='utf8'))
rows=list(I); irow={int(k,16):n for n,k in enumerate(rows)}
iid=lambda name: next(int(k,16) for k,v in I.items() if v['en']==name)
def eqx(h):
    r=irow[h]; return struct.pack('<HBBB3x',r if r<=532 else r+4,0,1,1)
sid=lambda name: next(int(k,16) for k,v in S.items() if v['en']==name or v['jp']==name)
raw=open('in/Auto','rb').read(); p=bytearray(core.unpack(raw)); orig=bytes(p)
def unit(name):
    f=core.SaveFile(p)
    for n,u in enumerate(f.units()):
        if U['%08x'%u.person]['name']==name: return f,u
    raise KeyError(name)
stow=[]; log=[]
def set_items(name,fn):
    global p
    f,u=unit(name); its=core.unit_items(f,u)
    N=[core.Item(i.id,i.extra,False) for i in its if not i.magic]; M=[i for i in its if i.magic]
    fn(N); p=bytearray(core.with_items(f,u,N+M))
def unequip_weapon(name):
    def fn(N):
        hit=[i for i in N if i.extra and irow[i.id]<533]
        assert len(hit)==1,(name,[iname(i.id) for i in hit]); hit[0].extra=b''; log.append('%s: %s no longer flagged equipped (spell stays equipped)'%(name,iname(hit[0].id)))
    set_items(name,fn)
def swap_acc(name,old,new):
    def fn(N):
        k=[n for n,i in enumerate(N) if iname(i.id)==old and i.extra]; assert len(k)==1,(name,old,[iname(i.id) for i in N])
        stow.append(N[k[0]].id); N[k[0]]=core.Item(iid(new),eqx(iid(new))); log.append('%s: %s -> %s'%(name,old,new))
    set_items(name,fn)
def swap_ab(name,old,new):
    global p
    f,u=unit(name); L=list(u.skill_lists[1]); o=sid(old); nw=sid(new)
    assert o in L and nw not in L and nw in u.skill_lists[5],(name,old,new)
    L[L.index(o)]=nw; p=bytearray(core.with_skill_list(f,u,2,L)); log.append('%s: %s -> %s'%(name,old,new))
for n in ('Peppe','Yang Jie','Ninae','Nydine','Olympia'): unequip_weapon(n)
f,u=unit('Tialla'); arts=[sid('攻勢指揮＋'),sid('防衛指揮＋'),sid('魔法指揮＋＋')]; assert set(arts)<=set(u.skill_lists[5]) and not u.skill_lists[0]
p=bytearray(core.with_skill_list(f,u,1,arts)); f,u=unit('Tialla'); p=bytearray(core.with_skill_list(f,u,4,arts+[i for i in u.skill_lists[3] if i not in arts])); log.append('Tialla: equipped her three command arts')
for a in [('Simon',"Giant's Ring",'Goddess Ring'),('Yang Jie','Da Mina Shield','Goddess Ring'),('Fianna','Hexlock Shield','Goddess Ring'),('Talimun','Hexlock Shield','Goddess Ring'),('Ursula','Da Mina Shield','Goddess Ring'),('Lilian','Gale Ring',"Archer's Ring"),('Tobias',"Giant's Ring",'Bolt Gem'),('Inyoni','Da Mina Shield','Bolt Gem'),('Dietrich','Gale Ring','Phantom Ring')]: swap_acc(*a)
for a in [('Tobias','Intercept','Practiced Art'),('Tahonia','Intercept','Practiced Art'),('Jasmine','歩行移動術＋','Great Counter'),('Buccar','歩行移動術＋','Great Counter'),('Dietrich','Intercept','Ravaging Arts'),('Loretta','Intercept','Resolute Stance')]: swap_ab(*a)
def addhk(N):
    assert len(N)<6; N.append(core.Item(iid('Horsekiller Bow +3'),b'')); log.append('Nuzzuo: added Horsekiller Bow +3')
set_items('Nuzzuo',addhk)
f=core.SaveFile(p); at=core.convoy_at(f); slots=core.convoy_read(f,at)
free=[n for n,s in enumerate(slots) if n<999 and not (s.item and s.qty)]
for n,h in zip(free,stow): slots[n]=core.Slot(1,core.Item(h))
p=bytearray(core.convoy_write(f,at,slots))
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104); struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p))); struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
print('\n'.join(log))
new=open('out/Auto','rb').read(); print('checksums',core.hashes_match(new), fs.SaveFile('out/Auto').verify() or 'OK')
fo=core.SaveFile(bytearray(orig)); fn=core.SaveFile(bytearray(core.unpack(new)))
touched={'Peppe','Yang Jie','Ninae','Nydine','Olympia','Tialla','Simon','Fianna','Talimun','Ursula','Lilian','Tobias','Inyoni','Dietrich','Tahonia','Jasmine','Buccar','Loretta','Nuzzuo'}
bad=[];eqbad=[]
for a,b in zip(fo.units(),fn.units()):
    nm=U['%08x'%a.person]['name']; ga=core.gear(fo,a); gb=core.gear(fn,b)
    base=((a.person,a.klass,a.flags,a.progress,a.stats,a.masteries,a.classes,a.counters,list(a.skill_lists[5]))==(b.person,b.klass,b.flags,b.progress,b.stats,b.masteries,b.classes,b.counters,list(b.skill_lists[5])) and ((ga.ride,ga.legion) if ga else None)==((gb.ride,gb.legion) if gb else None))
    full=base and a.skill_lists==b.skill_lists and [(i.id,i.extra,i.magic) for i in core.unit_items(fo,a)]==[(i.id,i.extra,i.magic) for i in core.unit_items(fn,b)]
    if not base or (nm not in touched and not full): bad.append(nm)
    its=core.unit_items(fn,b)
    wq=sum(1 for i in its if i.extra and i.extra[3]==1 and (i.magic or irow[i.id]<533)); eqn=sum(1 for i in its if not i.magic and i.extra and i.extra[3]==1 and irow[i.id]>=533)
    if wq>1 or eqn>2 or sum(not i.magic for i in its)>6: eqbad.append((nm,wq,eqn))
print('unexpected changes:',bad,'| units with >1 active attack or >2 equipment:',eqbad)
so=core.convoy_read(fo,core.convoy_at(fo)); sN=core.convoy_read(fn,core.convoy_at(fn))
print('convoy old entries intact',all((x.qty,x.item.id)==(y.qty,y.item.id) for x,y in zip(so,sN) if x.item and x.qty),'| stowed',len([1 for x,y in zip(so,sN) if not (x.item and x.qty) and y.item and y.qty]),'| tree',len(core.SaveTree.read(fn.payload).nodes))
