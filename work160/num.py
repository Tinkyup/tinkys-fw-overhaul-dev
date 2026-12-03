import fefw_core as core
def num_at(p,u):
    t=core.tail_at(p,u.start,u.end)
    if t>=0: return t-9
    i=p.rfind(b'\x00\x04\x00\x05',u.start,u.end)
    if i<0: return None
    j=p.rfind(b'\x00\x03'+b'\x00'*6,u.start,i)
    if j<0 or i-j>16: return None
    return j-1
