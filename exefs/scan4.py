import numpy as np,struct
mem=open('main.mem','rb').read()
Z=np.load('adrp.npz'); idx,page,rd=Z['idx'],Z['page'],Z['rd']
TEXT=27546352
w=np.frombuffer(mem[:TEXT],dtype='<u4')
hits=[]
for i in np.nonzero(page==0x220a000)[0]:
    a=int(idx[i]); r=int(rd[i])
    x=int(w[a+1]) if a+1<len(w) else 0
    # ldr xR,[xR,#0xb10]
    ok=False
    for k in range(1,6):
        x=int(w[a+k])
        if (x&0xFFC00000)==0xF9400000 and ((x>>5)&31)==r and ((x>>10)&0xFFF)*8==0xb10: ok=True; break
    if not ok: continue
    # look ahead for ldr [#0xa0] and cmp w,#4 / #3 / #5
    seg=w[a:a+260]
    hasa0=any(((int(y)&0xFFC00000)==0xF9400000 and ((int(y)>>10)&0xFFF)*8==0xa0) for y in seg[:40])
    if not hasa0: continue
    for k,y in enumerate(seg):
        y=int(y)
        if (y&0xFFFFFC1F)==0x7100101F or (y&0xFFFFFC1F)==0x7100100F: pass
        if (y & 0xFF80001F)==0x7100001F and ((y>>10)&0xFFF) in (3,4,5) and not (y>>22)&1:
            hits.append((hex(a*4),hex((a+k)*4),(y>>10)&0xFFF,(y>>5)&31))
for h in hits: print(h)
