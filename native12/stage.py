"""Create a fresh non-installable review tree for a specific WIP and game pair."""
from common import *
from resources import layouts,messages,decisions
import tempfile
def run():
    dest=Path(tempfile.mkdtemp(prefix='review-',dir=work))
    print(dest,flush=True)
    ledger=[]
    with zipfile.ZipFile(source) as z:
        for name in sorted(z.namelist()):
            if '/romfs/' not in name or name.endswith('/'):continue
            prefix,folder,rel=name.split('/',2)
            assert prefix==title and rel.startswith('romfs/') and '..' not in Path(name).parts
            raw=z.read(name)
            m=decode(raw)
            p=native/rel
            v=ancestor(rel)
            b=decode(p.read_bytes()) if p.is_file() else None
            a=decode(v.read_bytes()) if v.is_file() else None
            result=None
            if '/Msg/EUen/' in rel and b is not None and (native/rel.replace('/EUen/','/USen/')).is_file():
                us=rel.replace('/EUen/','/USen/')
                us_base=decode(ancestor(us).read_bytes())
                us_patch=decode((native/us).read_bytes())
                us_mod=decode(z.read(title+'/'+folder+'/'+us))
                result=messages(rel,us_base,us_patch,us_mod) if us_base!=us_patch and us_mod not in (us_base,us_patch) else us_patch if us_mod==us_base else us_mod
                action='USen parity'
                if result==b:result=None
            elif b is None:
                b=a
                action='131072 fallback with mod' if a is not None else 'mod-only path'
                result=m
            elif rel=='romfs/GameData/Reliance.bin':
                from tables12 import table
                result,action=table(rel,a,b,m)
            elif b==m or a==m:
                action='inherit native'
            elif a==b:
                action='base unchanged'
                result=m
            elif rel.startswith('romfs/Character/'):
                from models import compare
                assert a is None
                action=compare(rel,b,m)
                result=m
            elif rel.startswith(('romfs/Msg/','romfs/Layout/')):
                merge=messages if '/Msg/' in rel else layouts
                result=merge(rel,a,b,m)
                action='merged'
                if result==b:
                    result=None
                    action='inherit native'
            elif rel.startswith('romfs/GameData/'):
                from tables12 import table
                result,action=table(rel,a,b,m)
            else:
                from hub12 import merge
                result,action=merge(rel,a,b,m)
            if result is not None:
                dst=dest/folder/rel
                dst.parent.mkdir(parents=True,exist_ok=True)
                encoded=raw if result==m else zstandard.ZstdCompressor(level=6).compress(result) if rel.endswith('.zst') else result
                dst.write_bytes(encoded)
                assert decode(dst.read_bytes())==result
            ledger.append((folder,rel,action,*[sha(q) if q is not None else '-' for q in (a,b,m,result)]))
    from registry import overlay
    changes=[]
    for name in ['Person','Skill']:
        rel='romfs/GameData/'+name+'_P2.bin'
        assert not (dest/'Mods'/rel).exists()
        changes.extend(overlay(name,dest/'Mods/romfs/GameData'))
        ledger.append(('Mods',rel,'compose native P2','-',sha((native/rel).read_bytes()),'-',sha((dest/'Mods'/rel).read_bytes())))
    import charger
    charger.expand(dest,ledger)
    from timeskip import expand
    expand(dest,ledger)
    import braids
    braids.expand(dest,ledger)
    import battle
    battle.expand(dest,ledger)
    import accents
    accents.expand(dest,ledger)
    import star_spear
    star_spear.expand(dest,ledger)
    import credna_idle
    credna_idle.expand(dest,ledger)
    import shield_finish
    shield_finish.expand(dest,ledger)
    import jobintro_table
    jobintro_table.expand(dest,ledger)
    report('overlay.csv','Table Key Field Name Base NativeP2 Mod Result',changes)
    report('romfs.csv','Folder Path Action Previous Native Mod Staged',ledger)
    report('members.csv','Path Member Action',decisions)
    print(len(ledger),collections.Counter(x[2] for x in ledger))
    (work/'latest.txt').write_text(dest.name+'\n')
if __name__=='__main__':run()
