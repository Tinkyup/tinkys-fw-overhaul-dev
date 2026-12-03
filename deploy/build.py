"""Extra 1x1 deployment spots on every map that has deployment spots, and repair of spots sitting on impassable tiles.
Validity comes from the map's terrain grid (Terrains/<name>.txt + its submap for the chapter) and Terrain.bin costs."""
from lib import *
import shutil
NADD=4
BADC={'COST_不可','COST_空','COST_海',None}
def lenient(g,c):
    u=g.get(c)
    if not u or tid_cost(u[0]) in BADC or tid_cost(u[0])=='COST_無し': return False
    return not (u[1] and u[1]!='TID_無し' and tid_cost(u[1]) in BADC)
def parse(K):
    S=Schema(K); t=S.types[S.inst[0]['type']]; rs=t['rs']; F={f[0]:f for f in t['fields']}; out=[]
    for lo,nm in K.labels:
        nm=K.pstr(nm) if not isinstance(nm,str) else nm
        try: c=struct.unpack_from('<H',K.data,lo+0x12)[0]; slot=K.target(lo+0x20)
        except Exception: continue
        if not slot or slot[0]!='d' or slot[1]+rs*c>len(K.data): continue
        out.append((nm,lo,[slot[1]+rs*k for k in range(c)]))
    return t,rs,F,out
def fp(x,z,sz): return [(x,z)] if sz!=2 else [(x,z),(x+1,z),(x,z+1),(x+1,z+1)]
def plan(K,g):
    t,rs,F,gr=parse(K); G=lambda o,n: cell(K,o,F[n])
    occ={}; enemy=set()
    for nm,lo,rows in gr:
        if nm=='配置': continue
        for o in rows:
            x,z=G(o,'配置X'),G(o,'配置Z')
            if (x,z)!=(0,0):
                for c in fp(x,z,G(o,'サイズ')): occ.setdefault(c,set()).add(o)
                if G(o,'軍')!=0: enemy.add((x,z))
            a,b=G(o,'出現X'),G(o,'出現Z')
            if (a,b)!=(0,0): occ.setdefault((a,b),set()).add(o)
    res=[]
    for nm,lo,rows in gr:
        if nm=='配置': continue
        mine=[o for o in rows if G(o,'軍')==0]
        emp=[o for o in mine if G(o,'個人') is None]
        if not emp: continue
        pos={o:(G(o,'配置X'),G(o,'配置Z'),G(o,'サイズ')) for o in mine}
        def free(c,skip=()): return strictv(c) and not (occ.get(c,set())-set(skip))
        def strictv(c): return valid(g,c)
        def bfs():
            seeds=[c for o in mine for c in fp(*pos[o]) if lenient(g,c)]
            dist={c:0 for c in seeds}; q=list(seeds)
            while q:
                c=q.pop(0)
                if dist[c]>=6: continue
                for d in ((1,0),(-1,0),(0,1),(0,-1)):
                    n=(c[0]+d[0],c[1]+d[1])
                    if n not in dist and lenient(g,n): dist[n]=dist[c]+1; q.append(n)
            return dist
        moves={}; notes=[]
        # 1) repair
        for o in emp:
            x,z,sz=pos[o]; bad=[c for c in fp(x,z,sz) if not lenient(g,c)]
            if not bad: continue
            for c in fp(x,z,sz): occ[c].discard(o)
            dist=bfs() if any(lenient(g,c) for q in mine if q!=o for c in fp(*pos[q])) else {}
            if not dist:   # nothing of the group stands on a walkable tile: search around the old position
                dist={c:max(abs(c[0]-x),abs(c[1]-z)) for c in g if max(abs(c[0]-x),abs(c[1]-z))<=6 and lenient(g,c)}
            new=None
            if sz==2:
                cands=[]
                for (cx,cz),dd in dist.items():
                    f4=fp(cx,cz,2)
                    if all(free(c) for c in f4): cands.append((max(dist.get(c,9) for c in f4),abs(cx-x)+abs(cz-z),cx,cz))
                if cands: _,_,cx,cz=min(cands); new=(cx,cz,2)
            if new is None:
                cands=[(dd,abs(c[0]-x)+abs(c[1]-z),c) for c,dd in dist.items() if free(c)]
                if cands: c=min(cands)[2]; new=(c[0],c[1],0)
            if new is None: notes.append('%s spot at %s is on %s and has no valid tile nearby: left'%(nm,(x,z),g.get(bad[0]))); 
            else:
                notes.append('%s: %s spot %s (on %s) -> %s%s'%(nm,'large' if sz==2 else 'small',(x,z),(g.get(bad[0]) or ['outside'])[0],new[:2],'' if new[2]==sz else ' as a normal spot'))
                pos[o]=new; moves[rows.index(o)]=new
            for c in fp(*pos[o]): occ.setdefault(c,set()).add(o)
        # 2) add
        adds=[]
        if not nm.startswith('PlGest') and not (len(emp)==1 and len(mine)==1):
            dist=bfs(); cur=[c for o in mine for c in fp(*pos[o])]
            ed=lambda c: min([max(abs(c[0]-e[0]),abs(c[1]-e[1])) for e in enemy] or [99])
            need=min(4,min(ed(c) for c in cur))
            cx=sum(c[0] for c in cur)/len(cur); cz=sum(c[1] for c in cur)/len(cur)
            for _ in range(NADD):
                cands=[(dd,(c[0]-cx)**2+(c[1]-cz)**2,c) for c,dd in dist.items() if dd>0 and free(c) and ed(c)>=need and c not in adds]
                if not cands: break
                c=min(cands)[2]; adds.append(c); occ.setdefault(c,set()).add('new')
            if len(adds)<NADD: notes.append('%s: room for only %d of %d new spots'%(nm,len(adds),NADD))
        tmpl=next((rows.index(o) for o in emp if pos[o][2]!=2),rows.index(emp[0]))
        res.append((nm,moves,adds,tmpl,notes))
    return res
def apply(K,pl):
    for nm,moves,adds,tmpl,notes in pl:
        t,rs,F,gr=parse(K); rows=next(r for n,lo,r in gr if n==nm)
        for i,(x,z,sz) in moves.items():
            o=rows[i]; struct.pack_into('<bb',K.data,o+F['配置X'][3],x,z); K.data[o+F['サイズ'][3]]=sz
        if not adds: continue
        allids=[struct.unpack_from('<H',K.data,o+0x16)[0] for n,lo,r in gr for o in r]+[struct.unpack_from('<H',K.data,lo+0x16)[0] for n,lo,r in gr]
        src=rows[tmpl]; tb=bytes(K.data[src:src+rs]); tp={a-src:K.ptr[a] for a in K.ptr if src<=a<src+rs}
        c=len(rows); end=rows[0]+rs*c; n=len(adds)
        K.insert(end,rs*n)
        for j,(x,z) in enumerate(adds):
            o=end+rs*j; K.data[o:o+rs]=tb
            for rel,v in tp.items(): K.ptr[o+rel]=v
            struct.pack_into('<H',K.data,o+0x10,c+j); struct.pack_into('<H',K.data,o+0x16,max(allids)+1+j)
            struct.pack_into('<bb',K.data,o+F['配置X'][3],x,z); K.data[o+F['サイズ'][3]]=0
        t,rs,F,gr=parse(K); lo=next(l for n2,l,r in gr if n2==nm)
        struct.pack_into('<H',K.data,lo+0x12,c+n)
def player_layout(K):
    t,rs,F,gr=parse(K); out={}
    for nm,lo,rows in gr:
        if nm=='配置': continue
        e=[(cell(K,o,F['配置X']),cell(K,o,F['配置Z']),cell(K,o,F['サイズ'])) for o in rows if cell(K,o,F['軍'])==0 and cell(K,o,F['個人']) is None]
        if e: out[nm]=e
    return out
if __name__=='__main__':
    m=bfmap(); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); report={}
    mains=[d for d in m if not d.endswith('_Display')]
    for d in mains:
        if not os.path.exists(path('Dispos/%s.bin'%d)): continue
        tn,sub=m[d]; g,_,_,_=grid(tn,sub)
        K=IsFile(open(path('Dispos/%s.bin'%d),'rb').read())
        pl=plan(K,g)
        if not any(mv or ad for _,mv,ad,_,_ in pl): continue
        apply(K,pl); open(OUT+'/%s.bin'%d,'wb').write(K.encode())
        report[d]=[(nm,len(mv),ad,notes) for nm,mv,ad,_,notes in pl]
        # display twin: same empty-spot layout
        dd=d+'_Display'
        if os.path.exists(path('Dispos/%s.bin'%dd)):
            lay=player_layout(IsFile(open(OUT+'/%s.bin'%d,'rb').read()))
            D=IsFile(open(path('Dispos/%s.bin'%dd),'rb').read())
            t,rs,F,gr=parse(D); pl2=[]
            for nm,lo,rows in gr:
                if nm not in lay: continue
                emp=[i for i,o in enumerate(rows) if cell(D,o,F['軍'])==0 and cell(D,o,F['個人']) is None]
                if not emp: continue
                L=lay[nm]; mv={i:L[k] for k,i in enumerate(emp) if k<len(L)}
                ad=[(x,z) for x,z,sz in L[len(emp):]]
                pl2.append((nm,mv,ad,emp[0],[]))
            apply(D,pl2); open(OUT+'/%s.bin'%dd,'wb').write(D.encode())
    json.dump(report,open(OUT+'/../report.json','w'),ensure_ascii=False,indent=1)
    for d,r in report.items():
        for nm,nmv,ad,notes in r: print(d,nm,'+%d'%len(ad),ad,notes)
