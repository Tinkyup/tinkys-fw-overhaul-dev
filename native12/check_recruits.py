"""Audit the active 1.2 skill-index expansion and personal growth inputs."""
from tables12 import *
from relocate import read
from registry import ids,index

oc=game/'ObeliskChamber-0.2.0'
gd='Mods/romfs/GameData'
image=(oc/'exefs/main').read_bytes()
assert image[64:84].hex().upper()==build
start=struct.unpack_from('<I',image,16)[0]
def opcode(p):
    return struct.unpack_from('<I',image,start+p)[0]
moved={q+d:q+e for q in (0x76e030,0x76e270,0x76e590,0x76e840)
       for d,e in ((0,16),(60,56))}
checked=set()
for r in read('native-skills.csv'):
    if r['Replacement']=='-':continue
    p=int(r['Address'],16)
    q=moved.get(p,p)
    assert q not in checked and opcode(q)==int(r['Replacement'],16),hex(q)
    checked.add(q)
assert len(checked)==4663
print(len(checked),'native sites including',len(moved),'Undying Stock masks')
custom=burst=0
for r in read('relocations.csv'):
    if not r['Word']:continue
    p=int(r['New'],16)
    w=int(r['Word'],16)
    if p in checked:continue
    if r['Module'].startswith('Gentler Burst') and w&0xfffffc00==0xd3453800:
        assert opcode(p)==w
        burst+=1
    if w&0xfffffc00 in (0x12003800,0x92403800,0x72003800,0xf2403800):
        assert opcode(p)==w
        custom+=1
assert burst==1
print(custom,'additional expanded masks, Gentler Burst verified')
def readfile(folder,filename):
    return IsFile((oc/folder/gd/(filename+'.bin')).read_bytes())
for n in ['Skill','Skill_P2']:
    registered=ids(readfile('mods',n))
    assert max(registered.values())<32768
    print(n,len(registered),'highest registry ID',max(registered.values()))
def rates(folder,n):
    f=readfile(folder,n)
    return {k:struct.unpack_from('<9h',f.data,o+0x21c) for k,o in index(f).items()}
prior=rates('mods-131072','Person')
primary=rates('mods','Person')
overlay=rates('mods','Person_P2')
for k in ['PID_アンナ','PID_アウロラ','PID_ジュラ','PID_スミルノス']:
    assert prior[k]==primary[k]==overlay.get(k,primary[k])
    print(k,primary[k],'P2' if k in overlay else 'main')
job=readfile('mods','Job')
bonus=struct.unpack_from('<9h',job.data,index(job)['JID_ザ・トライデント']+0x178)
assert tuple(a+b for a,b in zip(overlay['PID_アウロラ'],bonus))==(60,90,60,45,45,80,95,70,85)


# Follow unnamed route rows under their PID. Check the actual source pack,
# including the scout end switches, rather than deriving gates from Person.
def scout_rows(f):
    sheet_id=next(j for j,i in enumerate(Schema(f).inst) if i['name']=='スカウト')
    fields=[q[0] for q in sheet(f,sheet_id)[1]['fields']]
    pid=None
    result={}
    for name,data in values(f,sheet_id):
        pid=name or pid
        if pid not in recruits:continue
        row=dict(zip(fields,data,strict=True))
        slot=(pid,int(row['ルート']))
        assert slot not in result,slot
        result[slot]=row
    return result

recruits=('PID_アンナ','PID_アウロラ','PID_ジュラ','PID_スミルノス')
expected=scout_rows(readfile('mods-131072','Reliance'))
current=scout_rows(readfile('mods','Reliance'))
assert set(current)==set(expected)=={(pid,r) for pid in recruits for r in range(1,10)}
for slot,row in current.items():
    assert row==expected[slot],(slot,row,expected[slot])
p2='Reliance_P2.bin'
layer=oc/'mods'/gd/p2
if not layer.exists():layer=native/'romfs/GameData'/p2
assert all(i['name']!='スカウト' for i in Schema(IsFile(layer.read_bytes())).inst)
print('36 Part 1 scout rows match the archived mod. Part 3 scripted joins require separate review.')
