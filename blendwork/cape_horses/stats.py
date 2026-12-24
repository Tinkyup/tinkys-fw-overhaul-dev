import sys,pickle,re,collections,numpy as np
def _score(r):return np.mean([np.mean([a*min(d,12)/12 for a,d,g in v]) for v in r.values()]) if r else 0
def table(f):
    P,R=pickle.load(open(f,'rb'));return P,{k:(np.mean([a for v in r.values() for a,d,g in v]),np.mean([d for v in r.values() for a,d,g in v]),max(np.mean([a for a,d,g in v]) for v in r.values()),np.mean([g for v in r.values() for a,d,g in v])) for k,r in R.items()}
if __name__=='__main__':
    T=[table(f) for f in sys.argv[1:]];P=T[0][0];arms=sorted({k[1] for k in T[0][1]})
    for a in arms:print(a,'cases',sum(k[1]==a for k in T[0][1]),*[ '| mean %.1f%% over5 %d over10 %d gap %.1f'%(np.mean([v[0] for k,v in t.items() if k[1]==a]),sum(v[0]>5 for k,v in t.items() if k[1]==a),sum(v[0]>10 for k,v in t.items() if k[1]==a),np.mean([v[3] for k,v in t.items() if k[1]==a])) for _,t in T])
    b=collections.defaultdict(list)
    for k in T[0][1]:
        if all(k in t for _,t in T):b[k[0]].append([x for _,t in T for x in(t[k][0],t[k][3])])
    for m,v in sorted(b.items(),key=lambda x:-np.mean([y[0] for y in x[1]]))[:int(__import__('os').environ.get('TOP',40))]:print(m,np.mean(v,0).round(1),np.max(v,0).round(1),P[[k for k in P if k[0]==m][0]][4][:2],end='\n')
