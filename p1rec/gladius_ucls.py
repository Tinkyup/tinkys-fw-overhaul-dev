"""Owner 2026-12-04 (Gladius recruit plan): Gladius joins as Shido, but his class ability Gladiator's Finish works in
Swordmaster instead of Shido. Both rows (SID_FW_ucls_グラディウス = part A, SID_[e]FW_ucls_グラディウス = part B) have the
class marker as the first entry of each 必要スキル group (field 30); SID_[e]FW_job_シドー -> SID_[e]FW_job_ソードマスター.
Help text tag: EN [Shido] -> [Swordmaster], CN 【侍道】 -> 【刀剑将领】 (the tag the other Swordmaster abilities use, e.g.
MSID_H_FW_UCls_Guj / _Dit). In place on the Mods tree; backups in bak_gladius_ucls/ before the first run; idempotent.
build_unit_class_abilities3.py takes the class from the person's 兵種 (Shido), so run this again after any rebuild of it."""
import sys, os, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from sk import SK
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BK = '/home/claude/p1rec/bak_gladius_ucls/'
FILES = ['GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst']
if not os.path.isdir(BK):
    for f in FILES: os.makedirs(os.path.dirname(BK + f), exist_ok=True); shutil.copy(G + f, BK + f)
OLD, NEW = 'SID_[e]FW_job_シドー', 'SID_[e]FW_job_ソードマスター'
S = SK(G + 'GameData/Skill.bin')
assert NEW in S.rows
J = SK(G + 'GameData/Job.bin'); assert any(NEW in (J.get(j, 14) or []) for j in J.rows if j), 'no job carries the marker'
for sid in ('SID_FW_ucls_グラディウス', 'SID_[e]FW_ucls_グラディウス'):
    req = S.get(sid, 30)
    assert req and all(g and g[0] in (OLD, NEW) for g in req), (sid, req)
    new = [[NEW] + g[1:] for g in req]
    if new != req: S.nested(sid, 30, new)
S.save(G + 'GameData/Skill.bin')
C = zstandard.ZstdCompressor(level=19)
TAG = {'USen': ('[Shido]', '[Swordmaster]'), 'CNzh': ('【侍道】', '【刀剑将领】')}
for lang, (a, b) in TAG.items():
    fn = G + f'Msg/{lang}/Skill.msbt.zst'; M, _ = msbtx.load(fn); i = M.labels['MSID_H_FW_UCls_Gra']
    t = bytes(M.texts[i]).decode()
    assert t.startswith(a) or t.startswith(b), t
    if t.startswith(a):
        M.texts[i] = (b + t[len(a):]).encode(); open(fn, 'wb').write(C.compress(M.encode()))
# check against the backups
S0 = SK(BK + 'GameData/Skill.bin'); S = SK(G + 'GameData/Skill.bin')
ch = [k for k in S.rows if k and any(S.get(k, j) != S0.get(k, j) for j in range(len(S.F)))]
assert list(S.rows) == list(S0.rows) and sorted(ch) == sorted(['SID_FW_ucls_グラディウス', 'SID_[e]FW_ucls_グラディウス']), ch
for sid in ch: print(sid, S0.get(sid, 30), '->', S.get(sid, 30))
for lang in TAG:
    M0, _ = msbtx.load(BK + f'Msg/{lang}/Skill.msbt.zst'); M, _ = msbtx.load(G + f'Msg/{lang}/Skill.msbt.zst')
    d = [l for l in M.labels if bytes(M.texts[M.labels[l]]) != bytes(M0.texts[M0.labels[l]])]
    assert set(M.labels) == set(M0.labels) and d == ['MSID_H_FW_UCls_Gra'], d
    print(lang, bytes(M.texts[M.labels[d[0]]]).decode().rstrip('\x00').replace('\n', ' / '))
