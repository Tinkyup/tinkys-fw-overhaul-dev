import sys,struct,re,json,glob,os
sys.path.insert(0,'.')
from varpatch import *
R='/home/claude/out143/04007EF01F8AE000/'
def used(replacement=None):
    u=set()
    # 2026-12-13: also the IPS of retired packs that may still sit in a player's mods folder (Screen Space Reflections Max
    # Quality, removed 2026-12-07, used the gaps 0x17EEE24 / 0x17F9104; new code placed there was overwritten in Eden)
    for f in glob.glob(R+'*/exefs/*.ips')+glob.glob('/home/claude/p1rec/bak_ssrmax_removed/*.ips'):
        d = replacement[1] if replacement and f == replacement[0] else open(f,'rb').read()
        p=5
        while d[p:p+4]!=b'EEOF':
            a,n=struct.unpack_from('>IH',d,p); p+=6
            for k in range(a-0x100,a-0x100+n): u.add(k)
            p+=n
    return u
def override(name,val):
    """records replacing every read of variable `name` with the constant `val`"""
    recs=[]
    for s in sites(name):
        L=list(md.disasm(mem[s:s+4*22],s)); seen=False; done=False
        for n,x in enumerate(L[1:],1):
            if x.mnemonic=='bl' and x.op_str=='#0x65cd00': seen=True; continue
            if not seen: continue
            m=re.match(r'(w\d+), \[x0, #0x20\]$',x.op_str)
            if x.mnemonic=='ldr' and m: recs.append((x.address,asm('mov %s,#%d'%(m.group(1),val)))); done=True; break
            m=re.match(r'(x\d+), \[x0, #0x20\]$',x.op_str)
            if x.mnemonic=='ldrsw' and m: recs.append((x.address,asm('mov %s,#%d'%(m.group(1),val)))); done=True; break
            if x.mnemonic=='ldr' and x.op_str=='s0, [x0, #0x20]' and L[n+1].mnemonic=='scvtf' and L[n+1].op_str=='s8, s0':
                recs.append((x.address,asm('mov w16,#%d'%val))); recs.append((L[n+1].address,asm('scvtf s8,w16'))); done=True; break
            if x.mnemonic in ('bl','ret','retab'): break
        assert done,(name,hex(s))
    return recs
def write(folder,recs,U):
    ips=bytearray(b'IPS32')
    for a,w in sorted(recs):
        assert not any((a+k) in U for k in range(4)),(folder,hex(a))
        old=next(md.disasm(mem[a:a+4],a)); new=next(md.disasm(struct.pack('<I',w),a))
        print('   %08x  %-28s -> %s %s'%(a,old.mnemonic+' '+old.op_str,new.mnemonic,new.op_str))
        ips+=struct.pack('>IH',a+0x100,4)+struct.pack('<I',w)
    ips+=b'EEOF'
    os.makedirs(R+folder+'/exefs',exist_ok=True); open(R+folder+'/exefs/%s.ips'%bid,'wb').write(ips)
    for a,w in recs:
        for k in range(4): U.add(a+k)
if __name__=='__main__':
    U=used()
    P=[('Squads of 10',override('部隊編成_人数',10)),
       ('World Map Move 5',override('Gmap_基本移動力',5)),
       ('Blade Power Pool 200',override('Gmap_刃鳴り_パワー_最大値',200)),
       ('Blade Power Recharge 10',override('Gmap_刃鳴り_パワー_回復量_ターン',10)),
       ('More Idle Events',override('Gmap_待機イベント_発生率',40)),
       ('Better Exploration Finds',override('Gmap_探索_Bad_確率',5)+override('Gmap_探索_Good_確率',55)),
       ('Bath Always Succeeds',[(0x1436eec,asm('mov w0,#1'))])]
    assert struct.unpack_from('<I',mem,0x1436eec)[0]==b(0x1436eec,0x6fcc90,True)
    for f,r in P:
        print(f,len(r)); write(f,r,U)
