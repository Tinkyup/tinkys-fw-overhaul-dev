"""Move empty player deployment spots off the outermost ring of the map rectangle (not playable: no vanilla unit ever stands there)."""
from lib import *
from build import parse,fp,lenient
import lib
D=lib.M+'Dispos/'; bm=bfmap(); log=[]
for d,(tn,sub) in sorted(bm.items()):
    if d.endswith('_Display') or not os.path.exists(D+d+'.bin'): continue
    g,(sx,sz_),(ox,oz),has=grid(tn,sub)
    inner=lambda c: min(c[0]-ox,c[1]-oz,ox+sx-1-c[0],oz+sz_-1-c[1])>=1
    K=IsFile(open(D+d+'.bin','rb').read()); t,rs,F,gr=parse(K); G=lambda o,n: cell(K,o,F[n])
    occ=set(); enemy=[]
    for nm,lo,rows in gr:
        if nm=='配置': continue
        for o in rows:
            x,z=G(o,'配置X'),G(o,'配置Z')
            if (x,z)!=(0,0):
                if G(o,'軍')!=0: enemy.append((x,z)); occ.update(fp(x,z,G(o,'サイズ')))
            a,b=G(o,'出現X'),G(o,'出現Z')
            if (a,b)!=(0,0): occ.add((a,b))
    changed={}
    for nm,lo,rows in gr:
        if nm=='配置': continue
        mine=[o for o in rows if G(o,'軍')==0]
        emp=[o for o in mine if G(o,'個人') is None]
        if not emp: continue
        pos={o:(G(o,'配置X'),G(o,'配置Z'),G(o,'サイズ')) for o in mine}
        bad=[o for o in emp if not all(inner(c) for c in fp(*pos[o]))]
        if not bad: continue
        good=[o for o in mine if o not in bad]
        gocc=lambda skip: {c for o in mine if o not in skip for c in fp(*pos[o])}
        ed=lambda c: min([max(abs(c[0]-e[0]),abs(c[1]-e[1])) for e in enemy] or [99])
        need=min(4,min([ed(c) for o in good for c in fp(*pos[o])] or [3]))
        for o in bad:
            seeds=[c for q in good for c in fp(*pos[q]) if lenient(g,c) and inner(c)] or [c for c in g if inner(c) and lenient(g,c) and max(abs(c[0]-pos[o][0]),abs(c[1]-pos[o][1]))<=2]
            dist={c:0 for c in seeds}; q=list(seeds)
            while q:
                c=q.pop(0)
                for dd in ((1,0),(-1,0),(0,1),(0,-1)):
                    n=(c[0]+dd[0],c[1]+dd[1])
                    if n not in dist and inner(n) and lenient(g,n) and dist[c]<8: dist[n]=dist[c]+1; q.append(n)
            taken=gocc([o])|occ; x,z,s=pos[o]
            cands=[(dd,abs(c[0]-x)+abs(c[1]-z),c) for c,dd in dist.items() if valid(g,c) and c not in taken and ed(c)>=need]
            if not cands: log.append('%s %s: no room for spot %s, LEFT'%(d,nm,(x,z))); continue
            c=min(cands)[2]; pos[o]=(c[0],c[1],0); good.append(o)
            struct.pack_into('<bb',K.data,o+F['配置X'][3],c[0],c[1]); K.data[o+F['サイズ'][3]]=0
            changed.setdefault(nm,{})[emp.index(o)]=(c[0],c[1])
            log.append('%s %s: (%d,%d) -> (%d,%d)'%(d,nm,x,z,c[0],c[1]))
    if not changed: continue
    open(D+d+'.bin','wb').write(K.encode())
    dd=d+'_Display'
    if os.path.exists(D+dd+'.bin'):
        K2=IsFile(open(D+dd+'.bin','rb').read()); t,rs,F2,gr2=parse(K2)
        for nm,lo,rows in gr2:
            if nm not in changed: continue
            emp=[o for o in rows if cell(K2,o,F2['軍'])==0 and cell(K2,o,F2['個人']) is None]
            for i,(x,z) in changed[nm].items():
                struct.pack_into('<bb',K2.data,emp[i]+F2['配置X'][3],x,z); K2.data[emp[i]+F2['サイズ'][3]]=0
        open(D+dd+'.bin','wb').write(K2.encode()); log.append('   (+ %s)'%dd)
print('\n'.join(log))
