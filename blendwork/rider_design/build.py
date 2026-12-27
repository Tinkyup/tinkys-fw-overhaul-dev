"""python3 build.py CD_003 OUTFOLDER : makes the designed riding version (designs/CD_003.py)"""
import sys,importlib,time
from write import *
import os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'designs'))
def make(m,out):
    g=Garment(m);importlib.import_module(m).build(g);[f() for f in getattr(g,'late',[])];
    if g.parts:st=write(g,f'{out}/{m}.zst')
    else:g._firm();g.e.save(f'{out}/{m}.zst');st={}   # nothing new to paint: cape and skirt at riding length only
    return g,st
if __name__=='__main__':
    for m in sys.argv[2:]:
        t=time.time();g,st=make(m,sys.argv[1]);cv2.imwrite(f'{sys.argv[1]}/{m}_sheet.jpg',g.sheet[0][:,:,[2,1,0]]);cv2.imwrite(f'{sys.argv[1]}/{m}_nm.jpg',np.dstack([g.sheet[1][:,:,0]*0+255,g.sheet[1][:,:,3],g.sheet[1][:,:,0]]));print(m,[(k[-22:],v[0],v[-1]) for k,v in st.items()],'%.1f s'%(time.time()-t))
