"""Add-on for the RNC Classes Pack (owner 2026-12-08: "small add-on that raises the Classes Pack growths to your totals").
Writes a RuntimePatcher manifest (GameData/Classes/*.json) whose table_patches run after the pack's classes exist (vfs_overlay.cpp
stage 4; PATCH_EXISTING_ROW skips a missing row, so it does nothing without the pack). Per class of the pack, Job.bin:
- 67-75 class growths raised to the mod's totals (rank 2: 60, 3: 80, 4: 100, 5: 140) in steps of 5, shared in proportion to the pack's
  own positive growths (at most 35 in one stat); negative and zero growths stay;
- 45-53 stat caps 99 -> 255 (the runtime writes 99 into every class it adds; the mod's classes have 255);
- 65 / 76 = the cloned class's packed base-game enemy growths (enemy_tiers.py), which the runtime sets to 0.
Usage: python3 classes_pack_balance.py <rnc_classes_pack.json>"""
import sys, os, json, zipfile
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
J = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Job.bin')
pack = json.load(open(sys.argv[1], encoding='utf-8')); K = ['hp', 'str', 'mag', 'dex', 'spd', 'lck', 'def', 'res', 'cha']
TOTAL = {2: 60, 3: 80, 4: 100, 5: 140}; ops = []
for c in pack['classes']:
    g0 = [c['growths'].get(k, 0) for k in K]; g = list(g0); t = TOTAL[c['rank']]; pos = sum(x for x in g0 if x > 0)
    assert all(x % 5 == 0 for x in g0) and sum(g0) <= t
    while sum(g) < t:   # next 5 to the stat furthest below its share
        i = max((i for i in range(9) if g0[i] > 0 and g[i] < 35), key=lambda i: (g0[i] / pos * (t + pos - sum(g0)) - g[i], -i)); g[i] += 5
    assert sum(g) == t and all(a >= b for a, b in zip(g, g0))
    col = {str(67 + i): g[i] for i in range(9)}; col.update({str(45 + i): 255 for i in range(9)})
    col.update({str(j): J.get(c['clone_base'], j) for j in (65, 76)})
    ops.append({'op': 'PATCH_EXISTING_ROW', 'sheet': 0, 'target_key': c['key'], 'columns': col})
    print(c['localization']['USen']['name'] if 'localization' in c else c['key'], c['key'], sum(g0), '->', t, dict(zip(K, zip(g0, g))))
m = {'id': 'tinky_classes_pack_balance', 'name': "Classes Pack Balance (Tinky's FW Overhaul)", 'enabled': True, 'table_patches': {'/GameData/Job.bin': ops}, 'requires_runtime': '>=0.5.1'}
D = '/home/claude/addons/Classes Pack Balance/'; F = 'romfs/GameData/Classes/tinky_classes_pack_balance.json'
os.makedirs(os.path.dirname(D + F), exist_ok=True); json.dump(m, open(D + F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Z = '/home/claude/addons/Classes Pack Balance.zip'
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as z: z.write(D + F, 'Classes Pack Balance/' + F)
print(len(ops), 'classes', Z)
