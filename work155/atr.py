import sys,struct;sys.path.insert(0,'/home/claude');import msbtx
def atr(m,l):
    rec=m.atr_recs[m.labels[l]];out=[]
    for k in m.atr_pos:
        o=struct.unpack_from('<I',rec,k)[0]-m._ob
        out.append(m.atr_tail[o:].split(b'\x00')[0].decode('utf-8','replace'))
    return out
