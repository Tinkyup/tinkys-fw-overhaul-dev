import sys,json,struct
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude')
import fefw_core as core
from dump import load,key,cell
from wtype import iname
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8')); S=json.load(open(R+'skill_ids.json',encoding='utf8'))
sn=lambda i:(S.get('%08x'%i,{}).get('en') or S.get('%08x'%i,{}).get('jp') or '%08x'%i)
jf,js=load('/home/claude/user3/Job.bin'); ji=js.inst[0]; jt=js.types[ji['type']]; JF={}
for x in jt['fields']: JF.setdefault(x[0],x)
jobrow={}
for r in range(ji['count']):
    o=ji['rows']+jt['rs']*r; jobrow[core.id_hash(key(jf,o))]=o
def mounted(kh):
    o=jobrow.get(kh); return o is not None and (cell(jf,o,JF['騎兵'])>0 or cell(jf,o,JF['飛行'])>0)
def armored(kh):
    o=jobrow.get(kh); return o is not None and cell(jf,o,JF['重装'])>0
