"""before (game now: normal outfit, cape fix on horses only) above, rider version below, on every mount, back and front"""
import sys,os
B=sys.argv[1:];os.environ['MD']='/tmp/w/r12';sys.argv=['x','/tmp/x'];exec(open('/tmp/wd/aud3.py').read().split("if __name__")[0])
def f(m):
    try:
        o=[]
        for new in(0,1):
            b=rider(m,f'/tmp/w/r12/{m}.zst' if new else None);r=[]
            for a in ARMS:
                if a=='CD_280' and SEX.get(m)=='男' or a not in tview.OTHER and (m,a) not in P:continue
                tview.TUNE_FOR=(T1 if new else T0) if a in MCOL else NEWT(a) if new else (lambda m:None)
                s=mounted(b,m,P,a,'IdleLoop',[.4])[0]
                r+=[picture(s[0],b,s[1],s[2]-np.array([0,.09,0]),y,q,Wd=300,H=380,sc=300) for y,q in((180,22),(-45,12))]
            o.append(np.concatenate(r,1))
        Image.fromarray(np.concatenate(o)).save(f'/tmp/wd/pg/{m}.jpg',quality=86)
    except Exception as e:return m+repr(e)
if __name__=='__main__':
    with Pool(4) as p:print([x for x in p.map(f,B,1) if x])
