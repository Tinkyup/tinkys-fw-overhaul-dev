"""Decode the body textures Mat_Body of CD_x04 uses: CMN_Character_Default_BodyMuscle_BC (shared, update romfs
Graphics/Textures/character_default.bntx) and MB_004_CM (in the model). Saves PNGs and the CM channel stats
under the former sash band."""
import sys,zstandard,numpy as np
sys.path.insert(0,'/home/claude/native12')
from common import *
import bfresw as B
from audit_accents import textures,texture
from PIL import Image
O='/home/claude/deliver195/native12/sash-study/'
raw=zstandard.ZstdDecompressor().decompress(open('/mnt/user-data/uploads/131072/romfs/Graphics/Textures/character_default.bntx.zst','rb').read(),max_output_size=1<<30)
T={t.name.decode():t for t in B.bntx_parse(raw)['texs']}
print([k for k in T if 'Body' in k])
bc=texture(T['CMN_Character_Default_BodyMuscle_BC']); Image.fromarray(bc).save(O+'skin_BC.png'); print('BC',bc.shape)
d=zstandard.ZstdDecompressor().decompress(open(O+'before/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
cm=texture(textures(d)['MB_004_CM']); Image.fromarray(cm).save(O+'skin_CM.png'); print('CM',cm.shape,'channel max',cm.reshape(-1,3).max(0))
