"""Owner 2026-12-08: "move tahonia class ability to battlemaster". Coiled Strike (SID_FW_ucls_タホウニア + SID_[e]FW_ucls_タホウニア):
class marker (必要スキル, field 30) The Eternal -> Battlemaster; help tag USen / CNzh; AssetTable (main + Timeskip option) row
[AID_タホウニア, JID_ジ・エターナル, 格闘, ...] -> AB_993FA_W5 (running strike on a counter from 2+ spaces) -> JID_バトルマスター.
Effects unchanged. Backups bak_tahbm/ (first run). Idempotent, edits the current files. Run again after a script that rebuilds
AssetTable / Skill.bin from an older backup (mars_dragon_data.py, lyrah_dragon_data.py)."""
import sys, os, shutil, struct, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from dump import cell
import msbtx
O = '/home/claude/out143/04007EF01F8AE000/'; R = O + 'Mods/romfs/'; BK = '/home/claude/p1rec/bak_tahbm/'; os.makedirs(BK, exist_ok=True)
F = {'Skill.bin': R + 'GameData/Skill.bin', 'AssetTable.bin': R + 'GameData/AssetTable.bin', 'AssetTable_ts.bin': O + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin',
     'USen_Skill.msbt.zst': R + 'Msg/USen/Skill.msbt.zst', 'CNzh_Skill.msbt.zst': R + 'Msg/CNzh/Skill.msbt.zst'}
for n, p in F.items():
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
ROWS = ('SID_FW_ucls_タホウニア', 'SID_[e]FW_ucls_タホウニア'); MK = 'SID_[e]FW_job_バトルマスター'
S = SK(F['Skill.bin'])
for k in ROWS:
    assert S.get(k, 30) in ([['SID_[e]FW_job_ジ・エターナル']], [[MK]])
    if S.get(k, 30) != [[MK]]: S.nested(k, 30, [[MK]])
S.save(F['Skill.bin'])
TXT = {'USen': ('[The Eternal]', '[Battlemaster] Unit can counter at any range\nduring combat. Trigger % = Str. If unit makes a\ncritical, deals +12 damage.'),
       'CNzh': ('【永霸神将】', '【战斗将领】根据力量%几率发动。\n可无视射程进行反击。\n使出必杀的一击时，给予的伤害+12。')}
for l, (old, new) in TXT.items():
    q = new.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= {'USen': 55, 'CNzh': 24}[l]
    p = F[l + '_Skill.msbt.zst']; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Tah']; t = new.encode() + b'\0'
    if M.texts[i] != t:
        assert M.texts[i].decode().rstrip('\0') == old + new[len(new.split('】' if l == 'CNzh' else ']')[0]) + 1:], M.texts[i].decode()
        M.texts[i] = t; open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
def rows(A): return [[cell(A.K, A.i['rows'] + A.t['rs'] * r, f) for f in A.F] for r in range(A.i['count'])]
for n in ('AssetTable.bin', 'AssetTable_ts.bin'):
    A = SK(F[n]); assert A.F[0][:2] == ('条件', 'string[,]') or list(A.F[0][:2]) == ['条件', 'string[,]']
    hit = [r for r, v in enumerate(rows(A)) if v[0] and v[0][0][:1] == ['AID_タホウニア'] and 'AB_993FA_W5' in repr(v)]; assert len(hit) == 1, hit
    a = A.i['rows'] + A.t['rs'] * hit[0]; c = cell(A.K, a, A.F[0]); assert len(c) == 1 and c[0][1] in ('JID_ジ・エターナル', 'JID_バトルマスター')
    if c[0][1] != 'JID_バトルマスター':
        A.rows['@'] = a; A.nested('@', 0, [[c[0][0], 'JID_バトルマスター'] + c[0][2:]]); A.save(F[n])
    X, Y = rows(SK(BK + n)), rows(SK(F[n])); assert len(X) == len(Y)
    for r, (x, y) in enumerate(zip(X, Y)):
        if x != y: print(n, r, [(u, v) for u, v in zip(x, y) if u != v])
X, Y = SK(BK + 'Skill.bin'), SK(F['Skill.bin']); assert list(X.rows) == list(Y.rows)
for k in Y.rows:
    for j in range(len(Y.F)):
        if X.get(k, j) != Y.get(k, j): print(k, Y.F[j][0], X.get(k, j), '->', Y.get(k, j))
for l in TXT:
    X, Y = msbtx.load(BK + l + '_Skill.msbt.zst')[0], msbtx.load(F[l + '_Skill.msbt.zst'])[0]; assert X.labels == Y.labels
    print(l, [k for k, i in X.labels.items() if X.texts[i] != Y.texts[i]])
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', R], capture_output=True, text=True); print(r.stdout.strip()); assert r.returncode == 0
