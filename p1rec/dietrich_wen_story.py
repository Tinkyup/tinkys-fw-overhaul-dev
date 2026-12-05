"""Dietrich gets the Ink-Black Wen only when the story gives it, also in NG+ (owner 2026-12-05: "make him not get in black wen
until in story later (and unlock everything that he's learned then)").
Found (Variable.bin, mod vs base game): the Wen shows while 連動_ブレイズ固有アイテム表示_ディートリヒ is on, which follows
オーバーブレイズ許可_ディートリヒ; in the base game that follows only the date flag 同期_日付_オーバーブレイズ許可_ディートリヒ
(1449/3/8 15:00). ng_relic.py added [FW_周回] and the boon group, and the 2026-11-23 replay change set its 初期値 to 1, so in
Carry-Over he had the Wen from the start. His default Blaze Art 影刃 / 影刃（バースト） also needs 使用許可_影刃, which follows its
own date flag (same date) and nothing else, so he had 影縛 / 影滅 (by level) with the Wen, but not 影刃.
Change (Variable.bin; backup p1rec/bak_dietrichwen/Variable.bin; edits the current file in place, idempotent):
- オーバーブレイズ許可_ディートリヒ: 条件 back to the base game's [[同期_日付_オーバーブレイズ許可_ディートリヒ]], 初期値 back to 0.
- 使用許可_影刃: 条件 gets the OR group [オーバーブレイズ許可_ディートリヒ], so 影刃 is unlocked whenever he has the Wen.
ng_relic.py no longer lists Dietrich. Blaze Arts still need the Wen (dietrich_blaze_relic.py)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'; BK = '/home/claude/p1rec/bak_dietrichwen/Variable.bin'
os.makedirs(os.path.dirname(BK), exist_ok=True)
if not os.path.exists(BK): shutil.copy(G, BK)
def byname(X):
    X.rows = {cell(X.K, X.i['rows'] + X.t['rs'] * r, X.F[0]): X.i['rows'] + X.t['rs'] * r for r in range(X.i['count'])}
    return X
V = byname(SK(G)); F = V.F
J = [j for j, f in enumerate(F) if f[0] == '条件'][0]; I0 = [j for j, f in enumerate(F) if f[0] == '初期値'][0]
OB, SH = 'オーバーブレイズ許可_ディートリヒ', '使用許可_影刃'
assert V.get(SH, J) in ([['同期_日付_使用許可_影刃']], [['同期_日付_使用許可_影刃'], [OB]]), V.get(SH, J)
assert V.get(OB, J)[0] == ['同期_日付_オーバーブレイズ許可_ディートリヒ'], V.get(OB, J)
V.nested(OB, J, [['同期_日付_オーバーブレイズ許可_ディートリヒ']]); import struct; struct.pack_into('<i', V.K.data, V.o(OB) + F[I0][3], 0)   # 初期値 is int (4 bytes)
V.nested(SH, J, [['同期_日付_使用許可_影刃'], [OB]])
V.save(G)
A, B, VAN = byname(SK(BK)), byname(SK(G)), byname(SK('/home/claude/gd/x/GameData/Variable.bin'))
row = lambda X, k: [cell(X.K, X.o(k), f) for f in X.F]
assert set(A.rows) == set(B.rows)
for k in A.rows:
    if k == OB: assert row(B, k) == row(VAN, k), (row(B, k), row(VAN, k))      # the base game's row again
    elif k == SH:
        a, b = row(A, k), row(B, k); assert b[J] == [['同期_日付_使用許可_影刃'], [OB]] and a[:J] + a[J + 1:] == b[:J] + b[J + 1:]
    else: assert row(A, k) == row(B, k), k
print(OB, B.get(OB, J), 'init', B.get(OB, I0)); print(SH, B.get(SH, J))
