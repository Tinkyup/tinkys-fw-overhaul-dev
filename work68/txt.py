import sys,struct; sys.path.insert(0,'/home/claude'); import msbtx,zstandard
r=zstandard.ZstdDecompressor().decompress(open('/tmp/zz/Stat_Triggers_v4/romfs/Msg/USen/Skill.msbt.zst','rb').read(),max_output_size=1<<26)
M=msbtx.Msbt(r)
def txt(l,args=None):
    if not l or l not in M.labels: return None
    b=bytes(M.texts[M.labels[l]]); out=bytearray(); i=0; args=args or []
    while i<len(b):
        if b[i]==0x0e and i+6<len(b):
            g,tg,sz=struct.unpack_from('<HHH',b,i+1); prm=b[i+7:i+7+sz]; i+=7+sz
            if g==1: out+=(args[tg] if tg<len(args) else '?').encode()
            elif g==4 and sz>=2:
                parts=[];j=0
                while j+1<len(prm):
                    n=struct.unpack_from('<H',prm,j)[0]; parts.append(prm[j+2:j+2+n]); j+=2+n
                out+=parts[-1] if parts else b''
            continue
        if b[i]==0: break
        out.append(b[i]); i+=1
    return out.decode('utf-8','replace').replace('\n',' ').strip()
