"""Dungeon patrols: always five enemies, of different types (owner, 2026-12-26: "make the patrolling dungeon enemies always
have maxed size (5), make the pod diverse"). HubDispos/Dng_*.bin only; native12/patrols.py is the code half.

How the game does it: a roaming symbol's row (配置) lists its enemies in 遭遇敵 (names without PID_). Every symbol that joins a
battle is one wave, and the battle places the first five of a wave (131072 0xf53e20, 1.2 0xf5b0a0), so five is the most.

Which rows: the groups every visit uses (label キャラ_A<n>). Left alone: groups tied to one story chapter (label with a chapter,
e.g. キャラKAI_A2_1部6章: the undead hordes, one enemy each, that join as waves; the prologue; Digamma) and the runaway thief
(シンボル_人逃亡下水道).
New list: the symbol's own first enemy, its other types, then types it lacks. Humans: one each of blade, lance, bow, mage and
fist / monk, men and women. Beasts, bugs, machines: their own family, different types first, then different variants. A large
unit (bear, sandworm, large Titanis) is added only where the dungeon already has that one, never a second one. Parts 1-2 / Part 3 versions (_冥界)
stay what they are. Only persons the game has.
Stored: the five new names, then the original ones. patrols.py takes the first five, or the original with Original Difficulty on.
A row with more than five names is one of these, so a finished file is only checked.

argv: SOURCE folder(s) with Dng_*.bin, last one wins ... OUT folder. Writes only files that change."""
import sys,struct,re,zlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'p1rec'),str(root),str(root/'gd')]
from isfile import IsFile
from isschema import Schema
from dump import cell,key
SIZE=5
ROLES={'blade':('剣盗賊','斧盗賊','剣士'),'lance':('槍重装歩兵','歩行兵士','重装歩兵'),'bow':('弓盗賊',),
       'mage':('炎呪い師','雷呪い師','風呪い師','氷呪い師'),'monk':('籠手盗賊','僧兵','修道士')}
SKELETON={'スケルトン剣歩兵':'blade','スケルトン槍歩兵':'lance','スケルトン弓歩兵':'bow'}
WEAK=('剣盗賊','斧盗賊','弓盗賊')          # the kinds with a 標準_弱 person
BEASTS={ # family: kinds, each with its variants; the last kind is large
    'animals':(('タテジマオオカミ',('標準','速さ強化','技強化','アサシン型_HP劣化')),('アトラスベア小',('速さ強化','技強化','アサシン型')),('アトラスベア',('標準','力強化','技強化'))),
    'bugs':(('ワラジムシ',('標準','速さ強化','HP強化_守備劣化')),('サンドバアル',('標準','速さ強化','守備強化_力劣化')),('サンドヴィーグル',('標準','力強化_守備劣化','守備強化_HP劣化')),('砂虫',('標準','魔防強化','力強化'))),
    'machines':(('タイタニス小型',('標準','アサシン型','守備強化')),('タイタニス大型',('標準',)))}
GIANT='巨人'
KINDS=sorted([k for v in ROLES.values() for k in v]+list(SKELETON)+[k for f in BEASTS.values() for k,_ in f]+[GIANT],key=len,reverse=True)
def split(name):
    """DN_女剣盗賊_標準_冥界 -> (女, 剣盗賊, 標準_冥界); None when it is no kind of these"""
    m=re.fullmatch(r'DN_(女?)(%s)_(.+)'%'|'.join(KINDS),name)
    return m and m.groups()
def role(kind):return SKELETON.get(kind) or next((r for r,v in ROLES.items() if kind in v),None)

def humans(names,seed):
    out=[];kinds=set()
    for n in names:                      # its own types first
        k=split(n)[1]
        if k not in kinds:kinds.add(k);out.append(n)
    suffix=split(names[0])[2];hell=any(split(n)[2].endswith('冥界') or split(n)[1] in SKELETON for n in names)
    woman=bool(split(out[-1])[0]);order=list(ROLES);order=order[seed%5:]+order[:seed%5];have={role(k) for k in kinds}
    for r in order:
        if len(out)>=SIZE:break
        if r in have:continue
        pool=[k for k in ROLES[r] if k not in kinds];k=pool[(seed//5)%len(pool)]
        if suffix=='アラゴ軍':s=suffix
        elif suffix=='標準_弱':s='標準_弱' if k in WEAK else '標準'
        else:s='標準_冥界' if hell else '標準'
        woman=not woman;out.append('DN_%s%s_%s'%('女'*woman,k,s));kinds.add(k)
    return out[:SIZE]

def beasts(names,seed,family,large):
    """large: the large kinds this dungeon already has"""
    end='_冥界' if split(names[0])[2].endswith('冥界') else ''
    out=list(dict.fromkeys(names))[:SIZE];big=family[-1][0]
    kinds=[split(n)[1] for n in out]
    if big in large and big not in kinds and len(out)<SIZE:
        v=family[-1][1];out.append('DN_%s_%s%s'%(big,v[seed%len(v)],end));kinds.append(big)
    small=family[:-1];turn=0
    while len(out)<SIZE:                 # the small kind it has least of, a variant it lacks
        k,v=min(small,key=lambda f:(kinds.count(f[0]),(small.index(f)+seed)%len(small)))
        new=[n for n in ('DN_%s_%s%s'%(k,x,end) for x in v[seed%len(v):]+v[:seed%len(v)]) if n not in out]
        if not new:                      # all variants in use (machines have three): repeat them in turn
            new=['DN_%s_%s%s'%(k,v[(seed+turn)%len(v)],end)];turn+=1
        out.append(new[0]);kinds.append(k)
    return out

def compose(names,part3,seed,large):
    """part3: the symbol itself is an Underworld (_冥界) one"""
    if any(split(n) is None for n in names):return None
    kinds=[split(n)[1] for n in names]
    if all(role(k) for k in kinds):return humans(names,seed)
    if kinds==[GIANT]:                   # like the game's own 冥界巨人団: a giant and skeletons, here with a mage
        m=ROLES['mage'][seed%4]
        return names+['DN_%s_標準'%k for k in SKELETON]+['DN_%s_標準%s'%(m,'_冥界'*part3)]
    for f in BEASTS.values():
        if set(kinds)<={k for k,_ in f}:return beasts(names,seed,f,large)

def rows(K):
    """(group label, row address, field table) of every symbol with a 遭遇敵 list"""
    S=Schema(K)
    for i in S.inst:
        t=S.types[i['type']];F={}
        for f in t['fields']:F.setdefault(f[0],f)
        if '遭遇敵' not in F:continue
        for g in range(i['count']):
            at=i['rows']+48*g;n=struct.unpack_from('<H',K.data,at+0x12)[0]
            if not n:continue
            first=K.target(at+0x20)[1]
            for r in range(n):
                o=first+t['rs']*r
                if struct.unpack_from('<H',K.data,o+F['遭遇敵'][3])[0]:yield key(K,at),o,F
def patrol(label,symbol):return bool(re.fullmatch(r'キャラ_A\d+',label or '')) and '逃亡' not in (symbol or '')

def plan(raw,name):
    """[(row number, original names, five names or None when the row stays)]"""
    K=IsFile(raw);R=list(rows(K));out=[]
    get=lambda o,F,f:cell(K,o,F[f])
    regular=[(o,F) for l,o,F in R if patrol(l,get(o,F,'シンボル'))]
    large={split(n)[1] for o,F in regular for n in get(o,F,'遭遇敵') if split(n)}&{f[-1][0] for f in BEASTS.values()}
    for n,(l,o,F) in enumerate(R):
        old=get(o,F,'遭遇敵');new=None
        if patrol(l,get(o,F,'シンボル')):
            seed=zlib.crc32(f'{name}/{n}'.encode())
            new=compose(old,(get(o,F,'個人') or '').endswith('冥界'),seed,large)
            if new is None:print('  left alone:',name,n,get(o,F,'シンボル'),old)
            elif new==old:new=None
        out.append((n,old,new))
    return out

def build(raw,name):
    P=plan(raw,name);assert all(len(old)<=SIZE+1 for _,old,_ in P),(name,'already done, use the original file')
    if not any(new for *_,new in P):return None
    K=IsFile(raw);assert K.encode()==raw
    for n,old,new in P:
        if new:
            _,o,F=list(rows(K))[n];a=o+F['遭遇敵'][3];cnt,es=struct.unpack_from('<HH',K.data,a);assert (cnt,es)==(len(old),8)
            arr=K.append(bytes(8*(SIZE+cnt)))
            for i,s in enumerate(new+old):K.set_ptr(arr+8*i,('s',s))
            struct.pack_into('<H',K.data,a,SIZE+cnt);K.set_ptr(a+8,('d',arr))
    return K.encode()

def verify(now,raw,name,persons):
    A,B=IsFile(raw),IsFile(now);P=plan(raw,name);RA,RB=list(rows(A)),list(rows(B));assert len(RA)==len(RB)==len(P)
    at={}
    for (l,o,F),(m,q,G),(n,old,new) in zip(RA,RB,P):
        assert (l,o)==(m,q) and list(F)==list(G)
        got=cell(B,q,G['遭遇敵'])
        assert got==(new+old if new else old)
        if new:
            assert len(new)==SIZE and new[0]==old[0] and {'PID_'+x for x in new}<=persons,(name,new)
            at[o+F['遭遇敵'][3]]=1
    # nothing else moved: same bytes and pointers up to the old end, but for the count and pointer of the lists written
    skip={a+i for a in at for i in (0,1)}
    end=len(A.data);assert all(x==y for i,(x,y) in enumerate(zip(A.data,B.data[:end])) if i not in skip and i&~7 not in A.ptr)
    assert {a:A.target(a) for a in A.ptr if a-8 not in at}=={a:B.target(a) for a in B.ptr if a<end and a-8 not in at}
    assert A.labels==B.labels
    return P

def persons(path):
    K=IsFile(Path(path).read_bytes());S=Schema(K);i=next(i for i in S.inst if i['name']=='個人');rs=S.types[i['type']]['rs']
    return {key(K,i['rows']+rs*r) for r in range(i['count'])}

def run(sources,out,person):
    """sources: {file name: original bytes}. Returns {file name: plan} of the files written"""
    out=Path(out);out.mkdir(parents=True,exist_ok=True);people=persons(person);done={}
    for name,raw in sorted(sources.items()):
        new=build(raw,name)
        if new is None:continue
        done[name]=verify(new,raw,name,people);(out/name).write_bytes(new)
    return done
def main(argv):
    src={p.name:p.read_bytes() for d in argv[:-1] for p in Path(d).glob('Dng_*.bin')};assert src
    done=run(src,argv[-1],root/'out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin')
    n=sum(bool(x[2]) for P in done.values() for x in P)
    print(len(done),'files,',n,'patrols changed')
if __name__=='__main__':main(sys.argv[1:])
