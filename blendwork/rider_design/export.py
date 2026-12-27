"""export.py CD_003 OUT.pkl : the new parts of a design, for mesh_check.py (run with the environment of build.py)"""
import sys;sys.path.insert(0,'designs')
from kit import *
import importlib,pickle
m=sys.argv[1];g=Garment(m);importlib.import_module(m).build(g);q=g.e.sh[g.shape];F=g.e.faces(g.shape,0)
try:F=F[(q['drop'][F]!=9).all(1)]
except Exception as x:print(x)
o=[(p.name,p.L[0]['P'],p.L[0]['F'],p.L[0]['uv'],p.L[0]['N']) for p in g.parts]
P=np.where(q['done'][:,None],q['P'],q['P0']);pickle.dump(dict(parts=o,own=(P,F)),open(sys.argv[2],'wb'),protocol=4);print(m,len(o))
