import sys, json; sys.path[:0]=['/home/claude/deliver195/native12/kalla-backlace','/home/claude/blendwork/battle12']
from ras import *; import ras; from PIL import ImageDraw; from kalla_silhouette import shells
from concurrent.futures import ProcessPoolExecutor
OPT=Path('/home/claude/deliver195/native12/kalla-backopt'); OUT=Path('/home/claude/blendwork/battle12/review-2026-12-21')
R=Path('/home/claude/deliver195/native12/kalla-hem/export/CD_x07')
off=sum(len(np.load(R/f'{j}.0.npz')['f']) for j in range(4)); z4=np.load(R/'4.0.npz'); g=shells(z4['p'],z4['f'])[z4['f'][:,0]]
S=lambda *s: np.flatnonzero(np.isin(g,s))+off
PLATE,SHORT,LONG,CC=S(27),S(16,36),S(18,21),S(24)
BLUE,RED,YEL,MAG=[.3,.5,1.],[.95,.35,.35],[1,.85,.2],[.9,.3,.9]
def battle(drop=(),add=(),tint=()):
    z=ras.load('laces'); z['t']=np.array(z['t']).copy(); z['o']=np.array(z['o']); b=np.isin(z['o'],[0,3]); z['t'][b]=2
    z['tex'].append(np.full((2048,2048,3),[.80,.62,.53],'f4')); z['em'].append(np.zeros((2048,2048),'f4')); z['p']=z['p'][:1]
    for k,(sel,c) in enumerate(tint): z['tex'].append(np.full((2048,2048,3),c,'f4')); z['em'].append(np.zeros((2048,2048),'f4')); z['t'][sel]=3+k
    for nm in add:
        q=np.load(OPT/f'{nm}.npz'); n=z['p'].shape[1]; z['p']=np.concatenate([z['p'],q['p'][:1]],1); z['f']=np.vstack([z['f'],q['f']+n]); z['uv']=np.vstack([z['uv'],q['uv']]); z['t']=np.r_[z['t'],[1]*len(q['f'])]; z['o']=np.r_[z['o'],[9]*len(q['f'])]
    if len(drop):
        keep=np.ones(len(z['f']),bool); keep[np.r_[tuple(drop)]]=False; z['f']=z['f'][keep]; z['t']=z['t'][keep]; z['o']=z['o'][keep]
    return z
def original(tint=False):
    B=np.load('/home/claude/deliver195/native12/kalla-hearts/base007.npz'); ids=np.load(OPT/'orig_ids.npz')
    dress=np.asarray(Image.open('/home/claude/deliver195/native12/kalla-hearts/CD_007_BC.png').convert('RGB').resize((2048,2048))).astype('f4')/255
    z=dict(p=B['p'],f=B['f'],uv=B['uv'],t=np.array(B['t']).copy(),o=B['o'],keys=['bind'],tex=[dress,np.full((2048,2048,3),[.80,.62,.53],'f4')],em=[np.zeros((2048,2048),'f4')]*2)
    if tint:
        for k,(nm,c) in enumerate((('plate',BLUE),('collar centre',RED),('short laces',YEL),('long laces',MAG))):
            z['tex'].append(np.full((2048,2048,3),c,'f4')); z['em'].append(np.zeros((2048,2048),'f4')); z['t'][ids[nm]]=2+k
    return z
TINT=[(PLATE,BLUE),(CC,RED),(SHORT,YEL),(LONG,MAG)]
V={'orig':lambda:original(),'orig-t':lambda:original(True),'now':lambda:battle(),'now-t':lambda:battle(tint=TINT),
   'a':lambda:battle(drop=(PLATE,SHORT,LONG)),'b':lambda:battle(drop=(PLATE,SHORT),add=('b',)),'d':lambda:battle(drop=(PLATE,SHORT,LONG),add=('d',)),'e':lambda:battle(drop=(SHORT,LONG))}
def one(a):
    v,yaw,box,ppm,lab=a; im=Image.fromarray(shade(V[v](),0,yaw,box,'x07',ppm*2)[0]); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); ImageDraw.Draw(im).text((10,8),lab,fill='white',font_size=21); return np.asarray(im)
if __name__=='__main__':
    C=(-.24,.24,1.08,1.40); C3=(-.24,.24,1.08,1.40)
    J=[('orig',180,C,1300,'Original outfit'),('orig-t',180,C,1300,'Blue plate, red collar centre, yellow/pink laces'),('now',180,C,1300,'Battle outfit now'),('now-t',180,C,1300,'Blue plate, red collar centre, yellow/pink laces'),
       ('now',180,C,1150,'c  As now'),('a',180,C,1150,'a  Nothing'),('b',180,C,1150,'b  Plate off, laces re-run'),('d',180,C,1150,'d  One gold cord'),('e',180,C,1150,'e  Plate kept, laces off'),
       ('now',150,C3,1150,'c  As now'),('a',150,C3,1150,'a  Nothing'),('b',150,C3,1150,'b  Plate off, laces re-run'),('d',150,C3,1150,'d  One gold cord'),('e',150,C3,1150,'e  Plate kept, laces off')]
    with ProcessPoolExecutor(5) as ex: r=list(ex.map(one,J))
    Image.fromarray(np.vstack([np.hstack(r[0:2]),np.hstack(r[2:4])])).save(OUT/'kalla-back-original-wiring.jpg',quality=90)
    Image.fromarray(np.vstack([np.hstack(r[4:9]),np.hstack(r[9:14])])).save(OUT/'kalla-back-options.jpg',quality=90)
