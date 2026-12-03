import json,os,sys,struct,collections
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell
from sk import SK
V='/home/claude/gd/x/GameData/'; M='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
def path(rel): return M+rel if os.path.exists(M+rel) else V+rel
TB=SK(path('Terrain.bin'))
# cost rows
K=TB.K; S=Schema(K)
ci=[i for i in S.inst if i['name']=='地形コスト'][0]; ct=S.types[ci['type']]
COST={}
for lo,n in K.labels:
    n=n if isinstance(n,str) else K.pstr(n)
    if n and n.startswith('COST_'): COST[n]=lo
def cost_row(name):
    # label entry -> row address
    lo=COST[name]; tg=K.target(lo+0x20) if (lo+0x20) in K.ptr else None
    return tg
TJ={}
def terrain(name):
    if name not in TJ: TJ[name]=json.load(open(path('Terrains/%s.txt'%name)))
    return TJ[name]
def battlefields():
    B=IsFile(open(path('BattleField.bin'),'rb').read()); S=Schema(B); i=S.inst[0]; t=S.types[i['type']]
    return [dict(zip([f[0] for f in t['fields']][:6],[cell(B,i['rows']+t['rs']*r,f) for f in t['fields'][:6]])) for r in range(i['count'])]
def groups(fn):
    K=IsFile(open(path('Dispos/'+fn+'.bin'),'rb').read()); S=Schema(K); t=S.types[S.inst[0]['type']]; rs=t['rs']
    F={f[0]:f for f in t['fields']}; out=[]
    for lo,nm in K.labels:
        nm=K.pstr(nm) if not isinstance(nm,str) else nm
        try: c=struct.unpack_from('<H',K.data,lo+0x12)[0]; slot=K.target(lo+0x20)
        except Exception: continue
        if not slot or slot[0]!='d' or slot[1]+rs*c>len(K.data): continue
        out.append((nm,lo,[slot[1]+rs*k for k in range(c)]))
    return K,t,F,out
def tid_cost(tid):
    if not tid: return None
    if tid not in TB.rows: return 'COST_不可'
    return TB.get(tid,1)
def grid(tname, sub, rel=False):
    """dict (x,z)->[under tid, upper tid], absolute map coordinates, limited to the submap rectangle"""
    j=terrain(tname); W=32
    sm=next((s for s in j['submaps'] if s['name']==sub),None)
    ox,oz=(sm['offsetX'],sm['offsetZ']) if sm else (0,0)
    sx,sz=(sm['sizeX'],sm['sizeZ']) if sm else (j['width'],j['height'])
    g={}
    for z in range(oz,oz+sz):
        for x in range(ox,ox+sx):
            i=z*W+x
            if i<len(j['unders']): g[(x,z)]=[j['unders'][i],j['uppers'][i]]
    if sm:
        for lay,k in ((sm['unders'],0),(sm['uppers'],1)):
            for e in lay:
                c=(e['x']+ox,e['z']+oz) if rel else (e['x'],e['z'])
                if c in g: g[c][k]=e['tid']
    return g,(sx,sz),(ox,oz),sm is not None
OK={'COST_平地','COST_森林','COST_砂漠','COST_深い森','COST_浅瀬','COST_荒地'}
def valid(g,c):
    u=g.get(c)
    return bool(u) and tid_cost(u[0]) in OK and (u[1] in ('','TID_無し',None))
def bfmap():
    m={}
    for b in battlefields():
        for key in ('配置名','開示配置'):
            if b[key] and b[key] not in m: m[b[key]]=(b['地形名'],b['派生地形'] if key=='配置名' else b['開示地形'])
    return m
