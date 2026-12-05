"""Owner 2026-12-05: "dietrich: limit the blaze arts to the ink black wen so he can't use them without it" (approved
2026-12-05: "Approve").
Dietrich's Blaze Arts (Skill.bin, 種類 3): SID_影刃 / SID_影刃（バースト） (必要フラグ 使用許可_影刃), SID_影縛 /
SID_影縛（バースト）, SID_影滅 (none). The Ink-Black Wen (IID_漆黒のグウェン) is not an inventory item: it shows in his relic
slot while 連動_ブレイズ固有アイテム表示_ディートリヒ is on (Variable.bin). 必要フラグ entries are ANDed (base game: Eshmel's
白鴉烈光槍０ [!3部, 使用許可_白鴉ノ槍] vs １-５ [3部, 使用許可_白鴉ノ槍]).
Change: that variable is appended to 必要フラグ (field 35) of the five rows. NG+: ng_relic.py turns the relic on from the
start, so there he keeps the arts. Backup p1rec/bak_dietrichrelic/Skill.bin; idempotent; diffed against the backup."""
import sys, os, shutil
for q in ('/home/claude', '/home/claude/gd', '/home/claude/work72', '/home/claude/p1rec'): sys.path.insert(0, q)
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_dietrichrelic/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(P, BK + 'Skill.bin')
REL = '連動_ブレイズ固有アイテム表示_ディートリヒ'
ROWS = ['SID_影刃', 'SID_影刃（バースト）', 'SID_影縛', 'SID_影縛（バースト）', 'SID_影滅']
assert REL.encode() in open('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin', 'rb').read()
S = SK(P); assert S.F[35][0] == '必要フラグ'; ch = 0
for sid in ROWS:
    assert S.get(sid, 8) == 3, sid
    cur = list(S.get(sid, 35) or [])
    if REL not in cur: S.strs(sid, 35, cur + [REL]); ch += 1
if ch: S.save(P)
A, B = SK(BK + 'Skill.bin'), SK(P); assert list(A.rows) == list(B.rows); diff = []
for sid in A.rows:
    for j in range(len(A.F)):
        a, b = A.get(sid, j), B.get(sid, j)
        if a != b:
            assert sid in ROWS and j == 35 and b == (a or []) + [REL], (sid, j, a, b); diff.append(sid)
assert sorted(diff) == sorted(ROWS), diff
print('changed now', ch, '| rows differing from backup:', [(s, B.get(s, 35)) for s in ROWS])
