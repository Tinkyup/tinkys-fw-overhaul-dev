import sys,struct,json,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
R='/home/claude/repo/fefw-editor/'
u=json.load(open(R+'unit_ids.json',encoding='utf8')); j=json.load(open(R+'job_ids.json',encoding='utf8'))
keys=list(j)
a=keys.index('95a9c7ea'); b=keys.index('680b2b65')
PLAY=[int(k,16) for k in keys[a:b+1] if '下馬' not in j[k]['jp']]
print('playable classes:',len(PLAY))
raw=open('in/Auto','rb').read()
p=bytearray(core.unpack(raw))
n=len(core.SaveFile(p).units()); log=[]
for i in range(n-1,-1,-1):
    f=core.SaveFile(p); x=f.units()[i]
    have={c for c,_,_ in x.classes}
    new=[(c,(254 if (v==0 and c!=x.klass and c in PLAY) else v),fl) for c,v,fl in x.classes]
    fixed=[j['%08x'%c]['en'] for (c,v,fl),(c2,v2,_) in zip(x.classes,new) if v!=v2]
    add=[(c,254,4) for c in PLAY if c not in have]
    if add or fixed:
        p=bytearray(core.with_lists(f,x,list(x.masteries),new+add))
    log.append((u.get('%08x'%x.person,{}).get('name'),len(x.classes),len(add),fixed))
for l in log[::-1]: print(l)
open('newpayload.bin','wb').write(p)
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104)
struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p)))
struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
