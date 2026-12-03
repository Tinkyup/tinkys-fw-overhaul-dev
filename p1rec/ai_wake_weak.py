"""Enemy AI pass 2 (owner: "do the rest"; main packs only). Story and side-story maps (Dispos SC*), enemy rows (軍 1):
A. Wake: AI_AC_AttackRange (hold until a unit is in reach, forever) -> AI_AC_TurnAttackRange with turn WAKE in front of
   its old arguments (the game's own condition: turn >= N, or a unit in reach; the game uses it on ~240 units with N
   2-13, 3 most often). Only units that would then walk at the army (移動 NearestEnemy / WeakEnemy), with no special
   action, no movement box (移動制限) and not a boss (SID_撃破対象 or ボス in the id). Guards, escapees, area units,
   lord-hunters keep the game's setting.
B. Weakest-unit targeting: thief / assassin types and the pegasus / bird fliers that walk at the nearest unit
   (AI_MV_NearestEnemy) -> AI_MV_WeakEnemy (the game's own sequence, 4 units used it). Wyvern lines are left alone.
Every change logged to p1rec/ai_changes2.json (file, group, idx, pid, field, old, new) for make_nodiff.py."""
import sys, glob, os, struct, json, shutil, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell
from sk import SK
WAKE = 4
WEAK = {'JID_ローグ', 'JID_シャドーシーカー', 'JID_トリックスター', 'JID_天翼兵', 'JID_聖天翼兵', 'JID_カラドリオス', 'JID_バイヴ・カハ'}
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; M = G + 'Dispos/'; V = '/home/claude/gd/x/GameData/Dispos/'
B = '/home/claude/p1rec/bak_ai2/'
P = SK(G + 'Person.bin')
def boss(pid): return bool(pid) and ('ボス' in pid or (pid in P.rows and 'SID_撃破対象' in (P.get(pid, 13) or [])))
log = []; files = sorted(set(os.path.basename(f) for d in (V, M) for f in glob.glob(d + 'SC*.bin')))
for fn in files:
    if '_Display' in fn: continue
    in_pack = os.path.exists(M + fn)
    if in_pack and not os.path.exists(B + fn): shutil.copy(M + fn, B + fn)
    src = B + fn if in_pack else V + fn
    K = IsFile(open(src, 'rb').read()); Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; rs = t['rs']; F = {f[0]: f for f in t['fields']}
    ch = []
    def put(o, nm, k, pid, fld, old, new):
        if new is None: K.ptr.pop(o + F[fld][3], None); K.data[o + F[fld][3]:o + F[fld][3] + 8] = bytes(8)
        else: K.set_ptr(o + F[fld][3], ('s', new))
        ch.append(dict(group=nm, idx=k, pid=pid, field=fld, old=old, new=new))
    for lo, nm in K.labels:
        nm = nm if isinstance(nm, str) else K.pstr(nm)
        try: c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; slot = K.target(lo + 0x20)
        except Exception: continue
        if not slot or slot[0] != 'd' or nm == '配置': continue
        for k in range(c):
            o = slot[1] + rs * k; g = lambda f: cell(K, o, F[f])
            if g('軍') != 1: continue
            pid = g('個人'); job = P.get(pid, 7) if pid in P.rows else None
            if g('移動') == 'AI_MV_NearestEnemy' and job in WEAK and not boss(pid):
                put(o, nm, k, pid, '移動', 'AI_MV_NearestEnemy', 'AI_MV_WeakEnemy')
            if (g('条件') == 'AI_AC_AttackRange' and g('移動') in ('AI_MV_NearestEnemy', 'AI_MV_WeakEnemy') and g('行動') == 'AI_MI_Null'
                    and not g('移動制限') and not boss(pid)):
                oa = g('条件引数')
                put(o, nm, k, pid, '条件', 'AI_AC_AttackRange', 'AI_AC_TurnAttackRange')
                put(o, nm, k, pid, '条件引数', oa, str(WAKE) if oa is None else '%d,%s' % (WAKE, oa))
    if ch:
        open(M + fn, 'wb').write(K.encode()); log.append(dict(file=fn, new_file=not in_pack, changes=ch))
json.dump(log, open('/home/claude/p1rec/ai_changes2.json', 'w'), ensure_ascii=False, indent=1)
cnt = collections.Counter((c['field'], c['new'] if c['field'] != '条件引数' else 'turn arg') for f in log for c in f['changes'])
print('files', len(log), '(new to the pack:', sum(1 for f in log if f['new_file']), ')', dict(cnt))
