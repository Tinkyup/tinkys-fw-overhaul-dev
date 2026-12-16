"""Stage verified support migrations. --install checks the original and output before replacing any file."""
from pathlib import Path
import sys,struct,hashlib,shutil,os,subprocess
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/d) for d in ('repo/fefw-editor','work72')]
import fefw_core as core
from sk import SK
game=Path("/mnt/c/Switch/Fire Emblem Fortune's Weave")
title='04007EF01F8AE000'
live,=(game/'user/nand/user/save/0000000000000000').glob('*/'+title+'/000')
stage=root/'deliver195/lind-save-migration'
old,new=stage/'original',stage/'verified'
for d in (old,new):d.mkdir(exist_ok=True,parents=True)
ids=list(SK(root/'out143'/title/'Mods/romfs/GameData/Reliance.bin').rows)
if len(ids)==89:ids+=['RID_FW_リンド']
assert len(ids)==90 and ids[-3:]==['RID_ソレル','RID_ライラー','RID_FW_リンド']
def fnv(s):
    h=0x811c9dc5
    for c in s.encode():h=(h*0x1000193&0xffffffff)^c
    return h
def keys(n):
    return [fnv(a+'_'+b) for i,a in enumerate(ids[:n]) for b in ids[i+1:n]]
allkeys=keys(90)
assert len(set(allkeys))==4005
def find(p):
    hits=[]
    for n in [76,77,79,81,84,87,89,90]:
        seq=keys(n)
        sig=struct.pack('<HI',len(seq),seq[0])
        a=p.find(sig)
        while a>=0:
            end=a+2+len(seq)*12
            rs=list(struct.iter_unpack('<I8s',p[a+2:end]))
            assert [h for h,v in rs]==seq,(n,a)
            hits.append((a,end,dict(rs)))
            a=p.find(sig,a+1)
    return sorted(hits)
def replace_pairs(tr,owner,a,end,body):
    # Same boundary handling as fix_supports3 for inferred leaf ends inside
    # flat support data. Never change the target of an interior leaf end.
    delta=len(body)-(end-a)
    p=bytearray(tr.payload[:a]+body+tr.payload[end:])
    for r in tr.refs:
        if a<=r.at<end:continue
        if a<r.target<end:
            assert r.is_end and r.target<a+len(body)
            continue
        if r.target>end or (r.target==end and (not r.is_end or tr._ancestor_or_self(r.owner,owner))):
            x=r.at+(delta if r.at>=end else 0)
            assert int.from_bytes(p[x:x+3],'little')==r.target+32
            p[x:x+3]=(r.target+32+delta).to_bytes(3,'little')
    core.SaveTree.read(p)
    return p
def migrate(raw):
    p=bytearray(core.unpack(raw))
    before=find(p)
    assert before
    expected=[]
    for a,end,rs in before:
        expected.append({h:rs.get(h,b'\0'*8) for h in allkeys})
    for (a,end,rs),vals in reversed(list(zip(before,expected))):
        if len(rs)==4005:continue
        tr=core.SaveTree.read(p)
        owner=max((j for j,x in enumerate(tr.nodes) if x.start<a and end<=x.end),key=lambda j:tr.nodes[j].start)
        body=struct.pack('<H',4005)+b''.join(struct.pack('<I8s',h,v) for h,v in vals.items())
        original=p
        p=replace_pairs(tr,owner,a,end,body)
        rev=core.SaveTree.read(p)
        assert replace_pairs(rev,owner,a,a+len(body),original[a:end])==original
    # The save relocator may treat point values as relative addresses. Restore the
    # exact known non-pointer payload, then re-read the entire tree and every pair.
    for (a,end,rs),vals in zip(find(p),expected,strict=True):
        assert len(rs)==4005
        for j,v in enumerate(vals.values()):p[a+6+12*j:a+14+12*j]=v
    out=core.pack(raw,p)
    decoded=core.unpack(out)
    assert decoded==p and [rs for _,_,rs in find(decoded)]==expected
    core.SaveTree.read(decoded)
    assert len(core.SaveFile(decoded).units())==len(core.SaveFile(core.unpack(raw)).units())
    return out,len(before)
def files():
    return sorted(x for x in live.iterdir() if x.is_file() and not x.suffix and x.name!='Global')
if __name__=='__main__':
    install=sys.argv[1:]==['--install']
    assert install or not sys.argv[1:]
    todo=[]; total=0
    for path in files():
        a=old/path.name;b=new/path.name
        raw=path.read_bytes()
        if not a.exists():
            assert not install
            shutil.copy2(path,a)
        if raw!=a.read_bytes():
            assert b.exists() and raw==b.read_bytes(),('live save changed',path)
            continue
        out,count=migrate(raw)
        if not install:b.write_bytes(out)
        assert b.read_bytes()==out
        print(path.name,count,flush=True)
        total+=count;todo.append(path)
    if install:
        result=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,check=True)
        assert b'eden' not in result.stdout.lower(), 'Close Eden before updating saves'
        done=[]
        try:
            for path in todo:
                assert path.read_bytes()==(old/path.name).read_bytes()
                tmp=path.with_suffix('.lindtmp')
                with tmp.open('xb') as f:f.write((new/path.name).read_bytes())
                os.replace(tmp,path);done.append(path)
                assert path.read_bytes()==(new/path.name).read_bytes()
        except BaseException:
            for path in done:shutil.copy2(old/path.name,path)
            raise
    print('Installed' if install else 'Verified',len(todo),'files',total,'tables')
