import sys,struct,capstone,re
sys.path.insert(0,'/home/claude/exefs')
mem=open('main.mem','rb').read()
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def fstart(a):
    while struct.unpack_from('<I',mem,a)[0] not in (0xD503237F,0xD503233F): a-=4
    return a
def strings_in(a,n=1500):
    out=[]; ins=list(md.disasm(mem[a:a+4*n],a)); regs={}
    for x in ins:
        if x.mnemonic=='adrp':
            r,imm=x.op_str.split(', #'); regs[r]=int(imm,16)
        elif x.mnemonic=='add' and '#' in x.op_str:
            p=x.op_str.split(', ')
            if len(p)==3 and p[1] in regs:
                try: t=regs[p[1]]+int(p[2].strip('#'),16)
                except: continue
                if 0x1a46000<=t<0x1f8d000:
                    b=mem.find(b'\x00',t); s=mem[t:b]
                    if 2<len(s)<70:
                        try: out.append((hex(x.address),s.decode()))
                        except: pass
        if x.mnemonic in ('retab','ret') and x.address>a+8: break
    return out
if __name__=='__main__':
    for h in sys.argv[1:]:
        a=fstart(int(h,16)); print('==',h,'func',hex(a)); print(strings_in(a)[:40])
