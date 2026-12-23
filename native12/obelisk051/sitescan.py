"""Reserved hook sites of the installed ObeliskChamber (tools/build/recomp/games/fefw/builds/<build>/main.sites, and the
built ObeliskChamber.sites) against every byte our installed IPS files write (record offset - 0x100 = main offset).
Prints sites hit (any written byte in [site, site+4)) and the nearest of our writes to each site (within 64 bytes)."""
import re,glob,os,bisect
O="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/"
def ips(p):
    b=open(p,'rb').read(); assert b[:5]==b'IPS32',p; i=5; out=[]
    while b[i:i+4]!=b'EEOF':
        off=int.from_bytes(b[i:i+4],'big'); n=int.from_bytes(b[i+4:i+6],'big'); i+=6
        if n==0: n=int.from_bytes(b[i:i+2],'big'); i+=3
        else: i+=n
        out.append((off-0x100,off-0x100+n))
    return out
W=[];mods=0
for p in sorted(glob.glob(O+'mods/*/exefs/*.ips')): r=ips(p); W+=[(a,b,p.split('/')[-3]) for a,b in r]; mods+=1
print('IPS files',mods,'records',len(W))
W.sort(); starts=[w[0] for w in W]
def sites(path):
    t=open(path).read(); return [(k,int(a,16)-0x7100000000) for k,a in re.findall(r'(?m)^(inline|entryhook|midhook|dynimm|patch|jtable)\s+(0x[\da-fA-F]+)',t)]
for nm,path in (('tools main.sites',O+'tools/build/recomp/games/fefw/builds/BDE67CF40E0FE77113188F3AA9D01DD545C6B536/main.sites'),('built ObeliskChamber.sites',O+'ObeliskChamber.sites')):
    S=sites(path); hit=[];near=[]
    for k,s in S:
        j=bisect.bisect_right(starts,s+3)
        for a,b,m in W[max(0,j-50):j]:
            if a<s+4 and b>s: hit.append((k,hex(s),m,hex(a),hex(b)))
            elif a<s+64 and b>s-64: near.append((k,hex(s),m,hex(a),hex(b)))
    print(nm,':',len(S),'sites;',len(set(s for _,s in S)),'unique; hit',len(hit),hit[:10])
    print('  writes within 64 bytes of a site:',len(near)); [print('   ',x) for x in near[:40]]
for a0 in (0xa257b8,0xa25c34): print('demo ground hook',hex(a0),'nearest site distance',min(abs(s-a0) for _,s in sites(O+'ObeliskChamber.sites')))
