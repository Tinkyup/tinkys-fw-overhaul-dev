import sys
R='/home/user/tinkys-fw-overhaul-dev'
sys.path[:0]=[R+'/capework',R+'/p1rec',R+'/native12',R]
import bfresw as B, numpy as np
from PIL import Image,ImageDraw
SRC="/mnt/user-data/uploads/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods/Mods/romfs/Character/CD/x04/CD_x04.bfres.zst"
def tex(d):
    _,o,n=B.bfres_bntx(d); return {t.name.decode():t for t in B.bntx_parse(d[o:o+n])['texs']}
