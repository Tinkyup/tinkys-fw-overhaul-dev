"""Preview only: Kalla without the two lace crosses on her back. Changes no model.

The laces are four separate pieces of the original CD_007 dress mesh (part 4),
232 faces in all, every face in the lace purple of Kalla_Base. This renders the
installed export with and without them and counts what the lace pixels cover once
they are gone. Inputs: geo.py and ras.py in deliver195/native12/kalla-backlace.
"""
import sys, json; sys.path[:0]=['/home/claude/deliver195/native12/kalla-backlace','/home/claude/blendwork/battle12']
from ras import *; from PIL import ImageDraw; from kalla_silhouette import shells
from concurrent.futures import ProcessPoolExecutor
D=Path('/home/claude/deliver195/native12/kalla-backlace'); OUT=Path('/home/claude/blendwork/battle12/review-2026-12-21')
R=Path('/home/claude/deliver195/native12/kalla-hem/export/CD_x07'); parts=json.load(open(R/'parts.json'))
def lace_faces():
    base=np.asarray(Image.open(R/'Kalla_Base.png').convert('RGB')).astype(int); off=0; out=[]
    for j,pt in enumerate(parts):
        z=np.load(R/f'{j}.0.npz'); p,f,uv=z['p'],z['f'],z['uv']
        if j==4:
            c=base[((uv[f].mean(1)%1)*2048).astype(int)[:,1],((uv[f].mean(1)%1)*2048).astype(int)[:,0]]
            g=shells(p,f)[f[:,0]]; pur=(abs(c-[48,40,64]).sum(1)<40)&(p[f].mean(1)[:,2]<-.03)
            sel=[x for x in np.unique(g[pur]) if pur[g==x].mean()>.9]; m=np.isin(g,sel); assert m.sum()==232,m.sum(); out=np.flatnonzero(m)+off
        off+=len(f)
    return out
LACE=lace_faces()
NAME={0:'skin (419a body)',1:'class dress',2:'rear ribbon',3:'skin/arms (007 body)',4:'own dress (collar, bodice)',5:'garlands',6:'hip plates',-1:'NOTHING (hole/background)'}
def get(drop):
    z=load('laces'); z['t']=np.array(z['t']).copy(); b=np.isin(z['o'],[0,3]); z['t'][b]=2; z['tex'].append(np.full((2048,2048,3),[.80,.62,.53],'f4')); z['em'].append(np.zeros((2048,2048),'f4'))
    if drop:
        keep=np.ones(len(z['f']),bool); keep[LACE]=False; z['f']=z['f'][keep]; z['t']=z['t'][keep]; z['o']=np.array(z['o'])[keep]
    return z
def exposure(a):
    k,yaw=a; box=(-.3,.3,1.0,1.45); z0=get(False); z1=get(True)
    _,I0,_=raster(z0,k,yaw,box,1500); _,I1,_=raster(z1,k,yaw,box,1500)
    m=np.isin(I0,LACE); own=np.where(I1[m]>=0,np.array(z1['o'])[np.maximum(I1[m],0)],-1)
    return k,yaw,int(m.sum()),{NAME[int(o)]:int((own==o).sum()) for o in np.unique(own)}
def pic(a):
    drop,yaw,box,ppm,lab=a; im=Image.fromarray(shade(get(drop),0,yaw,box,'x07',ppm*2)[0]); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); ImageDraw.Draw(im).text((10,8),lab,fill='white',font_size=24); return np.asarray(im)
if __name__=='__main__':
    keys=list(np.load(D/'laces.npz')['keys']); print('poses',keys)
    jobs=[(k,y) for k in range(len(keys)) for y in (180,150,210)]
    with ProcessPoolExecutor(4) as ex:
        for k,yaw,n,d in ex.map(exposure,jobs): print(keys[k],yaw,'lace pixels',n,'shows',d,flush=True)
        F=(-.62,.62,0,1.55); C=(-.24,.24,1.08,1.40)
        J=[(False,180,F,640,'Installed now'),(True,180,F,640,'Back laces removed (preview)'),(False,150,C,1700,'Installed now'),(True,150,C,1700,'Back laces removed (preview)'),(False,180,C,1700,'Installed now'),(True,180,C,1700,'Back laces removed (preview)')]
        r=list(ex.map(pic,J))
    Image.fromarray(np.hstack(r[0:2])).save(OUT/'kalla-back-laces-removed-back.jpg',quality=90)
    Image.fromarray(np.vstack([np.hstack(r[4:6]),np.hstack(r[2:4])])).save(OUT/'kalla-back-laces-removed-close.jpg',quality=90)
