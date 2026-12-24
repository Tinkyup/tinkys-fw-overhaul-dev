"""Three-way audit of a port: what did the merge lose? Read only.

Compares four versions of every game table, value by value: the old game's file, the new game's file, the overhaul's
old-version file and the staged file. Unlike the merge scripts it knows nothing about what they meant to do, so a value
the merge dropped shows up here even when every format check passes.

  lost overhaul edit   overhaul differs from the old game, stage does not have it
  lost game change     the new game changed a value the overhaul left alone, stage does not have it
  both changed         the two edits differ; `stage has` says whose value won
  missing overhaul row / missing game row
  hidden by overlay    a row the overhaul edited is also in the new game's _P0/_P1/_P2 table, with another value
Later overhaul work also lands here (stage differs from all three): `later edit`.
argv: old romfs folder, new romfs folder, overhaul romfs folder, stage romfs folder, output CSV"""
import collections,csv,hashlib,struct,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'gd')]
from isfile import IsFile
from isschema import Schema
def u16(f,o):return struct.unpack_from('<H',f.data,o)[0]
def groups(f,inst,rs):
    """[(group key, first child, children)] when the sheet holds groups of rows, else None"""
    out=[]
    for r in range(inst['count']):
        p=inst['rows']+48*r
        if p+48>len(f.data):return None
        n=u16(f,p+18)
        q=f.ptr.get(p+32)
        if n==0 and q is None:
            out.append((f.target(p+8)[1] if p+8 in f.ptr else None,0,0));continue
        if q is None or q[0]!='d' or q[1]+n*rs>len(f.data) or any(u16(f,q[1]+rs*k+16)!=k for k in range(n)):return None
        out.append((f.target(p+8)[1] if p+8 in f.ptr else None,q[1],n))
    return out if any(g[2] for g in out) else None
def table(path):
    raw=path.read_bytes()
    try:f=IsFile(raw)
    except (AssertionError,struct.error):return {'(raw file)':{('file',):[{'bytes':hashlib.sha256(raw).digest()}]}}
    s=Schema(f)
    sheets={}
    for inst in s.inst:
        t=s.types[inst['type']]
        g=groups(f,inst,t['rs']) if inst['count'] else None
        rows=[]
        if g:
            for k,at,n in g:rows+=[((k,),at+t['rs']*r) for r in range(n)]
        else:rows=[((),inst['rows']+t['rs']*r) for r in range(inst['count'])]
        seen=collections.Counter()
        d={}
        for grp,o in rows:
            key=f.target(o+8)[1] if o+8 in f.ptr and f.ptr[o+8][0]=='s' else None
            vals={}
            dup=collections.Counter()
            for fn,ft,sz,fo in t['fields']:
                dup[fn]+=1
                vals[fn if dup[fn]==1 else f'{fn}#{dup[fn]}']=s.canon_bytes(o+fo,o+fo+sz)
            d.setdefault(grp+(key,),[]).append(vals)
        name=inst['name']
        while name in sheets:name=str(name)+"'"
        sheets[name]=d
    return sheets
def short(v,n=160):
    def walk(x):
        if isinstance(x,bytes):
            return str(int.from_bytes(x,'little',signed=True)) if len(x)<=4 else x.hex()
        if isinstance(x,tuple):
            if len(x)==2 and x[0] in ('str','lab'):return str(x[1])
            if x and x[0] in ('blob','blob@'):return walk(x[1])
            return '['+' '.join(walk(y) for y in x)+']'
        return str(x)
    return walk(v)[:n] if v is not None else '-'
def align(v,n,m,s):
    """Pair rows of one key: keyed rows by position within the key; rows without a unique key by best content match."""
    width=max(len(x) for x in (v,n,m,s))
    if width<=1:
        yield tuple(x[0] if x else None for x in (v,n,m,s));return
    lists=[list(x) for x in (v,n,m,s)]
    same=lambda a,b:a==b
    # exact equals first, then position among the leftovers
    used=[set() for _ in lists]
    for i,a in enumerate(lists[0]):
        row=[a]
        for j in (1,2,3):
            hit=next((k for k,b in enumerate(lists[j]) if k not in used[j] and same(a,b)),None)
            row.append(hit)
        lists[0][i]=(a,row[1:])
        for j in (1,2,3):
            if row[j] is not None:used[j].add(row[j])
    rest=[[k for k in range(len(lists[j])) if k not in used[j]] for j in (1,2,3)]
    def near(a,j):
        best=None
        for k in rest[j]:
            b=lists[j+1][k]
            score=sum(b.get(c)==x for c,x in a.items())
            if best is None or score>best[0]:best=(score,k)
        if best and best[0]*2>=len(a):
            rest[j].remove(best[1]);return best[1]
    for a,hits in lists[0]:
        for j in range(3):
            if hits[j] is None:hits[j]=near(a,j)
        yield (a,*[lists[j+1][hits[j]] if hits[j] is not None else None for j in range(3)])
    for k in list(rest[0]):
        a=lists[1][k];rest[0].remove(k);q=near(a,2)
        yield None,a,None,lists[3][q] if q is not None else None
    for k in list(rest[1]):
        a=lists[2][k];rest[1].remove(k);q=near(a,2)
        yield None,None,a,lists[3][q] if q is not None else None
    for k in rest[2]:yield None,None,None,lists[3][k]
def compare(rel,V,N,M,S,rows):
    for sh in S.keys()|N.keys()|M.keys():
        v,n,m,s=[x.get(sh,{}) for x in (V,N,M,S)]
        for k in v.keys()|n.keys()|m.keys()|s.keys():
            key=' / '.join(str(x) for x in k)
            for a,b,c,d in align(*[x.get(k,[]) for x in (v,n,m,s)]):
                put=lambda what,col='',*vals:rows.append((rel,sh,key,col,what,*[short(x) for x in vals]))
                if d is None:
                    if c is not None and a is None:put('missing overhaul row')
                    elif b is not None and (c is not None or a is None):put('missing game row')
                    elif c is not None and a is not None and b is None and c!=a:put('missing overhaul row')
                    elif a is not None and b is None and c is not None:put('row removed by the game')
                    continue
                if a is not None and c is None and m:
                    put('row the overhaul removed is back')
                for col in d:
                    w,x,y,z=[r.get(col) if r is not None else None for r in (a,b,c,d)]
                    if y is None and x is None:continue
                    if c is not None and y is not None and y!=w and x==w:
                        if z!=y:put('lost overhaul edit' if z==w else 'later edit',col,w,x,y,z)
                    elif x is not None and x!=w and (c is None or y==w or y is None):
                        if z!=x:put('lost game change' if z==w else 'later edit',col,w,x,y,z)
                    elif c is not None and b is not None and y!=w and x!=w and x!=y:
                        put('both changed, stage has '+('overhaul' if z==y else 'game' if z==x else 'other'),col,w,x,y,z)
                    elif c is not None and y is not None and x is None and z!=y:put('later edit',col,w,x,y,z)
                    elif z!=(y if c is not None else x):put('later edit',col,w,x,y,z)
def overlays(rel,new,mod,V,M,S,rows,stage):
    p=Path(rel)
    for layer in ('P0','P1','P2'):
        r=p.with_name(f'{p.stem}_{layer}.bin')
        f=next((d/r for d in (stage,new) if (d/r).is_file()),None)
        if f is None:continue
        O=table(f)
        for sh,d in O.items():
            for k,lst in d.items():
                if k[-1] is None or len(lst)!=1:continue
                m=M.get(sh,{}).get(k);v=V.get(sh,{}).get(k);s=S.get(sh,{}).get(k)
                if not s or len(s)!=1:continue
                for col,x in lst[0].items():
                    z=s[0].get(col)
                    if x==z:continue
                    a=v[0].get(col) if v else None
                    if z!=a:rows.append((str(r),sh,' / '.join(map(str,k)),col,'hidden by overlay '+('of the stage' if f.is_relative_to(stage) else 'of the game'),short(a),short(x),short(m[0].get(col)) if m else '-',short(z)))
def run(old,new,mod,stage,out):
    rows=[]
    files={p.relative_to(d).as_posix() for d in (mod,stage) for p in (d/'GameData').rglob('*.bin')}
    for rel in sorted(files):
        paths=[d/rel for d in (old,new,mod,stage)]
        eff_new=paths[1] if paths[1].is_file() else paths[0]
        have=[p if p.is_file() else None for p in (paths[0],eff_new,paths[2],paths[3])]
        if have[3] is None:have[3]=have[1]
        if have[3] is None:
            rows.append((rel,'','','','no staged file','','','',''));continue
        cache={}
        T=[cache.setdefault(p,table(p)) if p and p not in cache else cache[p] if p else {} for p in have]
        if have[2] is None:T[2]=T[0]
        compare(rel,*T,rows)
        overlays(rel,new,mod,T[0],T[2],T[3],rows,stage)
    with open(out,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow('Table Sheet Key Field Finding OldGame NewGame Overhaul Stage'.split());w.writerows(rows)
    for k,c in sorted(collections.Counter((r[0],r[4]) for r in rows).items()):print(*k,c,sep='\t')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]),sys.argv[5])
