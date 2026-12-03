"""Optional data folder, rebuilt from the pack's main Variable.bin on every build (make_exclude.py calls this):
  Supports x2/Romfs/GameData/Variable.bin   support gains doubled (table: p1rec/supportx2.json)
The main Variable.bin keeps the game's support values. Usage: python3 build_support_folder.py <pack_dir>"""
import sys, json, os, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
pack = sys.argv[1]
T = json.load(open('/home/claude/p1rec/supportx2.json'))
gd = os.path.join(pack, 'Mods/romfs/GameData/')
def variable(path_out, x2):
    K = IsFile(open(gd + 'Variable.bin', 'rb').read()); S = Schema(K); i = S.inst[0]; t = S.types[i['type']]
    off = {f[0]: f[3] for f in t['fields']}; todo = set(T)
    for r in range(i['count']):
        o = i['rows'] + t['rs'] * r; n = cell(K, o, t['fields'][0])
        if n in T:
            struct.pack_into('<i', K.data, o + off['初期値'], T[n][2 if x2 else 0]); struct.pack_into('<i', K.data, o + off['最大値'], T[n][3 if x2 else 1]); todo.discard(n)
    assert not todo, todo
    os.makedirs(os.path.dirname(path_out), exist_ok=True); open(path_out, 'wb').write(K.encode())
variable(gd + 'Variable.bin', False)
variable(os.path.join(pack, 'Supports x2/Romfs/GameData/Variable.bin'), True)
print('Supports x2 folder rebuilt:', len(T), 'values')
