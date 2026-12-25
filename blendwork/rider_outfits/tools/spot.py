"""python3 spot.py MD vis.json OUT.jpg [minpx] [per outfit] [codes]: a close picture of each flagged spot, spot in the middle"""
import sys,json
A=sys.argv[1:];J=A[1];OUT_=A[2];MN=int(A[3]) if len(A)>3 else 6;N=int(A[4]) if len(A)>4 else 4;CO=['CD_'+x for x in A[5:]]
sys.argv=['x',A[0],'/dev/null',__import__('os').environ.get('CL','IdleLoop')]
exec(compile(open("/tmp/wd/vis.py").read().split("if __name__==")[0],"/tmp/wd/vis.py","exec"))
def g(a):
    m,L=a;b=rider(m,f'{MDx}/{m}.zst');o=[]
    for arm,fr,k,vi,ar,t,x,y in L:
        tview.TUNE_FOR=T1 if arm in MCOL else NEWT(arm)
        W,mt,ctr=mounted(b,m,P,arm,CN,[fr])[0];yaw,pit=VW[vi];R=rot(yaw,pit).T;c=ctr-np.array([0,.05,0])+np.array([(x-WW/2)/SC,(HH*.5-y)/SC,0])@R.T
        o.append(label(picture(W,b,mt,c,yaw,pit,Wd=250,H=220,sc=700),f'{m[3:]} {arm[3:]} v{vi} {k[0]}{ar}',13))
    while len(o)<N:o.append(np.zeros((220,250,3),np.uint8))
    return np.concatenate(o,1)
if __name__=='__main__':
    D={}
    for m,arm,res,_ in json.load(open(J)):
        for r in res:
            if r[1]!='line' and r[3]>=MN and (not CO or m in CO):D.setdefault(m,[]).append((arm,*r))
    J=[]
    for m,L in D.items():
        L.sort(key=lambda q:-q[4]);s=set();K=[]
        for q in L:
            z=(q[0],q[5],q[3])
            if z in s:continue
            s.add(z);K.append(q)
        J.append((m,K[:N]))
    with Pool(3) as p:R=p.map(g,J,1)
    if R:
        n=len(R);R=np.concatenate(R)if n<9 else np.concatenate([np.concatenate(R[:(n+1)//2]),np.concatenate(R[(n+1)//2:]+([np.zeros_like(R[0])] if n%2 else []))],1);Image.fromarray(R).save(OUT_,quality=86)
    print(len(J),'outfits')
