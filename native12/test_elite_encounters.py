"""Run elite_encounters.py from the built Mods IPS: class, weapons and skills of Elite Enemies for every person of the dungeons,
the short world map battles and the world map groups, at both places that make them, against the tables of
p1rec/elite_tables.py and the rules of p1rec/elite_code.py.

Real code: both hooks, the ladder, the class paths, the skill routine, the table lookup, the game's name hash. Items, classes,
skills and persons are the stage's rows. Mocked: the switch, adding a skill, max HP, string length, whether a weapon is usable, changing the
class, the refresh."""
from common import *
import numpy as np
sys.path[:0]=[str(root),str(root/'work33'),str(root/'deploy'),str(root/'p1rec'),str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages')]
from unicorn import *
from unicorn.arm64_const import *
sys.argv=['elite_tables.py']
import elite_tables as T
from part3_mix_data import Table
from isschema import Schema
from dump import cell
from elite_encounters import *
stage=work/(work/'latest.txt').read_text().strip();data=stage/'Mods/romfs/GameData'
seg=(root/'deliver195/patch12/seg10').read_bytes();blob=(stage/'Candidates/Mods.ips.disabled').read_bytes();patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=int.from_bytes(blob[k+6:k+10],'little')
r=routines(patch)
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x4000000)
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=w
image[image==0xd65f0fff]=0xd65f03c0;image[image==0xd503237f]=0xd503201f
u.mem_write(0,image.tobytes())
reg=lambda i:u.reg_read(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i)
put=lambda i,v:u.reg_write(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i,v)
Q=lambda a,v:u.mem_write(a,struct.pack('<Q',v))
q=lambda a:struct.unpack('<Q',u.mem_read(a,8))[0]
top=0x3400000
def alloc(b):
    global top;a=top;u.mem_write(a,bytes(b));top+=len(b)+15&~15;return a
def fnv(t):
    h=0xcbf29ce484222325
    for c in t.encode():h=h*0x100000001b3&0xffffffffffffffff^c
    return h
def load(file,name,size,ptr):
    """the game's table object: rows by index at +0x40, hash buckets at +0x58 / +0x60"""
    t=Table((data/file).read_bytes());rows=t.rows(name);n=1<<14;array=bytearray(8*(max(struct.unpack_from('<H',t.K.data,o+0x10)[0] for o in rows.values())+1));at={};nodes={}
    for k,o in rows.items():
        if not k:continue
        b=bytearray(t.K.data[o:o+size]);b[8:16]=struct.pack('<Q',alloc(k.encode()+b'\0'));a=at[k]=alloc(b)
        struct.pack_into('<Q',array,8*struct.unpack_from('<H',b,0x10)[0],a);nodes.setdefault(fnv(k)%n,[]).append((fnv(k),a))
    bucket=bytearray(8*n)
    for h,x in nodes.items():
        nxt=0
        for f,a in x:nxt=alloc(struct.pack('<4Q',nxt,f,f,a))
        struct.pack_into('<Q',bucket,8*h,alloc(struct.pack('<Q',nxt)))
    obj=alloc(bytes(0x80));Q(obj+0x40,alloc(array));Q(obj+0x58,alloc(bucket));Q(obj+0x60,n);Q(ptr,obj);return t,rows,at
IT,ir,items=load('Item.bin','アイテム',0x160,r['items'])
JT,jr,jobs=load('Job.bin','兵種',0x1c0,r['jobs'])
ST,sr,skills=load('Skill.bin',next(n for n in Table((data/'Skill.bin').read_bytes()).i),0x20,0x22499f0)
for k,a in jobs.items():Q(a+0x50,jobs.get(JT.get('兵種',jr[k],'上級職'),0))
index={h:k for h,k in ((struct.unpack('<H',u.mem_read(a+0x10,2))[0],k) for k,a in items.items()) if h};handle={struct.unpack('<H',u.mem_read(a+0x10,2))[0]:k for k,a in skills.items()}
P=Table((data/'Person.bin').read_bytes());row=P.rows('個人')
G=Table((data/'Growth.bin').read_bytes());lists={};fields=list(G.fields('成長リスト').values());size=G.S.types[G.i['成長リスト']['type']]['rs']
for o,name in G.K.labels:
    name=name if isinstance(name,str) else G.K.pstr(name)
    if str(name).startswith('GLID_') and (s:=G.K.target(o+0x20)) and s[0]=='d':
        lists[name]={x[0]:x[1:] for x in ([cell(G.K,s[1]+size*k,f) for f in fields] for k in range(struct.unpack_from('<H',G.K.data,o+0x12)[0]))}
at_level=lambda x,lv:next((v for v in reversed(x[:lv]) if v),None)
STRLEN=0x1a72840   # imported
UNIT,PERSON,REQ,SP=0x3000000,0x3002000,0x3003000,0x33f0000
got=[];log=[];on=1;denied=set();job_of={a:k for k,a in jobs.items()}
def back(v=None):
    for k in range(1,18):put(k,0xdead0000+k)
    if v is not None:put(0,v)
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
def hook(u,pc,size,_):
    if pc==r['gate']:back(on)
    elif pc==STRLEN:back(u.mem_read(reg(0),200).index(0))
    elif pc==STAT:assert u.mem_read(reg(1),1)==b'\0' and reg(2)==1;back(200+10*('SID_HP＋１０' in got))
    elif pc==0x853840:assert reg(0)==UNIT+0x550;got.append(handle[struct.unpack('<H',u.mem_read(reg(1),2))[0]&0xfff]);back(1)
    elif pc==USABLE:
        i=index[struct.unpack('<H',u.mem_read(reg(0),2))[0]];assert reg(1)==UNIT;back(0xff00|(i not in denied))   # only bit 0 counts
    else:assert reg(0)==UNIT+(0x758 if pc==MOUNT else 0);log.append(pc);back(0)
for p in (r['gate'],STRLEN,STAT,0x853840,USABLE,MOUNT,JOB,*REFRESH):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
def build(pid,lv,job,slots,where,kind=1,new=1,hp=200):
    """slots: (item, flags). Returns items, class, skills, current HP"""
    got.clear();log.clear();u.mem_write(UNIT,bytes(0x900));o=row[pid];b=bytearray(P.K.data[o:o+0x300]);b[8:16]=struct.pack('<Q',alloc(pid.encode()+b'\0'))
    b[0x130:0x138]=struct.pack('<Q',1 if P.get('個人',o,'成長リスト') else 0);u.mem_write(PERSON,bytes(b))
    Q(UNIT+0x188,PERSON);Q(UNIT+0x190,jobs[job]);u.mem_write(UNIT+0x1f2,bytes([lv]));u.mem_write(UNIT+0x1ec,struct.pack('<h',hp));u.mem_write(UNIT+0x1a2,b'\x20')
    for k,(i,flags) in enumerate(slots):
        if i:u.mem_write(UNIT+0x33c+8*k,struct.pack('<HBBI',struct.unpack('<H',u.mem_read(items[i]+0x10,2))[0],7,flags,0x1230+k))
    before=[bytes(u.mem_read(UNIT+0x33e+8*k,6)) for k in range(6)]
    for i in range(30):put(i,0x5555*(i+1))
    if where==BATTLE:put(20,UNIT);put(23,REQ);put(25,new);u.mem_write(REQ+0x40,struct.pack('<I',kind))
    else:put(23,UNIT)
    keep=[reg(i) for i in range(19,30)];u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(where,where+4,count=5000000)
    assert u.reg_read(UC_ARM64_REG_PC)==where+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep
    if where==BATTLE:assert reg(0)==UNIT
    else:assert reg(8)&0xffffffff==0x20
    assert u.mem_read(UNIT+0x1f2,1)[0]==lv and before==[bytes(u.mem_read(UNIT+0x33e+8*k,6)) for k in range(6)]
    return [index.get(struct.unpack('<H',u.mem_read(UNIT+0x33c+8*k,2))[0]) for k in range(len(slots))],job_of[q(UNIT+0x190)],list(got),struct.unpack('<h',u.mem_read(UNIT+0x1ec,2))[0]
WT=T.WT
def climb(i,lv):
    while i in T.NEXT and T.NEXT[i][0]<=lv:i=T.NEXT[i][1]
    return i
def role(job,slots):
    kind=next((WT.index(t) for i,_ in slots if i and (t:=T.wtype(i))),8);rank=u.mem_read(jobs[job]+0x31,1)[0];move=u.mem_read(jobs[job]+0x30,1)[0]
    if not rank:return 'SID_HP＋１０ SID_守備の大防御'
    if not 1<=move<=4:return 'SID_速さ＋３ SID_必殺守備[敵] SID_直前防御'
    if move==3:return 'SID_守備＋５ SID_力の大防御 SID_大盾'
    return {3:'SID_命中＋２０ SID_反撃射撃',5:'SID_魔力＋２ SID_魔防の大防御 SID_多重反撃術',6:'SID_魔防＋５ SID_魔防の大防御 SID_聖盾',7:'SID_魔防＋５ SID_魔防の大防御 SID_聖盾'}.get(kind,'SID_力＋３ SID_追撃防御 SID_絶対追撃')
def promote(pid,job,slots,lv):
    o=row[pid];kind=next((t for i,_ in slots if i and (t:=T.wtype(i))),None)
    if P.get('個人',o,'成長リスト') or P.K.data[o+0x30] or not kind:return job
    goal=4 if lv>=45 else 3 if lv>=35 else 2 if lv>=20 else 0
    while T.JOB[job]['ランク']<goal:
        n=T.PATH.get((job,kind)) or T.JOB[job].get('上級職')
        if not n or not T.ok_step(job,n,kind):break
        job=n
    return job
cases=0;people=[k for k in row if k and k.split('_')[1] in ('DN','GM','EN')];changed=set();up=0
for pid in people:
    o=row[pid];g=lists.get(P.get('個人',o,'成長リスト'))
    for lv in (1,20,34,45,49,50,55,60,74,75,98,99,130):
        if g:
            job='JID_'+at_level(g[0],lv);slots=[('IID_'+x,0) for c in range(3,10) if c in g and (x:=at_level(g[c],lv)) and 'IID_'+x in items][:6]
        else:job=P.get('個人',o,'兵種');slots=[(i,0) for i in P.get('個人',o,'初期アイテム') or []][:6]
        want=promote(pid,job,slots,lv);tier=(lv>=50)+(lv>=75)+(lv>=99);know=role(want,slots).split()[:tier];hp=210 if 'SID_HP＋１０' in know else 200
        for where in (BATTLE,DEPLOY):
            res=build(pid,lv,job,slots,where)
            assert res==([climb(i,lv) for i,_ in slots],want,know,hp),(pid,lv,job,slots,res,want,know)
            assert log==([MOUNT,JOB] if want!=job else [])+list(REFRESH);cases+=1
        up+=[climb(i,lv) for i,_ in slots]!=[i for i,_ in slots]
        if want!=job:changed.add(pid)
# who and what is left alone
S='PID_GM_剣盗賊_標準_冥界';sword=[('IID_銀の剣',0)];JOBX='JID_シャドーシーカー';same=(['IID_銀の剣'],JOBX,[],200)
for where in (BATTLE,DEPLOY):
    on=0;assert build(S,99,JOBX,sword,where)==same;on=1
    for pid in ('PID_レダ',next(k for k in row if k and k.startswith('PID_BD'))):assert build(pid,99,JOBX,sword,where)==same
    assert build(S,99,JOBX,[('IID_銀の剣',2),('IID_銀の槍',1)],where)[0]==['IID_銀の剣','IID_銀の槍＋３']   # a drop stays
    denied={'IID_銀の剣＋３'};assert build(S,99,JOBX,sword,where)[0]==['IID_銀の剣'];denied=set(IT.rows('アイテム'));assert build(S,99,JOBX,sword,where)[0]==['IID_銀の剣＋３'];denied=set()
    assert build(S,99,JOBX,[(None,0),('IID_傷薬',0),('IID_銀の弓',1)],where)[::2]==([None,'IID_傷薬','IID_銀の弓＋３'],['SID_命中＋２０','SID_反撃射撃'])
    assert build(S,99,JOBX,sword,where,hp=50)[3]==50;cases+=9
for kind,new in ((0,1),(2,1),(3,1),(1,0)):assert build(S,99,JOBX,sword,BATTLE,kind,new)==same;cases+=1
print('Elite encounters:',cases,'cases passed,',len(people),'persons;',up,'builds with a better weapon; promoted:',len(changed),*sorted(changed))
