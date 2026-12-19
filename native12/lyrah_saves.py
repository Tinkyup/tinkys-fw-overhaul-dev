"""Migrate Lyrah's existing equipped slots only in active native 1.2 saves."""
from common import *
from lyrah import strings
import tempfile
sys.path.insert(0,str(root/'repo/fefw-editor'))
import fefw_core as core

pid=core.id_hash('PID_FW_ライラー')
tiers=set(map(core.id_hash,strings))
def migrate(original):
    buf=bytearray(core.unpack(original))
    count=0
    while True:
        f=core.SaveFile(buf)
        units=list(f.units())
        for i,u in enumerate(units):
            if u.person!=pid:continue
            equipped=u.skill_lists[1]
            stale=tiers.intersection(equipped)
            if not stale:continue
            assert stale<=set(u.skill_lists[5])
            keep=[k for k in equipped if k not in tiers]
            after=bytearray(core.with_skill_list(f,u,2,keep))
            new=list(core.SaveFile(after).units())
            assert len(new)==len(units)
            assert core.with_skill_list(core.SaveFile(after),new[i],2,equipped)==buf,(len(buf),len(after))
            for j,(a,b) in enumerate(zip(units,new)):
                assert a.person==b.person
                expected=list(a.skill_lists)
                if i==j:expected[1]=keep
                assert all(list(x)==list(y) for x,y in zip(expected,b.skill_lists,strict=True))
            count+=1
            buf=after
            break
        else:break
    if not count:return original,0
    core.SaveTree.read(buf)
    result=core.pack(original,buf)
    assert core.unpack(result)==buf
    return result,count

if __name__=='__main__':
    folder=game/'ObeliskChamber-0.2.0/save/account'
    pending=[]
    seen=0
    for p in sorted(folder.glob('*/[0-9][0-9][0-9]/*')):
        if not p.is_file() or p.suffix or ' ' in p.name:continue
        assert p.resolve().is_relative_to(folder.resolve())
        old=p.read_bytes()
        if len(old)<292 or old[:4]!=struct.pack('<I',core.MAGIC):
            print('non-save',p.parent.name,p.name,len(old))
            continue
        if struct.pack('<I',pid) not in core.unpack(old):continue
        seen+=1
        result,n=migrate(old)
        if n:
            assert migrate(result)==(result,0)
            pending.append((p,old,result,n))
    print(seen,'containing Lyrah ID;',len(pending),'files to update',sum(t[3] for t in pending),'copies')
    if pending and '--install' in sys.argv:
        backup=Path(tempfile.mkdtemp(prefix='lyrah-save-backup-',dir=work))
        print(backup,flush=True)
        for p,old,result,n in pending:
            b=backup/p.relative_to(folder)
            b.parent.mkdir(parents=True,exist_ok=True)
            b.write_bytes(old)
            assert b.read_bytes()==old==p.read_bytes()
        for p,old,result,n in pending:
            assert p.read_bytes()==old
            with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
                f.write(result)
            Path(f.name).replace(p)
            assert p.read_bytes()==result
        print('Verified all migrated files')
