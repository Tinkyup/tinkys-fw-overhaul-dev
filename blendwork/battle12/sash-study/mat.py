import sys,zstandard
sys.path.insert(0,'/home/claude/native12')
from common import *
import bfresw as B
from divine import read,path,work
mods=work/(work/'latest.txt').read_text().strip()/'Mods'
raw=read(mods,path('x04','matb'))
M=B.matb_parse(raw[:-56])
for i,m in enumerate(M['mats']):
    print(i,{k:(v if not isinstance(v,(bytes,bytearray)) else v[:60]) for k,v in m.items() if k!='params'})
for k,v,_ in M['mats'][0]['params']: print('PARAM',k.split(b'\0')[0],v)
