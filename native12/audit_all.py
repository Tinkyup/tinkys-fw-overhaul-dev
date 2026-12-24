"""Everything the 1.2 port could have lost, checked from the outside. Read only; writes CSVs to deliver195/native12/port-audit.

1 files      every path of the overhaul archive and the stage: old game / 1.2 / overhaul / stage digests, one state each
2 tables     audit_port.py on every folder of the pack (Mods and the optional ones)
3 members    layout archives member by member, three-way
4 messages   text and attributes of every line of every language, three-way (field 12 = speaker)
5 scripts    functions of .asf style script files where 1.2 and the overhaul both changed the file
6 code       relocations.csv states that are not a plain relocation
Run from WSL like the other native12 scripts: python3 -B native12/audit_all.py"""
from common import *
import audit_port,shutil,tempfile
from resources import msbtx,unpack,fields,style_map
out=work/'port-audit';out.mkdir(exist_ok=True)
stage=work/(work/'latest.txt').read_text().strip()
def save(name,head,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
    print('==',name,len(rows),flush=True)
def tally(rows,*cols):
    for k,n in sorted(collections.Counter(tuple(r[c] for c in cols) for r in rows).items(),key=str):print('  ',n,*k)
def three(a,b,c,d):
    """old game, 1.2, overhaul, stage -> state"""
    if d==c and d==b:return 'same everywhere' if a==b else 'both made the same change'
    if c==a:return 'ok, game' if d==b else 'LOST game change' if d==a else 'later edit'
    if b==a:return 'ok, overhaul' if d==c else 'LOST overhaul edit' if d==b else 'later edit'
    return 'BOTH changed, stage has '+('overhaul' if d==c else 'game' if d==b else 'a merge')
get=lambda p:decode(p.read_bytes()) if p.is_file() else None
def main():
    z=zipfile.ZipFile(source)
    mod={}
    for n in z.namelist():
        if '/romfs/' in n and not n.endswith('/'):
            _,folder,rel=n.split('/',2);mod[folder,rel]=n
    staged={(p.name,q.relative_to(p).as_posix()):q for p in stage.iterdir() if p.is_dir() and (p/'romfs').is_dir() and not p.name.startswith('before-') for q in (p/'romfs').rglob('*') if q.is_file()}
    print('overhaul',len(mod),'stage',len(staged),stage.name)
    rows=[];both={}
    for folder,rel in sorted(mod.keys()|staged.keys()):
        a=get(ancestor(rel));p=native/rel;b=get(p) if p.is_file() else a
        c=decode(z.read(mod[folder,rel])) if (folder,rel) in mod else a
        d=get(staged[folder,rel]) if (folder,rel) in staged else b
        if rel.startswith('romfs/Msg/EUen/') and (folder,rel) in mod:pass
        s=three(a,b,c,d)
        if (folder,rel) not in mod:s='added after the overhaul archive'
        rows.append((folder,rel.split('/')[1],rel,s,*[sha(x)[:16] if x is not None else '-' for x in (a,b,c,d)],'1.2 patch' if p.is_file() else 'older game'))
        if a!=b and (folder,rel) in mod and c!=a:both[folder,rel]=(a,b,c,d)
    save('files.csv','Folder Kind Path State Old New Overhaul Stage NativeSource',rows);tally(rows,1,3)
    print('1.2 and overhaul both changed:')
    for (folder,rel) in sorted(both):
        if not rel.startswith(('romfs/Msg','romfs/GameData')):print('  ',folder,rel)
    layouts=[];scripts=[];models=[]
    for (folder,rel),(a,b,c,d) in both.items():
        if rel.startswith('romfs/Layout/') and all(x is not None for x in (a,b,c,d)):
            A,B,C,D=map(unpack,(a,b,c,d))
            for k in sorted(A.keys()|B.keys()|C.keys()|D.keys()):
                s=three(*[x.get(k) for x in (A,B,C,D)])
                if s!='same everywhere' and not s.startswith('ok'):layouts.append((folder,rel,k,s))
        elif rel.startswith('romfs/Script/'):scripts.append((folder,rel,three(a,b,c,d)))
        elif rel.endswith('.bfres.zst') and b is not None:
            import bfresw as B
            def rest(x):
                _,o,n=B.bfres_bntx(x);return sha(x[:o]+x[o+n:])
            try:geo='geometry same as 1.2' if rest(b)==rest(d) else 'geometry differs from 1.2'
            except AssertionError:geo='textures not separable, whole file '+('same as 1.2' if b==d else 'differs from 1.2')
            models.append((folder,rel,three(a,b,c,d),geo))
    save('members.csv','Folder Path Member State',layouts);tally(layouts,3)
    save('scripts.csv','Folder Path State',scripts);tally(scripts,1,2)
    save('models.csv','Folder Path State Geometry',models);tally(models,2,3)
    msg=[]
    for (folder,rel),n in sorted(mod.items()):
        if not rel.startswith('romfs/Msg/'):continue
        us=rel.replace('/EUen/','/USen/')
        src=[get(ancestor(us)),get(native/us) if (native/us).is_file() else get(ancestor(us)),decode(z.read(mod[folder,us]) if (folder,us) in mod else z.read(n)),get(staged[folder,rel]) if (folder,rel) in staged else get(native/rel) or get(ancestor(rel))]
        if any(x is None for x in src):msg.append((rel,'','file','missing version '+str([x is not None for x in src]),'','','',''));continue
        M=[]
        for x in src:
            m=msbtx.Msbt(x)
            if m.atr:m._ob=8+len(m.atr_recs)*m.atr_es
            M.append(m)
        st=style_map(M[0],M[1])
        for k in sorted(set().union(*(m.labels for m in M))):
            t=[m.texts[m.labels[k]] if k in m.labels else None for m in M]
            s=three(*t)
            if s.startswith(('LOST','BOTH')):msg.append((rel,k,'text',s,*[(x or b'').decode('utf8','replace').strip('\0')[:80] if x is not None else '-' for x in t]))
            if t[3] is None or not M[3].atr or t[2] is None:continue
            f=[fields(m,k) if k in m.labels and m.atr else None for m in M]
            if t[3]==t[2]:
                for p in M[3].atr_pos:
                    x=[q.get(p) if q else None for q in f]
                    s=three(*x)
                    if s.startswith('LOST'):msg.append((rel,k,'field %d'%p,s,*map(str,x)))
                if M[3].tsy is not None and k not in M[1].labels:
                    w=M[2].tsy[M[2].labels[k]]
                    if M[3].tsy[M[3].labels[k]]!=st.get(w,w):msg.append((rel,k,'style','LOST overhaul edit','','',w,M[3].tsy[M[3].labels[k]]))
    save('messages.csv','Path Label Part State Old New Overhaul Stage',msg)
    tally([(r[0].split('/')[-1],r[2],r[3]) for r in msg],0,1,2)
    with (work/'relocations.csv').open(encoding='utf-8-sig') as f:reloc=list(csv.DictReader(f))
    print('== relocations');tally([(r['Module'].split('/')[0],r['State']) for r in reloc],0,1)
    tmp=Path(tempfile.mkdtemp(prefix='audit-'))
    try:
        for folder in sorted({k[0] for k in mod|staged}):
            here=tmp/folder;need=set()
            for f,rel in mod.keys()|staged.keys():
                if f==folder and rel.startswith('romfs/GameData/') and rel.endswith('.bin'):need.add(rel)
            if not need:continue
            for rel in list(need):
                stem=rel[:-4]
                need|={f'{stem}_P{j}.bin' for j in range(3)}
            for name,find in (('old',ancestor),('new',lambda r:native/r if (native/r).is_file() else ancestor(r)),('stage',lambda r:staged.get((folder,r),Path('/none')))):
                for rel in need:
                    q=find(rel)
                    if q.is_file():
                        t=here/name/rel[6:];t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(q,t)
            for rel in need:
                if (folder,rel) in mod:
                    t=here/'mod'/rel[6:];t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(z.read(mod[folder,rel]))
            for name in ('old','new','mod','stage'):(here/name/'GameData').mkdir(parents=True,exist_ok=True)
            print('== tables',folder,flush=True)
            audit_port.run(here/'old',here/'new',here/'mod',here/'stage',str(out/f'tables-{folder}.csv'))
    finally:shutil.rmtree(tmp)
if __name__=='__main__':main()
