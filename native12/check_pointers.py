"""Check relocated edges and report register/operand drift near every stock hook."""
from relocate import *
from sites import normalize
from pages import page

def audit():
    x,y=map(text_segment,(old,native))
    a,b=map(normalize,(x,y))
    sites=[]
    branches=[]
    pages=[]
    rows=[r for r in read('relocations.csv') if r['Word']]
    translated={int(r['Old'],16):int(r['New'],16) for r in rows}
    extras={int(r['Address'],16):int(r['Word'],16) for r in read('extra-words.csv')}
    for r in rows:
        p,q,w=[int(r[k],16) for k in ('Old','New','Word')]
        if p//4<len(x) and x[p//4] and not p%4:
            i,j=p//4,q//4
            drift=[k for k in range(-8,9) if a[i+k]!=b[j+k]]
            sites.append((hex(p),hex(q),len(drift),str(drift),hex(x[i]),hex(y[j]),hex(w)))
        if r['OldTarget']:
            t,u=[int(r[k],16) for k in ('OldTarget','NewTarget')]
            landing=target(w,q)
            if landing!=u:
                relay=extras[landing]
                assert relay>>26==5 and target(relay,landing)==u,r
            assert edge(w) and u%4==0 and 0<=u<4*len(y),r
            if t in translated:assert u==translated[t],(r,translated[t])
            elif u in extras:continue
            else:assert y[u//4],r
            branches.append((hex(q),hex(t),hex(u),'internal' if t in translated else 'native',int(a[t//4]!=b[u//4])))
        if w&0x9f000000==0x90000000:
            d=page(q,w)
            pages.append((hex(p),hex(q),hex(d)))
    for name,header,data in [('hook-context','Old New Drift Differences OldWord NativeWord Patch',sites),
                             ('branch-check','New Before After Kind Different',branches),
                             ('page-check','Old New Page',pages)]:
        report(name+'.csv',header,data)
        print(name,len(data))
    print('changed contexts',[(q,n) for p,q,n,*_ in sites if n>3])
    print('changed landings',set(u for q,t,u,k,d in branches if k=='native' and d))
if __name__=='__main__':audit()
