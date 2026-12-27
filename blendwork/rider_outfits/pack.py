"""Pack the rider outfits: python3 pack.py [CD_042y ...] (default: all of native12/rider_outfits.py).
Takes the designed version of an outfit (../rider_design/designs; DESIGNED in native12/rider_outfits.py), from the folder BUILT if it was built there before, or runs the older recipe (peplum.py; recipes.py for peplum.OLD), renames every string of the model (mount_variant.rename) and writes
deltas/<copy>.bfres.delta = sha256 of the source, sha256 of the copy, the copy as zstd with the source as its dictionary (0.3 MB, not 3.5).
native12/rider_outfits.py files() makes the models from the game's own files with them, and the .matb with matb() below."""
import hashlib,importlib,os,re,struct,sys,zlib
import zstandard
HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(os.path.dirname(HERE))+'/'
sys.path[:0]=[HERE,REPO+'capework']
import mount_variant as mv
RAW=zstandard.DICT_TYPE_RAWCONTENT
def matb(m,old,new):
    """the source's .matb with the copy's name and recomputed texture keys"""
    a,b=old.encode(),new.encode();i=m.index(struct.pack('<I',zlib.crc32(a)));assert i>=4
    mv.LO[old]=struct.unpack_from('<I',m,i-4)[0];mv.SRCNAME[new]=old;x,y=mv.texkey(old),mv.texkey(new)
    n=m.count(x[:4]);k=m.count(x);assert n>=k>=1
    o=m.replace(x[:4],y[:4]).replace(x[4:],y[4:]).replace(a+b'_',b+b'_');assert len(o)==len(m) and o.count(y[:4])==n and o.count(y)==k and a not in o
    return o
def pack(src,b):
    d=zstandard.ZstdCompressionDict(src,dict_type=RAW);p=zstandard.ZstdCompressionParameters.from_level(12,window_log=27,enable_ldm=True)
    return hashlib.sha256(src).digest()+hashlib.sha256(b).digest()+zstandard.ZstdCompressor(dict_data=d,compression_params=p).compress(b)
def unpack(src,d):
    assert hashlib.sha256(src).digest()==d[:32],'not the file this rider version was made from'
    b=zstandard.ZstdDecompressor(dict_data=zstandard.ZstdCompressionDict(src,dict_type=RAW),max_window_size=1<<27).decompress(d[64:],max_output_size=1<<28)
    assert hashlib.sha256(b).digest()==d[32:64];return b
def designed():
    ns={};exec(re.search(r'\nDESIGNED=\(.*?\)\.split\(\)',open(REPO+'native12/rider_outfits.py',encoding='utf-8').read(),re.S).group(0),ns);return {'CD_'+b for b in ns['DESIGNED']}
DESIGNED=designed()
def one(a):
    src,new=a
    from rideredit import mpath
    raw=lambda p:zstandard.ZstdDecompressor().decompress(open(p,'rb').read(),max_output_size=1<<30)
    tmp='/tmp/%s.rider.zst'%new
    if src in DESIGNED:
        built=os.environ.get('BUILT');b=f'{built}/{src}.zst' if built else tmp
        if not built:
            import subprocess;d_=REPO+'blendwork/rider_design/';subprocess.run([sys.executable,'-c','import sys;sys.path.insert(0,sys.argv[1]);import build;from write import write;import shutil;build.make(sys.argv[2],sys.argv[3]);shutil.move(f"{sys.argv[3]}/{sys.argv[2]}.zst",sys.argv[4])',d_,src,tmp+'.d',tmp],env={**os.environ,'PYTHONPATH':os.pathsep.join([d_,HERE,REPO+'native12',REPO+'p1rec'])},check=True)
        else:
            import shutil;shutil.copy(b,tmp)
    elif os.environ.get('RIDER')=='whole':import peplum,recipes,settle;settle.seat(src,tmp)
    else:
        import peplum,recipes;(recipes if src in peplum.OLD else peplum).build(src,tmp)
    d=bytearray(raw(tmp));os.remove(tmp);n=len(d);mv.rename(d,src.encode(),new.encode());assert len(d)==n and src.encode() not in d
    s=raw(mpath(src));p=pack(s,bytes(d));assert unpack(s,p)==d
    open(f'{HERE}/deltas/{new}.bfres.delta','wb').write(p);return new,len(p)
if __name__=='__main__':
    from multiprocessing import Pool
    t=open(REPO+'native12/rider_outfits.py').read();ns={};exec(re.search(r'NAMES=.*?\nRIDERS=[^\n]*',t,re.S).group(0),ns)
    exec(re.search(r'DESIGNED=.*?\nSEAT=[^\n]*',t,re.S).group(0),ns);kind=os.environ.get('RIDER')   # near: the copies for the ostrich (wraps.py NEAR); whole: those for the wyvern (closed())
    todo=[(s,n) for n,(s,_) in ns[{'near':'NEAR','whole':'WHOLE'}.get(kind,'RIDERS')].items() if not sys.argv[1:] or s in sys.argv[1:]];os.makedirs(HERE+'/deltas',exist_ok=True)
    with Pool(min(4,os.cpu_count())) as p:r=p.map(one,todo,1)
    print(len(r),'packed,',sum(x[1] for x in r)//1000,'KB')
    if not kind:
        import subprocess
        for k in('near','whole'):subprocess.run([sys.executable,__file__,*sys.argv[1:]],env={**os.environ,'RIDER':k},check=True)
