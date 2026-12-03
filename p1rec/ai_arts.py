"""Enemy AI pass 1 (owner: go; main packs only, the no-difficulty packs keep the base game's AI).
Map units (Dispos, 軍 1) whose attack behaviour ignores what they carry:
- carries a weapon with a combat art (Item 装備..禁止スキル hold a 種類 2 skill) and uses AI_AT_Attack -> AI_AT_ArtsAttack
  (the game's own sequence: command 70 'try an art' before the plain attack);
- has a battalion (軍団兵) and uses AI_AT_Attack -> AI_AT_GambitAttack (or ...ToArtsAttackEach if it also has an art
  weapon); has a battalion and uses AI_AT_ArtsAttack -> AI_AT_GambitAttackToArtsAttackEach (gambit, then art);
- carries a healing staff and uses AI_AT_Attack -> AI_AT_AttackToHeal, AI_AT_GambitAttack -> AI_AT_GambitAttackHeal.
Targeted behaviours (Hero / Force / Person ...) are left alone: they pick their own target. *_Display files untouched.
Every change is logged to p1rec/ai_changes.json so make_nodiff.py can put the base game's values back."""
import sys, glob, os, struct, json, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; M = G + 'Dispos/'; V = '/home/claude/gd/x/GameData/Dispos/'
B = '/home/claude/p1rec/bak_ai/'
HEAL = {'IID_ライブ', 'IID_リライブ', 'IID_リカバー', 'IID_リブロー', 'IID_レスト', 'IID_フィジカル', 'IID_クレストエール', 'IID_クレストル'}
I = SK(G + 'Item.bin'); S = SK(G + 'Skill.bin')
ARTW = set()
for k in I.rows:
    if not k: continue
    for j in range(52, 59):
        v = I.get(k, j)
        if any(isinstance(x, str) and x in S.rows and S.get(x, 8) == 2 for x in (v if isinstance(v, list) else [v])): ARTW.add(k)
def decide(at, bat, art, heal):
    if at == 'AI_AT_Attack':
        if bat: return 'AI_AT_GambitAttackToArtsAttackEach' if art else 'AI_AT_GambitAttack'
        if heal: return 'AI_AT_AttackToHeal'
        if art: return 'AI_AT_ArtsAttack'
    if at == 'AI_AT_ArtsAttack' and bat: return 'AI_AT_GambitAttackToArtsAttackEach'
    if at == 'AI_AT_GambitAttack':
        if heal: return 'AI_AT_GambitAttackHeal'
        if art: return 'AI_AT_GambitAttackToArtsAttackEach'
    return None
log = []; files = sorted(set(os.path.basename(f) for pat in ('SC*', 'Tr*', 'DB*', 'SL*', 'KL*') for d in (V, M) for f in glob.glob(d + pat + '.bin')))
for fn in files:
    if '_Display' in fn: continue
    in_pack = os.path.exists(M + fn)
    if in_pack and not os.path.exists(B + fn): shutil.copy(M + fn, B + fn)
    src = B + fn if in_pack else V + fn
    K = IsFile(open(src, 'rb').read()); Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; rs = t['rs']; F = {f[0]: f for f in t['fields']}
    ch = []
    for lo, nm in K.labels:
        nm = nm if isinstance(nm, str) else K.pstr(nm)
        try: c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; slot = K.target(lo + 0x20)
        except Exception: continue
        if not slot or slot[0] != 'd' or nm == '配置': continue
        for k in range(c):
            o = slot[1] + rs * k
            if cell(K, o, F['軍']) != 1: continue
            at = cell(K, o, F['攻撃']); its = [cell(K, o, F['アイテム' + '１２３４５'[q]]) for q in range(5)]
            new = decide(at, bool(cell(K, o, F['軍団兵'])), any(i in ARTW for i in its if i), any(i in HEAL for i in its if i))
            if new:
                K.set_ptr(o + F['攻撃'][3], ('s', new)); ch.append(dict(group=nm, idx=k, pid=cell(K, o, F['個人']), old=at, new=new))
    if ch:
        open(M + fn, 'wb').write(K.encode()); log.append(dict(file=fn, new_file=not in_pack, changes=ch))
json.dump(log, open('/home/claude/p1rec/ai_changes.json', 'w'), ensure_ascii=False, indent=1)
import collections
cnt = collections.Counter((c['old'], c['new']) for f in log for c in f['changes'])
print('files', len(log), '(new to the pack:', sum(1 for f in log if f['new_file']), ') rows', sum(cnt.values()))
for k, v in cnt.most_common(): print('  ', v, k)
