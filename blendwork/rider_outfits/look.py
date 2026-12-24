"""Riders on their mount, lower half in red: python3 look.py OUT.jpg ARMOUR CLIP body body ... ('body@file.bfres.zst' shows a candidate)"""
import legs,run
from legs import *
from view import show
from PIL import Image,ImageDraw,ImageFont
def pictures(m,P,arm,cn,H=None,ks=(2,),views=((55,5),(-55,5),(90,0),(180,10)),grey=False):
    k=(m,arm);sex,a,w,h,u=P[k];b=body(m);c=Cloth(b);F=faces(b,c);v,i=np.unique(F,return_inverse=True)
    b._cs=(cape_groups(b,c),F[:0] if grey else F,v,i.reshape(-1,3)) if not grey else (cape_groups(b,c),F,v,i.reshape(-1,3))
    x=arm if arm in MCOL and not os.path.exists('/nope') else arm;tu=TUNE_FOR(m)
    return show(m,h,x,aset(a+'_'+w,cn),cn,None,ks=ks,views=views,mcol=MCOL[arm] if tu else None,tune=tu)
if __name__=='__main__':
    P=plan();out,arm,cn=sys.argv[1:4];R=[]
    def f(m):
        im=Image.fromarray(pictures(m,P,arm,cn)[1]);ImageDraw.Draw(im).text((10,8),m+' '+P[m,arm][4][0],font=ImageFont.truetype('/tmp/w/none.ttf',22) if 0 else ImageFont.truetype('DejaVuSans.ttf',22),fill=(255,255,255));return np.asarray(im)
    with Pool(4) as p:R=p.map(f,sys.argv[4:]) if 0 else list(map(f,sys.argv[4:]))
    im=np.concatenate(R);Image.fromarray(im).resize((im.shape[1]*3//4,im.shape[0]*3//4)).save(out,quality=88)
