from s4 import *
import s3
def job(a):
    tag,key,s_,rm,o,cl=a;tuck(key,s_,rmin=rm);return tag+f' mv{scene(key).moved*100:.0f}cm',run((key,o,cl,4))
if __name__=='__main__':
    b=scene('x04').b;D=lambda r,g=.85,d=.2:coat(b,rad=r,lim=W,par=par(d,.03,g))
    C=('AttackC','IdleDStart')
    J=[('leg.16','x04',-.45,.13,mg(leg(.16,.16),D(.08)),C),('leg.18/.17 r.08','x04',-.6,.11,mg(leg(.17,.18),D(.08)),C),
     ('t.7 rm.10 leg.14','x04',-.7,.10,mg(leg(.14,.14),D(.08)),C),('t.7 rm.10 leg.16 r.12','x04',-.7,.10,mg(leg(.16,.16),D(.12)),C),('same d.3','x04',-.7,.10,mg(leg(.16,.16),D(.10,.8,.3)),C),
     ('capsule','x04',-.7,.10,mg(leg(.14,.14),coat(b,rad=.05,lim=W,par=par(.2,.03,.85),capsule=True)),C)]
    with Pool(4) as p:
        for t,r in p.imap(job,J):show(t,r);print('   200:',round(r['AttackC'][6][100]),' 144:',round(r['AttackC'][6][72]))
