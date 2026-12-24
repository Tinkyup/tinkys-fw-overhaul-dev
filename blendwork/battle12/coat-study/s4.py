from s3 import *
def hip(r,l=.06):return {'Jnt_C_Hip':{'col':[r,l,1.]}}
W={'Mt':{1:[5,75],2:[-10,60],3:[-10,60]},'Rl':{1:[0,70],2:[-20,60],3:[-10,60]},'Rr':{1:[0,70],2:[-20,60],3:[-10,60]}}
def par(d,k,g=1.):return {x:[d,k,g] for x in('Mt','Rl','Rr')}
if __name__=='__main__':
    C=('AttackC',);b=scene('x04').b;L=leg(.12,.13);c=lambda **k:coat(b,**k)
    J=[('hip.18','x04',.45,mg(L,hip(.18),c(rad=.08)),C),('hip.21','x04',.45,mg(L,hip(.21),c(rad=.08)),C),('skirt too','x04',-.45,mg(L,c(rad=.08)),C),('skirt too hip.18','x04',-.45,mg(L,hip(.18),c(rad=.08)),C),
     ('wide','x04',-.45,mg(L,c(rad=.08,lim=W)),C),('wide d.3 k.05','x04',-.45,mg(L,c(rad=.08,lim=W,par=par(.3,.05))),C),('wide d.15 k.05','x04',-.45,mg(L,c(rad=.08,lim=W,par=par(.15,.05))),C),('wide d.2 k.02 hip.18','x04',-.45,mg(L,hip(.18),c(rad=.08,lim=W,par=par(.2,.02))),C),('d.2 k.02 nowide','x04',-.45,mg(L,c(rad=.08,par=par(.2,.02))),C),('wide d.2 g.7','x04',-.45,mg(L,c(rad=.08,lim=W,par=par(.2,.03,.7))),C)]
    with Pool(4) as p:
        for t,r in p.imap(job,J):show(t,r);print('   200:',round(r['AttackC'][6][100]),' 144:',round(r['AttackC'][6][72]))
