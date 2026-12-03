"""Boss table for the NG+ boss HP stock +1 and boss spoils (p1rec/boss_stock.json: pid -> target HP stock 1..3).
Members: the 90 SID_撃破対象 rows (boss_pids.json) and (owner 2026-12-01, "All stock enemies") every enemy (Dispos 軍 1,
story / paralogue / side maps, not GraphicCheck / Dummy / _Display) whose Person 強制スキル has an HP stock skill but
no SID_撃破対象: 98 rows (Part 3 lords and copies, Part 2 named enemies, Yasin SCXX_06, Viniquius SCXX_08, ...).
Target = highest stock in 強制スキル and the 難易度差分 row, + 1, at most 3. Also writes stock_enemies.json."""
import sys, os, json, collections
sys.argv = ['x']; exec(open('/tmp/dispos_list.py').read().split("if __name__")[0])
from dump import key
GD = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; VD = '/home/claude/gd/x/GameData/'
B = json.load(open('/home/claude/p1rec/boss_pids.json')); Bs = set(B)
files = sorted(set(os.listdir(VD + 'Dispos')) | set(os.listdir(GD + 'Dispos')))
extra = set()
for fn in files:
    if not fn.endswith('.bin') or fn.startswith(('Graphic', 'Dummy')) or '_Display' in fn: continue
    for g, r in rows(fn):
        k = r['個人']
        if r['軍'] == 1 and k in P.rows and k not in Bs and 'ストック' in str(P.get(k, 13)): extra.add(k)
K = P.K; Sc = Schema(K); did = {}
for x in Sc.inst:
    if x['name'] == '難易度差分':
        t = Sc.types[x['type']]
        for r in range(x['count']):
            o = x['rows'] + t['rs'] * r; did[key(K, o)] = str([cell(K, o, f) for f in t['fields']])
def st(txt): return max([n for n, c in ((1, 'ストック１'), (2, 'ストック２'), (3, 'ストック３')) if c in txt] or [0])
out = {}
for k in sorted(Bs | extra):
    cur = max(st(str(P.get(k, 13))), st(did.get(P.get(k, 23), '')))
    out[k] = min(cur + 1, 3)
json.dump(sorted(extra), open('/home/claude/p1rec/stock_enemies.json', 'w'), ensure_ascii=False, indent=0)
json.dump(out, open('/home/claude/p1rec/boss_stock.json', 'w'), ensure_ascii=False)
print('bosses', len(Bs), 'stock enemies', len(extra), 'total', len(out), collections.Counter(out.values()),
      'extra targets', collections.Counter(out[k] for k in extra))
