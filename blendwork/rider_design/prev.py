import sys,subprocess,re,os,glob
R='/home/user/tinkys-fw-overhaul-dev';sys.path[:0]=[R+'/blendwork/rider_outfits']
import pack,zstandard,mount_variant as mv
from rideredit import mpath
from multiprocessing import Pool
ids=sorted(os.path.basename(p)[:-3] for p in glob.glob(R+'/blendwork/rider_design/designs/*.py') if 'a.ready(' in open(p).read() or 'g.ready(' in open(p).read())
raw=lambda p:zstandard.ZstdDecompressor().decompress(open(p,'rb').read(),max_output_size=1<<30)
C=['3c123bfa','597d85a1','53497647','470b69a9','982aa09f'];g=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True).stdout
M={}
for c in C:
    t=g('show',c+':native12/rider_outfits.py').decode();ns={}
    s=t[t.index('NAMES='):];s=s[:re.search(r'\nRIDERS=[^\n]*',s).end()];exec(s,ns);M[c]={s_:n for n,(s_,_) in ns['RIDERS'].items()}
def f(m):
    for c in C:
        n=M[c].get(m)
        if not n:continue
        d=g('show',f'{c}:blendwork/rider_outfits/deltas/{n}.bfres.delta')
        if not d:continue
        try:b=bytearray(pack.unpack(raw(mpath(m)),d))
        except AssertionError as e:continue
        if len(n)!=len(m):return m,c,n,'length'
        mv.rename(b,n.encode(),m.encode());open(f'/tmp/rd/prev/{m}.zst','wb').write(zstandard.compress(bytes(b),1));return m,c,n
    return m,None
if __name__=='__main__':
    with Pool(2) as p:
        for r in p.imap(f,ids):print(*r)
