"""Charger's Prt+15 (mastery buff list, confirmed by the owner 2026-12-23) in Skill_P0.bin.

The game's P0 row replaces the main table's row with the same key (131072 loader, 0x68AC1C and 0x68AD54), so the +15 in
Skill.bin never reached battle: it gave the game's +10 while the help text, which reads the parent skill, said +15. Only the
two +10 values of that row change; its other P0 values stay the game's (周期 3)."""
from common import *
from isfile import IsFile
from tables12 import cell,key,offsets,sheet,values
from sk import SK
REL='romfs/GameData/Skill_P0.bin'
ROW='SID_[e]突撃体勢[効果]'
def stock():
    p=native/REL
    return (p if p.is_file() else ancestor(REL)).read_bytes()
def build(raw):
    f=IsFile(raw)
    was=values(f,0)
    fields=sheet(f,0)[1]['fields']
    row,=[r for r,o in enumerate(offsets(f,0)) if key(f,o)==ROW]
    arg,=[j for j,q in enumerate(fields) if q[0]=='引数0']
    prt,=[j for j,q in enumerate(fields) if q[0]=='物防' and q[1]=='s16']
    o=offsets(f,0)[row]
    assert cell(f,o,fields[arg])==['+10'] and cell(f,o,fields[prt])==10
    s=SK.__new__(SK)
    s.K=f;s.F=fields;s.rows={ROW:o};s.log=[]
    s.strs(ROW,arg,['+15'])
    s.num(ROW,prt,15)
    out=f.encode()
    g=IsFile(out)
    now=values(g,0)
    assert len(now)==len(was)
    assert [(r,j) for r in range(len(was)) for j in range(len(fields)) if was[r][1][j]!=now[r][1][j]]==sorted([(row,arg),(row,prt)])
    assert cell(g,offsets(g,0)[row],fields[prt])==15
    return out
def expand(dest,ledger):
    raw=stock()
    p=dest/'Mods'/REL
    assert not p.exists()
    data=build(raw)
    p.write_bytes(data)
    ledger.append(('Mods',REL,'Charger Prt+15 over the game row','-',sha(raw),'-',sha(data)))
