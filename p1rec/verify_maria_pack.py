import sys,struct;sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell,key
VAN='/home/claude/gd/x/GameData/'; OUT='/home/claude/maria_pack/04007EF01F8AE000/Playable Maria/romfs/GameData/'
def sc(F,o,f):
    try: return str(cell(F,o,f))
    except Exception: return 'ERR'
def rows(p):
    F=IsFile(open(p,'rb').read()); S=Schema(F); out={}
    for i in S.inst:
        t=S.types[i['type']]; L=[]
        for r in range(i['count']):
            o=i['rows']+t['rs']*r
            L.append((str(key(F,o)),)+tuple(sc(F,o,f) for f in t['fields']))
        out[i['name']]=L
    return F,out
allstr={}
for fn in ['Person','Profile','Item','Skill','Growth','AssetTable','Reliance','Variable','HubDispos/Hub_000']:
    d=open(OUT+fn+'.bin','rb').read(); assert len(d)%8==0 or True
    F,O=rows(OUT+fn+'.bin'); _,V=rows(VAN+fn+'.bin')
    # data section alignment
    print('==',fn,'size',len(d))
    for sh in O:
        a,b=V.get(sh,[]),O[sh]
        if len(a)!=len(b): print('  ',sh,'rows',len(a),'->',len(b))
        sa=set(a)
        diff=[r for r in b if r not in sa]
        for r in diff[:8]: print('   ',sh,'|',' '.join(r)[:230])
        if len(diff)>8: print('    ...',len(diff))
