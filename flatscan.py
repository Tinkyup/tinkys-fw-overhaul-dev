import sys,re,zstandard,json; sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude')
from dump import *
from msbtx import Msbt
from collections import defaultdict
def msg(path):
    m=Msbt(zstandard.ZstdDecompressor().decompress(open(path,'rb').read(),max_output_size=1<<26)); return {k:m.texts[v] for k,v in m.labels.items()}
MOD="/home/claude/out_mod/My Fortune's Weave Mod/romfs/"
TS=msg("/home/claude/mk/romfs/Msg/USen/Skill.msbt.zst"); TI=msg(MOD+"Msg/USen/Item.msbt.zst")
def fill(b,args):
    def rep(mm):
        g=int.from_bytes(mm.group(1),'little'); i=int.from_bytes(mm.group(2),'little')
        return (args[i] if g==1 and i<len(args) else '?').encode()
    return re.sub(rb'\x0e(.{2})(.{2})(.{2})',rep,b or b'',flags=re.S).rstrip(b'\x00').decode('utf8','replace').replace('\n',' ').strip()
fs_,ss=load("/home/claude/mk/romfs/GameData/Skill.bin"); si=ss.inst[0]; st=ss.types[si['type']]; SF=st['fields']; sidx={x[3]:x for x in SF}
S={}
for r in range(si['count']):
    o=si['rows']+st['rs']*r; k=key(fs_,o)
    refs=set()
    for x in SF:
        if x[1].startswith('data'):
            v=cell(fs_,o,x)
            for y in (v if isinstance(v,list) else [v]):
                for z in (y if isinstance(y,list) else [y]):
                    if isinstance(z,str) and z.startswith('SID_'): refs.add(z)
    rolls=[]
    for a in (120,128):
        a1,c,a2=cell(fs_,o,sidx[a]),cell(fs_,o,sidx[a+2]),cell(fs_,o,sidx[a+4])
        if a1 in(1016,1017) and c==5: rolls.append((a1,a2))
    S[k]=dict(name=fill(TS.get(cell(fs_,o,SF[0])),[]),help=fill(TS.get(cell(fs_,o,SF[2])),cell(fs_,o,SF[3]) or []),refs=refs,rolls=rolls,type=cell(fs_,o,sidx[104]))
fi,si2=load(MOD+"GameData/Item.bin"); ii=si2.inst[0]; it=si2.types[ii['type']]; IF={}
for x in it['fields']: IF.setdefault(x[0],x)
I={}
for r in range(ii['count']):
    o=ii['rows']+it['rs']*r; k=key(fi,o); refs=set()
    for fn in ('装備スキル','所持スキル','使用スキル','付与スキル'):
        v=cell(fi,o,IF[fn])
        for z in (v if isinstance(v,list) else [v]):
            if isinstance(z,str) and z.startswith('SID_'): refs.add(z)
    I[k]=dict(name=fill(TI.get(cell(fi,o,IF['名前'])),[]),help=fill(TI.get(cell(fi,o,IF['ヘルプ'])),cell(fi,o,IF['引数0']) or []),refs=refs,kind=cell(fi,o,IF['種類']),use=cell(fi,o,IF['用途']))
parents=defaultdict(set)
for k,v in S.items():
    for z in v['refs']: parents[z].add(('S',k))
for k,v in I.items():
    for z in v['refs']: parents[z].add(('I',k))
def owners(k,seen=None):
    seen=seen or set(); out=set()
    for typ,p in parents.get(k,()):
        if (typ,p) in seen: continue
        seen.add((typ,p))
        if typ=='I': out.add(('I',p))
        elif S[p]['name'] and not p.startswith('SID_[e]'): out.add(('S',p))
        else: out|=owners(p,seen)
    return out
