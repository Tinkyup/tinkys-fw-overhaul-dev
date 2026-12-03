import sys,struct,json; sys.path.insert(0,'/home/claude/save143')
from rl import *
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
MAR=core.id_hash('PID_マーナ')
nm=lambda pid: 'Maria' if pid==MAR else U.get('%08x'%pid,{}).get('name','?')
def audit(q,label,army):
    r=route_lists(q)
    if r is None: return (label,'no roster')
    f,T,i,ks,L=r; ro=L[2]; out=[]
    for u in ro:
        t=core.tail_at(q,u.start,u.end); g=core.gear(f,u)
        out.append((nm(u.person),q[u.start+59],q[t-9],(q[t-10-15] if g and g.legion else '-')))
    have={u.person for u in ro}
    missing=[nm(x) for x in army if x not in have]
    bad=[o for o in out if o[1]!=50 or o[2] or (o[3] not in ('-',0))]
    return (label,'n',len(ro),'missing',missing,'not lv50/tagged',bad[:40])
def run(path):
    raw=open(path,'rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p); T=core.SaveTree.read(p)
    army=[u.person for u in pool_units(f,T)]
    res=[audit(p,'main',army)]
    for M in sorted(embeds(p)):
        size=struct.unpack_from('<I',p,M+4)[0]; res.append(audit(bytearray(p[M+32:M+32+size]),'snap@%d'%M,army))
    return len(army),res
if __name__=='__main__':
    for fn in sys.argv[1:]:
        try: n,res=run(fn)
        except Exception as e: print(fn,'ERR',e); continue
        print('==',fn.split('/')[-1],'army',n)
        for r in res: print('  ',r)
