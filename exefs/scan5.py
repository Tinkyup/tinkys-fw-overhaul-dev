import numpy as np,struct,capstone
mem=open('main.mem','rb').read()
Z=np.load('adrp.npz'); idx,page,rd=Z['idx'],Z['page'],Z['rd']
w=np.frombuffer(mem[:27546352],dtype='<u4')
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
seen=set()
for i in np.nonzero(page==0x220a000)[0]:
    a=int(idx[i]); r=int(rd[i])
    ok=any(((int(w[a+k])&0xFFC00000)==0xF9400000 and ((int(w[a+k])>>5)&31)==r and ((int(w[a+k])>>10)&0xFFF)*8==0xb10) for k in range(1,6))
    if not ok: continue
    code=mem[a*4:a*4+4*150]
    ins=list(md.disasm(code,a*4))
    # must touch the blessing list: +0x98 or +0xa0 and a tbz/ldrb #8 flag test
    txt=[(x.address,x.mnemonic,x.op_str) for x in ins]
    touches=any(('#0x98' in o or '#0xa0]' in o) for _,m,o in txt[:30])
    flag=any((m in ('ldrb','ldurb') and (o.endswith('#8]') or '#-0x80]' in o)) for _,m,o in txt)
    if not (touches and flag): continue
    for ad,m,o in txt:
        if m in ('cmp','ccmp') and ('#4' in o.split(',')[1] if ',' in o else False) and ad not in seen:
            seen.add(ad); print(hex(a*4),hex(ad),m,o)
