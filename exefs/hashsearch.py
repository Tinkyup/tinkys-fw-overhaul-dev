import numpy as np,sys
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
mem=open('main.mem','rb').read()
w=np.frombuffer(mem[:27546352],dtype='<u4').astype(np.int64)
# MOVZ/MOVK 64-bit: sf=1; opc movz=10 (0xD2800000), movk=11 (0xF2800000)
ismov=((w&0xFF800000)==0xD2800000)|((w&0xFF800000)==0xF2800000)
imm=(w>>5)&0xFFFF; hw=(w>>21)&3; rd=w&31
def find(h):
    parts=[(h>>(16*k))&0xFFFF for k in range(4)]
    hits=[]
    # look for hw=3 chunk then check nearby for others
    cand=np.nonzero(ismov&(hw==3)&(imm==parts[3]))[0]
    for c in cand:
        r=rd[c]; got={3}
        for k in range(max(0,c-8),min(len(w),c+8)):
            if ismov[k] and rd[k]==r and imm[k]==parts[hw[k]]: got.add(int(hw[k]))
        if len(got)==4: hits.append(int(c)*4)
    return hits
if __name__=='__main__':
    for n in sys.argv[1:]:
        h=core.fnv1_64(n.encode()); print(n,hex(h),[hex(x) for x in find(h)][:12])
