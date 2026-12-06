"""Owner 2026-12-06: Lyrah turns into her dragon form when she takes a fatal blow, "the same way as Mars" (beckon_code.py
part 3). Owner's choices: survive, full HP as the dragon; once per map; 3 of her phases; her own stats, size 2.
Data part (code: beckon_code.py part 4 and closecall_anyhp_code.py). Backups p1rec/bak_lyrahdragon/ (first run); always
rebuilds from them.
- Job.bin JID_FW_ライラー竜: clone of JID_ライラー竜_３部 (the game's Lyrah dragon class) with every stat block copied from
  her own class JID_ジ・アヴァタール (as Mars's copies JID_ザ・ブレイド), size 2 (game's: 3), move type 10 (as Mars's dragon;
  the game's 15 is shared only with bosses: Queen Hydra, the cocoon, the Underworld pillar), class skills without the two
  boss skills SID_冥光 / SID_定位置戦闘, enemy lists and the difficulty link cleared, class weapon IID_FW_ライラー竜息.
- Item.bin IID_FW_ライラー竜息: clone of IID_ライラー竜_魔攻 (Lyrah's Breath: magic, range 1-2, name, help, look) with Mt 20,
  Hit 90, weight 0, no rank, flags 53 (the values Mars's claw got).
- Skill.bin SID_[e]FW_Lyrah_竜化 (clone of the inert SID_エフェクト_操り, 変身先 JID_FW_ライラー竜: the morph skill, as
  SID_[e]FW_Mars_竜化) and SID_[e]FW_Lyrah_竜化守り (clone of SID_神威の肉体, effect 23 survive, hidden: 表示 4, marker
  配置確率 0xF1 so the closecall_anyhp_code.py stub allows it only while she has not transformed on this map, at any HP).
  Then skill_tiers_fix.py and check_class_abilities.py.
- Person.bin PID_FW_ライラー 強制スキル: + SID_[e]FW_Lyrah_竜化守り before the display rows.
- Variable.bin end section: FW_ライラー竜化 (stamp of the check where she transformed, as FW_マーズ竜化), start value 0.
- AssetTable.bin (main + Timeskip option): rows [JID_ライラー竜_２部] (CD_530) and [JID_ライラー竜_３部] (CD_530x) get the
  alternatives [JID_FW_ライラー竜, !3部] / [JID_FW_ライラー竜, 3部]; row [AID_ライラー, JID_ライラー竜]... (Lyrah dragon look)
  gets [AID_FW_ライラー, JID_FW_ライラー竜]. No rows added."""
import sys, os, struct, shutil, subprocess
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_lyrahdragon/'
os.makedirs(BK, exist_ok=True)
TS = R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'
FILES = {'Job.bin': G + 'Job.bin', 'Item.bin': G + 'Item.bin', 'Variable.bin': G + 'Variable.bin', 'Skill.bin': G + 'Skill.bin',
         'Person.bin': G + 'Person.bin', 'AssetTable.bin': G + 'AssetTable.bin', 'AssetTable_ts.bin': TS}
for n, p in FILES.items():
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
    shutil.copy(BK + n, p)
NJ, NI, SM, SS, PL = 'JID_FW_ライラー竜', 'IID_FW_ライラー竜息', 'SID_[e]FW_Lyrah_竜化', 'SID_[e]FW_Lyrah_竜化守り', 'PID_FW_ライラー'
# ---- Job
J = SK(G + 'Job.bin'); jf = [f[0] for f in J.F]
J.clone('JID_ライラー竜_３部', NJ)
STAT = {'HP', '力', '魔力', '技', '速さ', '幸運', '守備', '魔防', '魅力', '視界', '移動'}
for i in [i for i, f in enumerate(jf) if f in STAT]:
    v = J.get('JID_ジ・アヴァタール', i); J.num(NJ, i, v if v is not None else 0)
for f in ('敵軍スキル', '敵軍猛撃スキル'): J.strs(NJ, jf.index(f), [])
own = J.get(NJ, jf.index('所持スキル')); assert own == ['SID_モンスター', 'SID_ナバテア竜', 'SID_ＺＯＣ無視', 'SID_大型', 'SID_冥光', 'SID_定位置戦闘'], own
J.strs(NJ, jf.index('所持スキル'), own[:4])
J.num(NJ, jf.index('占有サイズ'), 2); J.num(NJ, jf.index('移動タイプ'), 10)
dd = J.o(NJ) + J.F[jf.index('難易度差分')][3]; J.K.ptr.pop(dd, None); struct.pack_into('<Q', J.K.data, dd, 0)
J.strs(NJ, jf.index('専用装備'), [NI])
J.save(G + 'Job.bin')
# ---- Item
I = SK(G + 'Item.bin'); inf = [f[0] for f in I.F]
I.clone('IID_ライラー竜_魔攻', NI)
for f, v in (('威力', 20), ('命中', 90), ('重さ', 0), ('特殊', 0)): I.num(NI, inf.index(f), v)
fl = [i for i, f in enumerate(inf) if f == 'フラグ'][0]; assert I.F[fl][1] == 'b32'
struct.pack_into('<I', I.K.data, I.o(NI) + I.F[fl][3], 53)
I.save(G + 'Item.bin')
# ---- Skill
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert S.F[125][0] == '変身先' and S.F[125][1] == 'data'
S.clone('SID_エフェクト_操り', SM); S.sptr(SM, 125, NJ)
S.clone('SID_神威の肉体', SS); S.num(SS, sf.index('表示'), 4)
PK = sf.index('配置確率'); S.num(SS, PK, 0xF1)
assert all(S.get(k, PK) != 0xF1 for k in S.rows if isinstance(k, str) and k != SS)
S.save(G + 'Skill.bin')
for sc in ('skill_tiers_fix.py', 'check_class_abilities.py'):
    a = [G[:-len('GameData/')]] if sc == 'check_class_abilities.py' else []
    r = subprocess.run(['python3', '/home/claude/p1rec/' + sc] + a, capture_output=True, text=True)
    print(sc, r.returncode, r.stdout.strip().splitlines()[-1:] if r.stdout.strip() else r.stderr[-300:]); assert r.returncode == 0
# ---- Person
P = SK(G + 'Person.bin'); pf = [f[0] for f in P.F]; FI = pf.index('強制スキル'); assert P.F[FI][1:3] == ('data[]', 16)
fs = P.get(PL, FI); assert SS not in fs and fs[-1] == 'SID_[e]FW_disp_Lyrah', fs
P.strs(PL, FI, fs[:-1] + [SS, fs[-1]]); P.save(G + 'Person.bin')
# ---- Variable
K = IsFile(open(G + 'Variable.bin', 'rb').read())
for VAR in ('FW_ライラー竜化',):
    Sc = Schema(K); i = [x for x in Sc.inst if x['name'] == '変数'][0]; tt = Sc.types[i['type']]; Fd = tt['fields']
    rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
    assert VAR not in rowsv
    src = rowsv['FW_周回']; n = i['count']; end = i['rows'] + tt['rs'] * n
    K.insert(end, tt['rs']); mg = Merger(K, K); mg.copy_bytes(src if src < end else src + tt['rs'], end, tt['rs'])
    K.ptr.pop(end + Fd[0][3], None); K.set_ptr(end + Fd[0][3], ('s', VAR))
    ids = [struct.unpack_from('<H', K.data, i['rows'] + tt['rs'] * r + 0x16)[0] for r in range(n)]
    struct.pack_into('<H', K.data, end + 0x10, n); struct.pack_into('<H', K.data, end + 0x16, max(ids) + 1)
    Sc = Schema(K); i2 = [x for x in Sc.inst if x['name'] == '変数'][0]; struct.pack_into('<H', K.data, i2['at'] + 0x12, n + 1)
    fi = [f[0] for f in Fd].index('初期値'); struct.pack_into('<i', K.data, end + Fd[fi][3], 0)
    K = IsFile(K.encode())
open(G + 'Variable.bin', 'wb').write(K.encode())
# ---- AssetTable conditions (8-byte inner elements, as the game's)
def setcond(K, a, conds):
    no = K.append(bytes(16 * len(conds)))
    for m, cl in enumerate(conds):
        inner = K.append(bytes(8 * len(cl)))
        for q, t in enumerate(cl): K.set_ptr(inner + 8 * q, ('s', t))
        struct.pack_into('<HH', K.data, no + 16 * m, len(cl), 8); K.set_ptr(no + 16 * m + 8, ('d', inner))
    struct.pack_into('<HH', K.data, a, len(conds), 16); K.set_ptr(a + 8, ('d', no))
ADD = {(('JID_ライラー竜_２部',),): [NJ, '!3部'], (('JID_ライラー竜_３部',),): [NJ, '3部'],
       (('AID_ライラー', 'JID_ライラー竜'), ('AID_ライラー', 'AID_ライラー竜'), ('PID_竜化_ライラー',)): ['AID_FW_ライラー', NJ]}
for P in (G + 'AssetTable.bin', TS):
    A = SK(P); n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; f0 = A.F[0]; done = []
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    for r in range(n):
        c = before[r][0]; key = tuple(tuple(x) for x in c or [])
        if key in ADD: setcond(A.K, b0 + rs * r + f0[3], c + [ADD[key]]); done.append(r)
    assert len(done) == 3, (P, done)
    open(P, 'wb').write(A.K.encode())
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(n)]
    assert all(after[r] == before[r] for r in range(n) if r not in done)
    for r in done: assert after[r][1:] == before[r][1:] and after[r][0][:-1] == before[r][0]
    print(P[-45:], 'rows', done, [after[r][0][-1] for r in done])
# ---- checks against the backups: only the planned rows / cells differ
for n, extra in (('Job.bin', {NJ}), ('Item.bin', {NI}), ('Person.bin', set())):
    B, N = SK(BK + n), SK(FILES[n]); assert list(N.rows) == list(B.rows) + sorted(extra, key=list(N.rows).index), n
    for k in B.rows:
        for j in range(len(B.F)):
            if n == 'Person.bin' and k == PL and j == FI: continue
            assert B.get(k, j) == N.get(k, j), (n, k, B.F[j][0])
J = SK(G + 'Job.bin'); print(NJ, {jf[i]: J.get(NJ, i) for i in range(len(jf)) if J.get(NJ, i) not in (None, 0, [], '')})
I = SK(G + 'Item.bin'); print(NI, {inf[i]: I.get(NI, i) for i in range(len(inf)) if I.get(NI, i) not in (None, 0, [], '')})
S = SK(G + 'Skill.bin'); print(SM, S.get(SM, 125), '|', SS, {sf[i]: S.get(SS, i) for i in range(len(sf)) if sf[i] in ('効果', '表示', '配置確率', 'タイミング')})
P = SK(G + 'Person.bin'); print(PL, P.get(PL, FI))
