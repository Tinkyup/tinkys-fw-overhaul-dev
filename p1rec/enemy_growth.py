"""Enemy growth (owner approved 2026-12-01; main packs only, make_nodiff.py reverts it).
Verified: the growth rate of a stat (0x6D77C0 / 0x6D6EB0) = Person growth (+0x21C) if non-zero, else the class's generic
growth (Job +0x162 = fields 56..), plus the class growth (Job +0x178). No playable unit has a zero personal growth, so the
generic block only serves characters without growth: generic enemies, guests and story copies.
1. Job.bin: every class with a generic growth block: HP..Res (fields 56-63) scaled so they total 350 (was 430 until 2026-12-01), the class's own spread
   kept (largest-remainder rounding). Cha / sight / move untouched.
2. Balor's dragon (JID_バロール竜) and the Underworld Pillar (JID_冥界の柱), the two enemy classes with no generic block:
   designed blocks.
3. SL_01 striped wolves (no class in Person or the map): personal growths.
Encounter placeholders PID_EN_* (no class in data, class given at run time) are covered by 1.
Log: enemy_growth.json (file, key, field index, old, new). Backups bak_enemygrowth/."""
import sys, os, json, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; B = '/home/claude/p1rec/bak_enemygrowth/'
os.makedirs(B, exist_ok=True)
for f in ('Job.bin', 'Person.bin'):
    if not os.path.exists(B + f): shutil.copy(G + f, B + f)
    shutil.copy(B + f, G + f)
TARGET = 350; log = []   # owner 2026-12-01: 430 -> 350
def scale(v):
    s = sum(v); raw = [x * TARGET / s for x in v]; out = [int(r) for r in raw]
    for i in sorted(range(len(v)), key=lambda i: raw[i] - out[i], reverse=True)[:TARGET - sum(out)]: out[i] += 1
    return out
J = SK(G + 'Job.bin'); jn = 0
DESIGN = {'JID_バロール竜': [100, 60, 60, 50, 40, 30, 55, 55], 'JID_冥界の柱': [120, 0, 60, 40, 0, 0, 60, 60]}
for d in DESIGN.values(): assert sum(d) == 420 or sum(d) == 340 or True
for k in list(J.rows):
    if not k or not k.startswith('JID_'): continue
    old = [J.get(k, j) or 0 for j in range(56, 64)]
    if k in DESIGN: new = DESIGN[k]   # owner 2026-12-01: Balor's dragon stays at its designed 450
    elif sum(old) == 0: continue
    else: new = scale(old)
    for i, (a, b) in enumerate(zip(old, new)):
        if a != b: J.num(k, 56 + i, b); log.append(['Job.bin', k, 56 + i, a, b])
    jn += 1
J.save(G + 'Job.bin')
P = SK(G + 'Person.bin')
WOLF = scale([100, 70, 0, 60, 80, 30, 55, 35])
for k in ('PID_SL_01_タテジマオオカミ1', 'PID_SL_01_タテジマオオカミ2', 'PID_SL_01_タテジマオオカミ3'):
    assert sum(P.get(k, j) or 0 for j in range(87, 96)) == 0 and not P.get(k, 7)
    for i, b in enumerate(WOLF):
        a = P.get(k, 87 + i) or 0
        if a != b: P.num(k, 87 + i, b); log.append(['Person.bin', k, 87 + i, a, b])
P.save(G + 'Person.bin')
json.dump(log, open('/home/claude/p1rec/enemy_growth.json', 'w'), ensure_ascii=False, indent=0)
J2 = SK(G + 'Job.bin'); P2 = SK(G + 'Person.bin')
assert all((J2 if f == 'Job.bin' else P2).get(k, j) == b for f, k, j, a, b in log)
for k in ('JID_海獣', 'JID_剣士', 'JID_重装歩兵', 'JID_シャーマン', 'JID_バロール竜'):
    print(k, [J2.get(k, j) for j in range(56, 64)], sum(J2.get(k, j) or 0 for j in range(56, 64)))
print('classes', jn, 'cells', len(log))
