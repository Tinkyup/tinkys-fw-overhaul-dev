"""Owner 2026-12-02: Lechner's Blink of an Eye (Lv 15) becomes a learned, equippable ability, so his personal rows have
room for his hidden abilities. Skill.bin: SID_FW_瞬転_習得 = clone of SID_瞬転 (Maxim's personal, unchanged) with
種類 1 (ability) and no 無効スキル link to SID_個人スキル無効; same name / help / co-learned helper SID_[e]瞬転[付与].
Growth.bin LID_レヒネル Lv 15 row -> SID_FW_瞬転_習得. Backups p1rec/bak_lechblink/. Idempotent. Run skill_tiers_fix.py."""
import sys, struct
sys.path.insert(0, '/tmp')
from lidlib import *
NEW = 'SID_FW_瞬転_習得'
if NEW not in S.rows: S.clone('SID_瞬転', NEW)
S.num(NEW, 8, 1); S.nested(NEW, 31, []); S.num(NEW, 12, 0)
assert S.get(NEW, 0) == 'MSID_Flickering' and S.get(NEW, 119) == ['SID_[e]瞬転[付与]']
S.save(G + 'Skill.bin')
c, b = grp('LID_レヒネル'); hit = 0
for q in range(c):
    o = b + rs * q
    if cell(K, o, F[3]) in ('SID_瞬転', NEW):
        assert cell(K, o, F[0]) == 15; K.ptr.pop(o + F[3][3], None); K.set_ptr(o + F[3][3], ('s', NEW)); hit += 1
assert hit == 1
open(G + 'Growth.bin', 'wb').write(K.encode())
K2 = IsFile(open(G + 'Growth.bin', 'rb').read())
print([r for r in dump('LID_レヒネル') if r[0]], 'skill kind', SK(G + 'Skill.bin').get(NEW, 8))
