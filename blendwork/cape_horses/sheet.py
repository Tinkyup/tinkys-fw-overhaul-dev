"""Before/after sheet: python3 sheet.py OUT.jpg "Name,body,armour,clip" ... (settings of native12/mount_capes_table.py)"""
import sys
from view import *
from survey import *
from choose import TUNE_FOR,MCOL
from PIL import ImageDraw,ImageFont
CLASS={'CD_290':'Great Knight','CD_291':'Olhardier','CD_283':'Bardinger','CD_276':'Cataphract','CD_298':'Cavalier'}
def tile(im,t):
    d=ImageDraw.Draw(im);d.text((12,8),t,font=ImageFont.truetype('DejaVuSans.ttf',22),fill=(240,240,240));return im
if __name__=='__main__':
    P=plan();rows=[]
    for t in sys.argv[2:]:
        n,m,arm,cn=t.split(',');sex,a,w,h,u=P[m,arm];s=aset(a+'_'+w,cn);x=arm if arm in MCOL else arm+'a'
        for label,tu,mc in(('before',None,None),('after',TUNE_FOR(m),MCOL[arm])):
            im=show(m,h,x,s,cn,None,ks=(2,),views=((180,15),(140,20)),tune=tu,mcol=mc)[1];rows.append(np.asarray(tile(Image.fromarray(im),f'{n}, {label}')))
    R=[np.concatenate(rows[k:k+2],1) for k in range(0,len(rows),2)];Image.fromarray(np.concatenate(R)).save(sys.argv[1],quality=88)
