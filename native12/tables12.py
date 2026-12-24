"""Native 1.2 table transformations for the 09be0914 WIP."""
from common import *
from isfile import IsFile
from isschema import Schema
from transplant import Merger
from dump import key,cell
from sk import SK
def sheet(f,j):
    s=Schema(f)
    i=s.inst[j]
    return i,s.types[i['type']]
def offsets(f,j):
    i,t=sheet(f,j)
    return [i['rows']+r*t['rs'] for r in range(i['count'])]
def values(f,j):
    i,t=sheet(f,j)
    return [(key(f,o),tuple(str(cell(f,o,q)) for q in t['fields'])) for o in offsets(f,j)]
def replace_sheet(dst,src,j):
    """Transplant a complete native sheet, including schema, labels and references."""
    i,t=sheet(dst,j)
    u,v=sheet(src,j)
    assert i['name']==u['name']
    start=i['rows']
    end=start+i['count']*t['rs']
    n=u['count']*v['rs']
    gap=n-(end-start)
    assert gap>=0 and [p for p,(k,x) in dst.ptr.items() if k=='d' and start<=x<end]==[i['at']+40]
    if gap:dst.insert(end,gap)
    at=i['at']+(gap if i['at']>=end else 0)
    typ=dst.target(at+32)[1]
    struct.pack_into('<H',dst.data,at+18,u['count'])
    dst.labels=[l for l in dst.labels if not start<=l[0]<end]
    dst.labels.extend([start+x-u['rows'],name] for x,name in src.labels if u['rows']<=x<u['rows']+n)
    dst.labels.sort(key=lambda l:l[0])
    copier=Merger(dst,src)
    if t!=v:
        count=len(v['fields'])
        desc=dst.append(bytes(32*count))
        copier.copy_bytes(src.target(u['type']+24)[1],desc,32*count)
        struct.pack_into('<II',dst.data,typ+16,v['rs'],count)
        dst.set_ptr(typ+24,('d',desc))
    for p in list(dst.ptr):
        if start<=p<start+n:dst.ptr.pop(p)
    copier.copy_bytes(u['rows'],start,n)
    assert sheet(dst,j)[1]==v and values(dst,j)==values(src,j)
def reduce_rows(f,j,count):
    i,t=sheet(f,j)
    assert 0<count<i['count']
    start=i['rows']+count*t['rs']
    end=i['rows']+i['count']*t['rs']
    assert not any(start<=a<end for a,_ in f.labels)
    struct.pack_into('<H',f.data,i['at']+18,count)
    for p in list(f.ptr):
        if start<=p<end:f.set_ptr(p,None)
    f.data[start:end]=bytes(end-start)
def asset(a,b,m):
    assert values(a,3)==values(m,3) and values(a,4)==values(m,4)
    assert values(m,1)==values(b,1)
    replace_sheet(m,b,3)
    replace_sheet(m,b,4)
    x,y,z=[values(f,0) for f in (a,b,m)]
    assert len(z)==6578 and 'IID_耳A' in z[6348][1][0]
    reduce_rows(m,0,6348) # native P2 supplies the preview rows
    i,t=sheet(m,0)
    copier=Merger(m,b)
    src=offsets(b,0)
    dst=offsets(m,0)
    for r in range(len(x)):
        q=r+(r>=1529)
        if x[r]==y[q]:continue
        k=1940 if r==1936 else r+(25 if r>=2580 else 0)
        if r==1936:assert 'AID_トビヤス' in z[k][1][0] and 'FWT3' in z[k][1][0]
        for col,(ov,nv) in enumerate(zip(x[r][1],y[q][1])):
            if ov==nv:continue
            name,kind,size,off=t['fields'][col]
            if z[k][1][col]==ov:
                copier.copy_bytes(src[q]+off,dst[k]+off,size)
            elif col==0 and 2580<=r<=2582:
                old,new,custom=[cell(f,o,t['fields'][0]) for f,o in [(a,offsets(a,0)[r]),(b,src[q]),(m,dst[k])]]
                def phase(rows):
                    return [[v.replace('3部','FWT3') for v in row] for row in rows]
                assert phase(old)==custom
                custom=phase(new)
                obj=SK.__new__(SK)
                obj.K=m;obj.F=t['fields'];obj.rows={0:dst[k]};obj.log=[]
                obj.nested(0,0,custom)
            else:assert z[k][1][col]==nv,(r,col)
    assert x[1528]==z[1528] and x[1529]==z[1529]
    Merger(m,b).insert_rows(i['name'],None,[src[1529]],t['rs'],at_index=1529)
    assert values(m,0)[1529]==y[1529]
def flying_gun(b,m):
    """The game's P0 table with the overhaul's two Breidablik edits.

    The loader (131072 0x68A3E0) adds P0's keyless rows after the main table's, and a later matching row wins field by field
    (0x7ECE40, 0x7F1AC0). The game's [AID_ブレイザブリク, 女] row therefore has to exclude flyers here: a flying row in the
    main table alone is overridden by it."""
    i,t=sheet(b,0)
    assert t['fields']==sheet(m,0)[1]['fields']
    was,want=values(b,0),values(m,0)
    assert len(was)==13 and len(want)==14
    r,=[r for r in range(13) if was[r]!=want[r]]
    assert was[r][1][1:]==want[r][1][1:] and '!飛行移動' in want[r][1][0]
    Merger(b,m).insert_rows(i['name'],None,[offsets(m,0)[13]],t['rs'])
    obj=SK.__new__(SK)
    obj.K=b;obj.F=t['fields'];obj.rows={0:offsets(b,0)[r]};obj.log=[]
    obj.nested(0,0,cell(m,offsets(m,0)[r],t['fields'][0]))
    out=IsFile(b.encode())
    assert values(out,0)==want
    return out
def costume(b):
    keep=[r for r,v in enumerate(values(b,0)) if v[1][0]=='PID_ゴライアス']
    assert len(keep)==2
    m=IsFile(b.encode())
    t=sheet(m,0)[1]
    reduce_rows(m,0,2)
    c=Merger(m,b)
    for k,r in enumerate(keep):
        o=offsets(m,0)[k]
        c.copy_bytes(offsets(b,0)[r],o,t['rs'])
        struct.pack_into('<H',m.data,o+16,k)
    assert values(m,0)==[values(b,0)[r] for r in keep]
    return m
def items(a,b,m):
    x,y=[dict(values(f,0)) for f in (a,b)]
    i,t=sheet(m,0)
    fld=t['fields'][72]
    assert fld[:3]==('カテゴリ','u8',1)
    mapping={}
    for k in x:
        prev,new=int(x[k][72]),int(y[k][72])
        assert mapping.setdefault(prev,new)==new
    edited=custom=0
    for o in offsets(m,0):
        k=key(m,o)
        if k in x and x[k][72]!=y[k][72]:
            assert cell(m,o,fld)==int(x[k][72])
            m.data[o+fld[3]]=int(y[k][72])
            edited+=1
        if k not in x:
            prev=cell(m,o,fld)
            m.data[o+fld[3]]=mapping[prev]
            custom+=prev!=mapping[prev]
        if k and k.startswith('IID_クレールの大槌'):
            assert 'SID_重装特効' in cell(m,o,t['fields'][52])
    assert edited==396 and custom==226,(edited,custom)
def group(f,j,r):
    i,t=sheet(f,j)
    p=i['rows']+48*r
    return p,struct.unpack_from('<H',f.data,p+18)[0],f.target(p+32)[1],t
def placements(a,b,m):
    schemas=[Schema(f) for f in (a,b,m)]
    j=next(j for j,i in enumerate(schemas[0].inst) if i['name']=='ロケータ')
    def slots(f,s):
        i=s.inst[j];rs=s.types[i['type']]['rs']
        for n in range(i['count']):
            p=i['rows']+48*n
            yield p
            for r in range(struct.unpack_from('<H',f.data,p+18)[0]):
                yield f.target(p+32)[1]+rs*r
    groups=[list(slots(f,s)) for f,s in zip((a,b,m),schemas)]
    if [a.data[x+22:x+24] for x in groups[0]]==[b.data[y+22:y+24] for y in groups[1]]:
        return
    assert len(set(map(len,groups)))==1
    for x,y,z in zip(*groups):
        if a.data[x+22:x+24]!=b.data[y+22:y+24]:
            assert a.data[x+22:x+24]==m.data[z+22:z+24]
            m.data[z+22:z+24]=b.data[y+22:y+24]
def timeline(a,b,m):
    rows=[group(f,0,0) for f in (a,b,m)]
    copier=Merger(m,b)
    for j in (183,184):
        at,bt,mt=[p+t['rs']*j for _,count,p,t in rows]
        fields=rows[0][-1]['fields']
        for field in fields:
            if cell(a,at,field)!=cell(b,bt,field):
                assert cell(m,mt,field)==cell(a,at,field)
                _,_,n,off=field
                copier.copy_bytes(bt+off,mt+off,n)
                assert cell(m,mt,field)==cell(b,bt,field)
def spells(m):
    p=IsFile((native/'romfs/GameData/Growth_P2.bin').read_bytes())
    def lists(f,j):
        i,t=sheet(f,j)
        return {key(f,i['rows']+48*r):group(f,j,r) for r in range(i['count'])}
    current=lists(m,3)
    for lid,(_,count,start,t) in lists(p,0).items():
        size=t['rs']
        assert size==72
        def value(f,q):return (*f.data[q+32:q+35],f.target(q+40)[1])
        supplied=[value(p,start+size*r) for r in range(count)]
        assert supplied[0][0]==1
        head,n,off,typ=current[lid]
        assert typ['fields']==t['fields']
        before=[value(m,off+size*r) for r in range(n)]
        keep=[r for r,x in enumerate(before) if x not in supplied[1:]]
        assert n-len(keep)==count-1
        for r,u in enumerate(keep):
            if r==u:continue
            dest=off+size*r;src=off+size*u
            m.data[dest:dest+size]=m.data[src:src+size]
            for k in range(0,size,8):
                m.ptr.pop(dest+k,None)
                if src+k in m.ptr:m.ptr[dest+k]=m.ptr[src+k]
            struct.pack_into('<H',m.data,dest+16,r)
        end=off+size*n
        for q in range(off+size*len(keep),end,8):m.set_ptr(q,None)
        struct.pack_into('<H',m.data,head+18,len(keep))
        after=[value(m,off+size*r) for r in range(len(keep))]
        assert collections.Counter(after+supplied[1:])==collections.Counter(before)
def table(rel,a,b,m):
    name=Path(rel).stem
    a,b,m=map(IsFile,(a,b,m))
    if name=='AssetTable_P0':return flying_gun(b,m).encode(),'native P0 with the flying Breidablik rows'
    state='rebased'
    if name=='Skill':
        assert values(a,2)==values(m,2)
        replace_sheet(m,b,2)
        state='native blessing schema, merge P2 skills separately'
    elif name=='AssetTable':
        asset(a,b,m)
        # The optional flying variant was in the legacy P0 override.
        # Preserve its specific conditions in main and inherit native P0.
        with zipfile.ZipFile(source) as z:
            legacy=IsFile(z.read(title+'/Mods/romfs/GameData/AssetTable_P0.bin'))
        rows=values(legacy,0)
        assert len(rows)==14 and 'AB_995FE_W5' in rows[13][1][11]
        i,t=sheet(m,0)
        assert t['fields']==sheet(legacy,0)[1]['fields']
        Merger(m,legacy).insert_rows(i['name'],None,[offsets(legacy,0)[13]],t['rs'])
        assert values(m,0)[-1]==rows[13]
    elif name=='Item':items(a,b,m)
    elif name=='Costume':m=costume(b)
    elif name=='AnimSet':
        assert values(a,1)==values(m,1)
        replace_sheet(m,b,1)
    elif name=='Person':
        idx=lambda f:{key(f,o):o for o in offsets(f,0)}
        field=sheet(m,0)[1]['fields'][3]
        aa,bb,mm=[idx(f)['PID_アンナ'] for f in (a,b,m)]
        v,w,z=[cell(f,o,field) for f,o in [(a,aa),(b,bb),(m,mm)]]
        assert (v,w,z)==(57,187,39)
        m.data[mm+field[3]]=z | (w & ~v)
        state='merge Anna flag bits and native registry'
    elif name=='Growth':
        spells(m)
        state='inherit seven native spell rows, verify P2 personal hooks'
    elif name.startswith('Hub_'):
        placements(a,b,m)
        state='preserve custom Anna conditions, review placement' if name=='Hub_000' else 'native locator IDs'
    elif name=='Timeline_Part1_Kai':timeline(a,b,m)
    elif name=='Reliance':
        p2=IsFile((native/'romfs/GameData/Reliance_P2.bin').read_bytes())
        assert values(m,1)[-7:]==values(p2,0) and len(values(m,1))==395
        reduce_rows(m,1,388)
        state='inherit seven P2 bonuses'
    else:return None,'pending '+rel
    if name in ('Person','Skill','Item'):
        from registry import rebase
        rebase(name,m,b)
    result=m.encode()
    assert [s for s in Schema(IsFile(result)).types.values()]==list(Schema(b).types.values()),name
    return result,state
