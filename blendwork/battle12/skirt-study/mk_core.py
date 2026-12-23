"""Build CD_x06 with clearance_core (CORE env) from the fitted pack; check CORE=0 gives the live model. argv: out zst"""
import sys,os,zstandard,hashlib
sys.path.insert(0,'/home/claude/native12'); sys.path.insert(0,'/home/claude/blendwork/battle12/skirt-study')
from common import decode,work
import clearance_core as C
mods=work/'demoground-d7khqn6o/Mods'
raw=decode((work/'battle12/CD_x06.bfres.zst').read_bytes())
live=decode((mods/'romfs/Character/CD/x06/CD_x06.bfres.zst').read_bytes())
MODE=os.environ.pop('MODE',None); os.environ['CORE']='0'; assert C.expected(mods,'x06',raw)==live,'CORE=0 is not the live model'
os.environ['CORE']=sys.argv[2]
if MODE: os.environ['MODE']=MODE
new=C.expected(mods,'x06',raw)
open(sys.argv[1],'wb').write(zstandard.ZstdCompressor(level=3).compress(new)); print('built',sys.argv[1],hashlib.sha256(new).hexdigest()[:12])
