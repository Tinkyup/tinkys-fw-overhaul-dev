"""Preview only: Kalla without the jade teardrop plate on her upper back. Changes no model.

The plate is one separate piece of the original CD_007 dress mesh (part 4, 283 faces)
hanging from the collar centre over the top of the bodice. The two short back laces end
on it, so this renders it removed with the laces kept and with the back laces removed too.
Inputs: geo.py and ras.py in deliver195/native12/kalla-backlace.
"""
import sys, json; sys.path[:0]=['/home/claude/deliver195/native12/kalla-backlace','/home/claude/blendwork/battle12']
from ras import *; from PIL import ImageDraw; from kalla_silhouette import shells; from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
D=Path('/home/claude/deliver195/native12/kalla-backlace'); OUT=Path('/home/claude/blendwork/battle12/review-2026-12-21')
R=Path('/home/claude/deliver195/native12/kalla-hem/export/CD_x07'); parts=json.load(open(R/'parts.json'))
off=sum(len(np.load(R/f'{j}.0.npz')['f']) for j in range(4)); z4=np.load(R/'4.0.npz'); p4,f4=z4['p'],z4['f']; g=shells(p4,f4)[f4[:,0]]
assert (g==27).sum()==283 and (g==24).sum()==356 and (g==18).sum()==72
PLATE=np.flatnonzero(g==27)+off; COLLAR=np.flatnonzero(g==24)+off; LACE=np.flatnonzero(np.isin(g,[16,18,21,36]))+off
# what touches the plate: shells with vertices within 3 mm of it
T=cKDTree(p4[np.unique(f4[g==27])])
for s in np.unique(g):
    if s==27: continue
    v=np.unique(f4[g==s]); d,_=T.query(p4[v]); n=(d<.003).sum()
    if n: print('shell',s,'faces',(g==s).sum(),'vertices within 3 mm of the plate',n,'closest mm %.2f'%(d.min()*1000))
NAME={0:'skin',1:'class dress',2:'rear ribbon',3:'skin/arms',4:'own dress',5:'garlands',6:'hip plates',-1:'NOTHING'}
def get(drop=(),tint=None):
    z=load('laces'); z['t']=np.array(z['t']).copy(); b=np.isin(z['o'],[0,3]); z['t'][b]=2; z['tex'].append(np.full((2048,2048,3),[.80,.62,.53],'f4')); z['em'].append(np.zeros((2048,2048),'f4'))
    if tint:
        for k,(sel,c) in enumerate(tint):
            z['tex'].append(np.full((2048,2048,3),c,'f4')); z['em'].append(np.zeros((2048,2048),'f4')); z['t'][sel]=3+k
    if len(drop):
        keep=np.ones(len(z['f']),bool); keep[drop]=False; z['f']=z['f'][keep]; z['t']=z['t'][keep]; z['o']=np.array(z['o'])[keep]
    return z
def exposure(a):
    k,yaw=a; box=(-.3,.3,1.0,1.45); z0=get(); z1=get(PLATE)
    _,I0,_=raster(z0,k,yaw,box,1500); _,I1,_=raster(z1,k,yaw,box,1500)
    m=np.isin(I0,PLATE); own=np.where(I1[m]>=0,np.array(z1['o'])[np.maximum(I1[m],0)],-1)
    lace=np.isin(I1[m],LACE).sum()
    return k,yaw,int(m.sum()),{NAME[int(o)]:int((own==o).sum()) for o in np.unique(own)},int(lace)
def pic(a):
    mode,yaw,box,ppm,lab=a
    z=get(PLATE) if mode=='off' else get(tint=[(COLLAR,[.95,.35,.35]),(PLATE,[.3,.5,1.])]) if mode=='tint' else get()
    im=Image.fromarray(shade(z,0,yaw,box,'x07',ppm*2)[0]); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); ImageDraw.Draw(im).text((10,8),lab,fill='white',font_size=24); return np.asarray(im)
if __name__=='__main__':
    BOTH=np.r_[PLATE,LACE]
    def pic2(a):
        mode,yaw,box,ppm,lab=a
        z={'now':lambda:get(),'tint':lambda:get(tint=[(COLLAR,[.95,.35,.35]),(PLATE,[.3,.5,1.])]),'plate':lambda:get(PLATE),'both':lambda:get(BOTH)}[mode]()
        im=Image.fromarray(shade(z,0,yaw,box,'x07',ppm*2)[0]); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); ImageDraw.Draw(im).text((10,8),lab,fill='white',font_size=22); return np.asarray(im)
    globals()['pic2']=pic2
    F=(-.62,.62,0,1.55); C=(-.24,.24,1.08,1.40)
    J=[('now',180,F,520,'Installed now'),('plate',180,F,520,'Plate removed, laces kept'),('both',180,F,520,'Plate and back laces removed'),
       ('tint',180,C,1300,'Blue: teardrop plate  Red: collar centre'),('plate',180,C,1300,'Plate removed, laces kept'),('both',180,C,1300,'Plate and back laces removed'),
       ('now',150,C,1300,'Installed now'),('plate',150,C,1300,'Plate removed, laces kept'),('both',150,C,1300,'Plate and back laces removed')]
    r=[pic2(j) for j in J]
    Image.fromarray(np.hstack(r[0:3])).save(OUT/'kalla-jade-plate-removed-back.jpg',quality=90)
    Image.fromarray(np.vstack([np.hstack(r[3:6]),np.hstack(r[6:9])])).save(OUT/'kalla-jade-plate-removed-close.jpg',quality=90)
