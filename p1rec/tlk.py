import sys, struct
sys.path.insert(0, '/home/claude/asf'); sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from isfile import IsFile
from isschema import Schema
from dump import cell
route, lo_, hi_ = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); which = sys.argv[4]
fn = {'KAI':'Timeline_Part1_Kai.bin'}[route]
p = ('/home/claude/gd/x/GameData/' if which == 'v' else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/') + fn
K = IsFile(open(p,'rb').read()); Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; F = {f[0]: f for f in t['fields']}; RS = t['rs']
lo = K.find_label('カイ篇'); cnt = struct.unpack_from('<H', K.data, lo + 0x12)[0]; base = K.target(lo + 0x20)[1]
print(list(F))
for r in range(lo_, min(hi_, cnt)):
    print(r, {n: cell(K, base + RS * r, F[n]) for n in F if cell(K, base + RS * r, F[n]) not in ([], '', 0, None)})
