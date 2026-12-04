"""Cape lift test. Cloth chains carry their limits as bone user data. Capes that ride above the horse (Cai's CD_017y, the
Cavalier body CD_426) have no bend limit towards the body; CD_348a's cape chains ('ClothCD__M_') may bend 5-40 degrees
inwards (cloth_y_angle minimum -5 .. -40), which is the droop into the horse. This sets that minimum to 0 on the cape
chains only: floats rewritten in place, nothing moves in the file."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude/capework')
import skl, ud
src, dst, pats = sys.argv[1], sys.argv[2], sys.argv[3:]
d = skl.load(src); B, _, _ = skl.bones(d); n = 0
for b in B:
    if not any(p in b['name'] for p in pats): continue
    for name, ty, v, dp in ud.userdata(d, b['off']):
        if name == 'cloth_y_angle' and ty == 1 and v[0] < 0:
            struct.pack_into('<f', d, dp, 0.0); n += 1; print(b['name'], v, '->', [0.0, v[1]])
import os; os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
print('limits changed', n, 'size', len(d))
