import sys,struct,re,json,collections
sys.path.insert(0,'.')
from ctx import fstart
from callers import callers
exec(open('charge_nocam.py').read().split("HOOK=")[0])
N=json.load(open('varnames.json'))
IDX={}
for c in callers(0x9b0840):
    v=None
    for ins in md.disasm(mem[c-24:c],c-24):
        m=re.match(r'w0, #(0x[0-9a-f]+|\d+)$',ins.op_str)
        if ins.mnemonic=='mov' and m: v=int(m.group(1),0)
        if ins.mnemonic=='mov' and ins.op_str=='w0, wzr': v=0
    IDX.setdefault(v,[]).append(c)
TABLE={'期限スキップ':48,'衣装_着せ替え無効':40}
def sites(name):
    if name in TABLE: return IDX[TABLE[name]]
    return [int(x,16) for x in N[name]]
def reads(name,show=False):
    """return list of (addr of 'ldr wN,[x0,#0x20]', reg) for each read site, or None where the pattern is not found"""
    out=[]
    for s in sites(name):
        L=list(md.disasm(mem[s:s+4*22],s)); got=None; seen=False
        for x in L[1:]:
            if x.mnemonic=='bl' and x.op_str=='#0x65cd00': seen=True; continue
            if seen:
                m=re.match(r'(w\d+), \[x0, #0x20\]$',x.op_str)
                if x.mnemonic=='ldr' and m: got=(x.address,m.group(1)); break
                if x.mnemonic in ('bl','ret','retab'): break
        out.append((s,got))
        if show:
            print('  site %x fn %x ->'%(s,fstart(s)),got and ('%x %s'%got))
            if not got:
                for x in L[:16]: print('      %08x  %s %s'%(x.address,x.mnemonic,x.op_str))
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        print(n); reads(n,True)
