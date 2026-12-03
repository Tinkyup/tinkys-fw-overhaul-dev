from lib import *
import re,collections,glob,lib
P=SK(path('Person.bin'))
side={}
for f in glob.glob(lib.M+'Dispos/SC1*.bin'):
    fn=os.path.basename(f)[:-4]
    K,t,F,gr=groups(fn)
    for nm,lo,rows in gr:
        for o in rows:
            p=cell(K,o,F['個人'])
            if p: side.setdefault(p,set()).add(cell(K,o,F['軍']))
G=collections.defaultdict(list)
for pid in P.rows:
    m=re.match(r'PID_(SC1[1-4]_?\d\d)',pid)
    if m and P.get(pid,34): G[m.group(1)].append(pid)
tot=collections.Counter(); ex=[]
for k,ps in sorted(G.items()):
    boss=[p for p in ps if 'SID_撃破対象' in (P.get(p,13) or [])]
    guest=[p for p in ps if p not in boss and side.get(p)=={0}]
    sol=[p for p in ps if p not in boss and p not in guest]
    vs=[P.get(p,34) for p in sol]; lo,hi=(min(vs),max(vs)) if vs else (0,0)
    f=lambda v: 2 if hi==lo else 1+round(3*(v-lo)/(hi-lo))
    line=[]
    for p in ps:
        v=P.get(p,34)
        n=5 if p in boss else (min(5,max(1,f(v))) if p in guest else f(v))
        if v<=n: n=v   # never raise
        P.num(p,34,n); tot['boss' if p in boss else 'guest' if p in guest else 'soldier']+=1
        line.append('%s %d>%d'%(p.split('_',3)[-1][:8]+('*' if p in boss else '+' if p in guest else ''),v,n))
    ex.append(k+': '+', '.join(sorted(set(line))))
P.save(lib.M+"Person.bin")
print(tot); print('\n'.join(ex[:14])); 
