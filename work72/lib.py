import sys,struct,json; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/work68')
from dump import load,key,cell
from txt import txt
PKG='/home/claude/today/FEFW_Mod_Update/romfs/GameData/'
sf,ss=load(PKG+'Skill.bin'); si=ss.inst[0]; st=ss.types[si['type']]; FL=st['fields']
ROWS={key(sf,si['rows']+st['rs']*r):si['rows']+st['rs']*r for r in range(si['count'])}
def nz(k):
    o=ROWS[k]; return [(j,x[0],cell(sf,o,x)) for j,x in enumerate(FL) if cell(sf,o,x) not in (None,0,'',[],0.0,1065353216)]
def desc(k):
    o=ROWS[k]; return txt(cell(sf,o,FL[2]),cell(sf,o,FL[3]) or [])
def rawhelp(k):
    o=ROWS[k]; return txt(cell(sf,o,FL[2]),['{0}','{1}','{2}','{3}'])
