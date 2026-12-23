exec(open('/home/claude/deliver195/native12/credna-up/common.py').read())
from scipy.spatial import cKDTree
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
Pr=M0[RN][0]; Pg=Og@C.T   # original CD_006 robe in Blender axes
print('orig vs now same count',len(Pg),len(Pr))
for nm,P in (('original CD_006',Pg),('installed hood',Pr)):
    H_=P[HOODV&~T]; mir=H_*[-1,1,1]; d,_=cKDTree(H_).query(mir)
    back=(H_[:,1]>0.02)
    print(nm,'hood verts',len(H_),'mirror gap all: median %.1f p95 %.1f max %.1f mm'%tuple(1000*np.percentile(d,[50,95,100])),'| back: median %.1f p95 %.1f max %.1f'%tuple(1000*np.percentile(d[back],[50,95,100])))
    # lower rim on the back: for x bins, the lowest hood point with y>0.03
    for side,sg in (('R',1),('L',-1)):
        row=[]
        for xb in (0.04,0.07,0.10,0.13,0.16,0.19):
            m=back&(np.abs(H_[:,0]-sg*xb)<0.012)
            if m.sum(): j=np.argmin(H_[m][:,2]); p=H_[m][j]; row.append('x%.2f z%.4f y%.4f'%(xb,p[2],p[1]))
        print('  ',side,' | '.join(row))
    # disp orig->now
print('hood moved orig->installed: max %.1f mm'%(1000*np.linalg.norm(Pr[HOODV&~T]-Pg[HOODV&~T],axis=1).max()))
# chain symmetry
d,_=cKDTree(P0).query(P0*[-1,1,1]); print('chain mirror gap median %.1f p95 %.1f max %.1f mm'%tuple(1000*np.percentile(d,[50,95,100])))
for k in (117,118,104,105,106,107,45,48):
    print(' piece',k,'centre',np.round(P0[lab==k].mean(0),4),'lowest z %.4f'%P0[lab==k][:,2].min())
dg,_=cKDTree(Pg[T]).query(Pg[T]*[-1,1,1]); print('original chain mirror gap median %.1f p95 %.1f max %.1f'%tuple(1000*np.percentile(dg,[50,95,100])))
