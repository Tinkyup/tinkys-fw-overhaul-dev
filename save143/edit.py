import sys,struct,shutil,os; sys.path.insert(0,'/home/claude/save134')
from insp import *
SRC='/home/claude/in143/save/000/'; DST='/home/claude/out143/save/000/'
LY=0x66c6d186
OLD=struct.pack('<I',core.id_hash('SID_突進（味方）')); NEW=struct.pack('<I',core.id_hash('SID_FW_突進（騎馬）'))
SQ=core.fnv1_64('部隊編成_部隊数'.encode())&0xffffffff
def edit_slice(q,label,LOG):
    q=bytearray(q); T=core.SaveTree.read(q); f=core.SaveFile(q)
    n=0
    for s,e in zip(T._u_starts,T._u_ends):
        if struct.unpack_from('<I',q,s+8)[0]!=LY and core.SaveUnit.read(f,s).person!=LY: continue
        u=core.SaveUnit.read(f,s)
        if u.person!=LY: continue
        for i in range(s,e-3):
            if q[i:i+4]==OLD: q[i:i+4]=NEW; n+=1
    sq=[]
    for fm in core.flag_maps(f):
        for fl in fm.flags:
            if fl.hash==SQ and fl.value<8:
                if fl.wide: struct.pack_into('<i',q,fl.offset,8)
                else: q[fl.offset]=8
                sq.append((fl.value,8))
    LOG.append((label,'Lysander Charge swaps',n,'squads',sq))
    return q
def run(name):
    raw=open(SRC+name,'rb').read(); assert core.hashes_match(raw)
    p=bytearray(core.unpack(raw)); LOG=[]
    for M in embeds(p):
        size=struct.unpack_from('<I',p,M+4)[0]
        q=edit_slice(p[M+32:M+32+size],'snapshot@%d'%M,LOG); assert len(q)==size
        p[M+32:M+32+size]=q
    p=edit_slice(p,'main',LOG)
    out=core.pack(raw,p); assert core.hashes_match(out)
    open(DST+name,'wb').write(out)
    for l in LOG: print(' ',name,l)
os.makedirs(DST,exist_ok=True)
for fn in os.listdir(SRC): shutil.copy2(SRC+fn,DST+fn)
for name in ['Auto','Chapter_Ism_3_3','Chapter_Ism_3_2','Chapter_Ism_3_1','Part_Ism_3']: run(name)
