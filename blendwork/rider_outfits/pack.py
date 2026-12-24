"""Pack copy of an approved rider outfit: python3 pack.py CD_042y CD_042q [matb donor, default the source].
Runs the recipe CD_xxxy.py, renames every string of the model (mount_variant.rename), recomputes the texture keys of the .matb
and writes models/CD_xxxq.bfres.zst / .matb.zst, which native12/rider_outfits.py puts into the 1.2 stage. The donor may be another renamed copy of
the same outfit (CD_042r, in this repository): its .matb only differs in name and keys."""
import importlib,os,struct,sys,zlib
from rideredit import *
sys.path.insert(0,REPO+'capework')
import mount_variant as mv
HERE=os.path.dirname(os.path.abspath(__file__))
raw=lambda p:zstandard.ZstdDecompressor().decompress(open(p,'rb').read(),max_output_size=1<<30)
def matb(p,old,new):
    m=raw(p);a,b=old.encode(),new.encode();i=m.index(struct.pack('<I',zlib.crc32(a)));assert i>=4
    mv.LO[old]=struct.unpack_from('<I',m,i-4)[0];mv.SRCNAME[new]=old;x,y=mv.texkey(old),mv.texkey(new)
    n=m.count(x[:4]);k=m.count(x);assert n>=k>=1
    o=m.replace(x[:4],y[:4]).replace(x[4:],y[4:]).replace(a+b'_',b+b'_');assert len(o)==len(m) and o.count(y[:4])==n and o.count(y)==k and a not in o
    return o
def main(src,new,donor=None):
    donor=donor or src;tmp='/tmp/%s.rider.zst'%src;importlib.import_module(src).build(tmp);d=bytearray(raw(tmp));os.remove(tmp);n=len(d)
    mv.rename(d,src.encode(),new.encode());assert len(d)==n and src.encode() not in d
    out={'bfres':bytes(d),'matb':matb(mpath(donor).replace('.bfres','.matb') if os.path.exists(mpath(donor).replace('.bfres','.matb')) else REPO+'out143/04007EF01F8AE000/Mods/romfs/Character/CD/%s/%s.matb.zst'%(donor[3:],donor),donor,new)}
    os.makedirs(HERE+'/models',exist_ok=True)
    for e,b in out.items():open('%s/models/%s.%s.zst'%(HERE,new,e),'wb').write(zstandard.ZstdCompressor(level=19).compress(b));print(new,e,len(b))
if __name__=='__main__':main(*sys.argv[1:])
