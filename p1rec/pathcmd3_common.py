"""Shared helpers of the three path commands of 2026-12-12 (pray.py, channel.py, aim.py). Same method as riposte_stance.py:
rows are clones of existing rows, backups in bak_<tag>/ before the first run, idempotent, and the result is compared with the
backup. The commands go into Job.bin 戦技スキル (the class's command set, see path_commands_arts.py), never into 所持スキル
(the passive set, see path_commands_unpassive.py)."""
import sys, os, shutil, struct, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec', '/home/claude/work33'): sys.path.insert(0, p)
from sk import SK
from dump import key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst',
         'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
F1 = struct.unpack('<I', struct.pack('<f', 1.0))[0]
# Owner 2026-12-13: the existing commands given to more classes (cmd_classes_1213.py); command -> (Job.bin column, classes)
CLS1213 = {
    'SID_FW_狙い': (19, ['JID_フォレストナイト', 'JID_フォレストナイト下馬', 'JID_ボウナイト', 'JID_ボウナイト下馬']),
    'SID_FW_盾の守り': (19, ['JID_ガーディアン', 'JID_ホーリーランサー']),   # was 14 (所持スキル) until 12-15: not in the menu there
    'SID_FW_集中': (19, ['JID_トルバドール', 'JID_トルバドール下馬', 'JID_ヴァルキュリウム', 'JID_ヴァルキュリウム下馬']),
    'SID_FW_祈り': (19, ['JID_セーレ', 'JID_セーレ下馬']),
}
# cmd_classes_1214.py (owner 2026-12-14: "Light Cavalry should get rev up / Badhbh Cath - Soar and Channel / The Trident - Pray and Guard")
CLS1214 = {
    'SID_FW_疾走': (19, ['JID_軽騎兵']),
    'SID_FW_天翔': (19, ['JID_バイヴ・カハ']),
    'SID_FW_集中': (19, ['JID_バイヴ・カハ', 'JID_バイヴ・カハ下馬']),
    'SID_FW_祈り': (19, ['JID_ザ・トライデント']),
    'SID_FW_盾の守り': (19, ['JID_ザ・トライデント']),
}
# pathcmd4.py's classes (2026-12-13)
PC4JOBS = ['JID_ローグ', 'JID_レンジャー', 'JID_シャドーシーカー', 'JID_トリックスター', 'JID_天翼兵', 'JID_聖天翼兵', 'JID_騎甲駝兵',
           'JID_バーディンガー', 'JID_オリハルディア', 'JID_ザ・キャバリアー', 'JID_ドラグーン', 'JID_ドラゴンマスター']
PC5JOBS = ['JID_カラドリオス', 'JID_カラドリオス下馬', 'JID_ハイエピタフ', 'JID_ハイエピタフ下馬']   # pathcmd5.py (2026-12-13)
def fbits(v): return struct.unpack('<I', struct.pack('<f', v))[0]

class Build:
    def __init__(s, tag):
        s.BK = '/home/claude/p1rec/bak_%s/' % tag; os.makedirs(s.BK, exist_ok=True)
        for f in FILES:
            if not os.path.exists(s.BK + f.replace('/', '_')): shutil.copy(R + f, s.BK + f.replace('/', '_'))
        s.S = SK(G + 'Skill.bin'); s.sf = [f[0] for f in s.S.F]; s.rows = []
        i = s.S.S.inst[3]; t = s.S.S.types[i['type']]; assert i['name'] == 'モーション'
        s.MKEYS = {key(s.S.K, i['rows'] + t['rs'] * r) for r in range(i['count'])}
    def ix(s, name, nth=0): return [j for j, n in enumerate(s.sf) if n == name][nth]
    def clone(s, src, new):
        if new not in s.S.rows: s.S.clone(src, new)
        s.rows.append(new)
    def st(s, k, j, v):   # string / data reference
        if s.S.get(k, j) != v:
            if v is None: s.S.K.set_ptr(s.S.o(k) + s.S.F[j][3], None)
            else: s.S.sptr(k, j, v)
    def ls(s, k, j, v):
        if (s.S.get(k, j) or []) != v: s.S.strs(k, j, v)
    def nest(s, k, j, v):
        if (s.S.get(k, j) or []) != v: s.S.nested(k, j, v)
    def nm(s, k, j, v):
        if s.S.F[j][1] == 'float':
            if s.S.get(k, j) != fbits(v): struct.pack_into('<f', s.S.K.data, s.S.o(k) + s.S.F[j][3], v); s.S.log.append((k, s.S.F[j][0], v))
        elif s.S.get(k, j) != v: s.S.num(k, j, v)
    def zero_stats(s, k):   # flat combat stats 57-65, flat stats 75-85 -> 0; multipliers 66-74, 86-96 -> 1.0
        for j in list(range(57, 66)) + list(range(75, 86)): s.nm(k, j, 0)
        for j in list(range(66, 75)) + list(range(86, 97)): s.nm(k, j, 1.0)
    def motion(s, k, v):
        assert v in s.MKEYS, v; s.st(k, 147, v); s.st(k, 148, v)
    def save(s): s.S.save(G + 'Skill.bin')
    def jobs(s, cmd, jobs):
        J = SK(G + 'Job.bin'); assert (J.F[14][0], J.F[19][0], J.F[19][3]) == ('所持スキル', '戦技スキル', 224)
        for j in jobs:
            arts = list(J.get(j, 19) or []); assert cmd not in (J.get(j, 14) or []), j
            if cmd not in arts: J.strs(j, 19, arts + [cmd])
        J.save(G + 'Job.bin')
    def text(s, T, MENU):
        for _, en, cn in list(T.values()) + list(MENU.values()):
            for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, (t, max(map(len, t.split('\n'))))
            assert not any(c.isascii() and c.isalpha() for c in cn), cn
        C = zstandard.ZstdCompressor(level=19)
        for fn, rows in (('Skill', T), ('System_Bmap', MENU)):
            for n, lang in enumerate(('USen', 'CNzh')):
                p = R + 'Msg/%s/%s.msbt.zst' % (lang, fn); M, _ = msbtx.load(p); ch = False
                for l, v in rows.items():
                    x = v[1 + n].encode() + b'\0'
                    if l in M.labels:
                        if M.texts[M.labels[l]] != x: M.texts[M.labels[l]] = x; ch = True
                    else: M.add(l, x, v[0]); ch = True
                if ch: open(p, 'wb').write(C.compress(M.encode()))
    def check(s, cmd, jobs, also=()):
        for sc in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
            r = subprocess.run([sys.executable, '/home/claude/p1rec/' + sc[0]] + sc[1:], capture_output=True, text=True)
            assert r.returncode == 0, (sc, r.stdout[-400:], r.stderr[-800:]); print(sc[0], r.stdout.strip()[-200:])
        B, N = SK(s.BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
        row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
        diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
        sib = lambda k: any(t in k for t in ('FW_祈り', 'FW_集中', 'FW_狙い', 'SID_FW_全有効', 'FW_隠密', 'FW_天翔', 'FW_疾走', 'FW_竜哮', 'FW_双持'))   # + pathcmd4.py's / pathcmd5.py's rows   # the sibling commands' rows (each script has its own backup)
        assert all(k in s.rows or k in also or sib(k) for k in diff), [k for k in diff if k not in s.rows and not sib(k)]
        print('Skill rows new / changed vs backup:', diff)
        BJ, NJ = SK(s.BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
        jd = [(k, NJ.F[i][0]) for k in NJ.rows for i in range(len(NJ.F)) if NJ.get(k, i) != BJ.get(k, i)]
        SIB = ['JID_プリースト', 'JID_ビショップ', 'JID_ワイズマン', 'JID_ジ・アヴァタール', 'JID_シャーマン', 'JID_ウァテス', 'JID_ドルイド',
               'JID_アーチャー', 'JID_スナイパー', 'JID_マスターアーチ', 'JID_ザ・カラミティ'] + [j for C in (CLS1213, CLS1214) for c, (col, l) in C.items() if col == 19 for j in l] + PC4JOBS + PC5JOBS
        assert set(jd) <= {(j, '戦技スキル') for j in list(jobs) + SIB}, jd
        print('Job cells changed vs backup:', jd)
