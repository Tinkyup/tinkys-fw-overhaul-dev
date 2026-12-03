import sys,struct; sys.path.insert(0,'/home/claude/save143'); sys.path.insert(0,'/home/claude/sync193')
from rl import *
import sync
N15=['Theodora','Fortuna','Olympia','Ursula','Jasmine','Orchel','Leda','Maxim','Peppe','Esmeralda','Catania','Dante','Yang Jie','Noctula','Bertrand']
src=sys.argv[2]; raw2=open(src,'rb').read(); p2=bytearray(core.unpack(raw2)); f2=core.SaveFile(p2); T2=core.SaveTree.read(p2)
SRC={u.person:(T2,T2.node_at(u.start)) for u in f2.units() if sync.nm(u.person) in N15}
print('source units',len(SRC))
raw=open(sys.argv[1],'rb').read(); q=bytearray(core.unpack(raw)); log=[]
q=bytearray(sync.fix(q,'main',log,SRC))
o=core.pack(raw,q); assert core.hashes_match(o); open(sys.argv[3],'wb').write(o)
print([l for l in log if 'kept' not in str(l)][-3:], sum('kept' in str(l) for l in log))
