"""Offline verification and disabled optional IPS candidates. No installation."""
from common import *
from sites import text_segment,normalize,anchors,records
from tables12 import sheet,values,IsFile,Schema
from resources import msbtx
import subprocess
import capstone

def read(name):
    with (work/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def options():
    a,b=map(text_segment,(old,native))
    x,y=map(anchors,map(normalize,(a,b)))
    modules=collections.defaultdict(list)
    actual=list(records())
    rows=read('records.csv')
    assert len(actual)==len(rows)
    for r,(path,p,w) in zip(rows,actual):
        assert (r['Path'],r['Old'],r['OldReplacement'])==(path,hex(p),w.hex())
        modules[path].append(r)
    stages=work/'disabled'
    stages.mkdir(exist_ok=True)
    writes=set()
    md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
    summary=[]
    for name,rs in modules.items():
        eligible=[r for r in rs if r['State'] in ('unique context','page-relative context')]
        decision='hold'
        if len(rs)==len(eligible) and '/exefs/' in name and not name.startswith('Mods/'):
            result=bytearray(b'IPS32')
            for r in rs:
                i,j=[int(r[k],16)//4 for k in ('Old','Candidate')]
                assert a[i]==b[j] and b[j].tobytes().hex()==r['NativeBytes']
                assert sum(x[i-48:i+49]==y[j-48:j+49])>=85
                op=bytes.fromhex(r['OldReplacement'])
                ins=list(md.disasm(op,4*j))
                assert len(ins)==1 and (ins[0].mnemonic in ('mov','fmov','movz') or
                    (op.hex()=='0802221e' and ins[0].mnemonic=='scvtf' and result[-4:].hex()=='10198052'))
                assert j not in writes
                writes.add(j)
                result+=struct.pack('>IH',4*j+256,4)+op
            result+=b'EEOF'
            dst=stages/name.split('/')[0]/(build.ljust(64,'0')+'.ips.disabled')
            dst.parent.mkdir(exist_ok=True)
            dst.write_bytes(result)
            assert dst.read_bytes()==result and len(result)==9+10*len(rs)
            decision='offline candidate only'
        summary.append((name,len(rs),len(eligible),sum(bool(r['Candidate']) for r in rs),decision))
    report('modules.csv','Module Records DirectCandidates Mapped State',summary)
    print(len(summary),'IPS files,',len(rows),'records,',len(writes),'words in',sum(r[-1]!='hold' for r in summary),'disabled options')
def verify():
    dest=work/(work/'latest.txt').read_text().strip()
    ledger=read('romfs.csv')
    paths={r['Folder']+'/'+r['Path'] for r in ledger}
    import braids,battle
    generated={'Mods/'+p for p in (braids.extra|battle.extra)}
    generated.update('Mods/'+r['Path'] for r in ledger if r['Action']=='new handle mask')
    assert generated<=paths
    with zipfile.ZipFile(source) as z:
        assert paths-generated-{'Outfit Unlock/romfs/GameData/Costume_P2.bin'}-{'Mods/romfs/GameData/'+n+'_P2.bin' for n in ('Skill','Person')}=={n.split('/',1)[1] for n in z.namelist() if '/romfs/' in n and not n.endswith('/')}
    assert not list(dest.rglob('*.ips'))
    def effective(folder,rel):
        p=dest/folder/rel
        return p if p.exists() else native/rel
    comparisons=0
    for r in ledger:
        rel=r['Path']
        p=dest/r['Folder']/rel
        assert (sha(decode(p.read_bytes())) if p.exists() else '-')==r['Staged'],rel
        if '/Msg/USen/' in rel:
            q=effective(r['Folder'],rel.replace('USen','EUen'))
            assert decode(q.read_bytes())==decode(effective(r['Folder'],rel).read_bytes()),rel
            comparisons+=1
        if rel.endswith('.bin') and rel.startswith('romfs/GameData/') and p.exists() and (native/rel).is_file():
            def types(path):
                return list(Schema(IsFile(path.read_bytes())).types.values())
            assert types(p)==types(native/rel),rel
    print(len(paths),'paths,',comparisons,'US/UK tables identical')
    rom=dest/'Mods/romfs'
    gd=rom/'GameData'
    for test,folder in [('format_check',dest),('skill_loop_check',rom),('check_class_abilities',rom)]:
        subprocess.run([sys.executable,'-B',str(root/'p1rec'/(test+'.py')),str(folder)],check=True,
                       env=dict(os.environ,FW_FORMAT_OVERLAY=str(native/'romfs/GameData')))
    collisions=[]
    for name in ['Skill','Person','Item']:
        f=IsFile((gd/(name+'.bin')).read_bytes())
        layer='romfs/GameData/'+name+'_P2.bin'
        h=IsFile(((dest/'Mods'/layer if (dest/'Mods'/layer).exists() else native/layer)).read_bytes())
        from tables12 import offsets,key
        def ids(f):
            return {key(f,o):struct.unpack_from('<H',f.data,o+22)[0] for o in offsets(f,0)}
        a,b=ids(f),ids(h)
        for k in sorted(a.keys()&b.keys()):
            collisions.append((name,k,a[k],b[k]))
        assert not set(a.values()) & set(b.values()),name
    report('p2-keys.csv','Table Key MainID NativeP2ID',collisions)
    assert len(collisions)==11
    assert sorted(p.name for p in dest.rglob('*_P2.bin'))==['Costume_P2.bin','Person_P2.bin','Skill_P2.bin']
    print(len(collisions),'shared keys with distinct native P2 numbers')
if __name__=='__main__':
    options()
    verify()
