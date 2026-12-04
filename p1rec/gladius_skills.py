"""Owner 2026-12-04 (Gladius recruit plan, approved numbers):
- Learnset LID_グラディウス: Lv 20 Blows, Not Words / 以拳代言 (SID_FW_拳語): if foe attacks first, Avo+20, Crit+10 for unit
  during combat; Lv 35 Blows, Not Words+ (SID_FW_拳語＋): Avo+30, Crit+20, Atk+5, replaces the Lv 20 one (無効スキル on the
  base, like Myson's Riddler's Step). Template: the game's Raging Counter+ (SID_怒涛の反撃＋: 立場 4 = foe attacks first,
  タイミング 4, stat block). 種類 1, 習得優先 1 / 2, 装備優先 200 / 210 as SID_FW_謎歩 / ＋.
- Hidden bonds, within 2 spaces (marker auras 内射程 1 / 外射程 2 like Shenlo / Baozi; Bertrand's marker already exists):
  Same Teacher: Gladius Crit+20 near Bertrand; Bertrand Hit+20, Avo+10 near Gladius.
  Giant Hunters: Gladius Def x1.5 near Mars (rate field 守備 = 1.5); Mars Str x1.5 near Gladius (rate field 力 = 1.5).
  Rows SID_[e]FW_Gladius_with_Bertrand / _Bertrand_with_Gladius (clones of SID_[e]FW_Bertrand_with_Maxim) and
  SID_[e]FW_Gladius_with_Mars / _Mars_with_Gladius (clones of SID_[e]FW_Shenlo_with_Baozi); added to 強制スキル.
- Stats-page display rows: hidden_display_data.py entries (Gladius_bond new, Bertrand_bond and Mars_bond), then
  hidden_display.py, skill_tiers_fix.py and check_class_abilities.py are run by this script.
Backups bak_gladius_skills/ (Skill.bin, Person.bin, Growth.bin, USen / CNzh Skill.msbt.zst, hidden_display_data.py)
before the first run. Idempotent."""
import sys, os, shutil, struct, subprocess, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; PR = '/home/claude/p1rec/'
BK = PR + 'bak_gladius_skills/'
FILES = {'Skill.bin': G + 'Skill.bin', 'Person.bin': G + 'Person.bin', 'Growth.bin': G + 'Growth.bin',
         'USen_Skill.msbt.zst': R + 'Msg/USen/Skill.msbt.zst', 'CNzh_Skill.msbt.zst': R + 'Msg/CNzh/Skill.msbt.zst',
         'hidden_display_data.py': PR + 'hidden_display_data.py'}
if not os.path.isdir(BK):
    os.makedirs(BK)
    for b, p in FILES.items(): shutil.copy(p, BK + b)
F15 = 1069547520; F10 = 1065353216          # float 1.5 / 1.0 in the rate fields
# ---------------- Skill.bin
S = SK(G + 'Skill.bin')
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
def new(src, sid):
    if sid not in S.rows: S.clone(src, sid)
_sptr, _strs, _nested, _num = S.sptr, S.strs, S.nested, S.num          # write only when the value differs, so a rerun
S.sptr = lambda k, j, v: None if S.get(k, j) == v else _sptr(k, j, v)  # does not leave orphaned copies in the file
S.strs = lambda k, j, v: None if (S.get(k, j) or []) == v else _strs(k, j, v)
S.nested = lambda k, j, v: None if (S.get(k, j) or []) == v else _nested(k, j, v)
for sid, plus in (('SID_FW_拳語', False), ('SID_FW_拳語＋', True)):
    new('SID_怒涛の反撃＋', sid)
    S.sptr(sid, 0, 'MSID_FW_BlowsWords'); S.sptr(sid, 2, 'MSID_H_FW_BlowsWordsP' if plus else 'MSID_H_FW_BlowsWords')
    if plus: S.sptr(sid, 1, 'MID_Plus')
    else: clr(sid, 1)
    S.strs(sid, 3, []); S.num(sid, 12, 2 if plus else 1); S.num(sid, 15, 210 if plus else 200)
    S.num(sid, 57, 5 if plus else 0); S.num(sid, 58, 5 if plus else 0); S.num(sid, 62, 30 if plus else 20); S.num(sid, 63, 20 if plus else 10)
    S.nested(sid, 31, [] if plus else [['SID_FW_拳語＋']]); S.sptr(sid, 154, 'IconSkill_SID_熟練の反撃術')
for who in ('Gladius', 'Mars'):
    mk, mke = f'SID_[e]FW_mk_{who}', f'SID_[e]FW_mk_{who}[e]'
    new('SID_[e]FW_mk_Shenlo[e]', mke); new('SID_[e]FW_mk_Shenlo', mk); S.strs(mk, 120, [mke]); S.num(mk, 46, 1); S.num(mk, 47, 2)
assert (S.get('SID_[e]FW_mk_Bertrand', 46), S.get('SID_[e]FW_mk_Bertrand', 47)) == (1, 2)
PAIR = {'SID_[e]FW_Gladius_with_Bertrand': ('SID_[e]FW_Bertrand_with_Maxim', 'SID_[e]FW_mk_Bertrand[e]', {63: 20}, {}),
        'SID_[e]FW_Bertrand_with_Gladius': ('SID_[e]FW_Bertrand_with_Maxim', 'SID_[e]FW_mk_Gladius[e]', {61: 20, 62: 10}, {}),
        'SID_[e]FW_Gladius_with_Mars': ('SID_[e]FW_Shenlo_with_Baozi', 'SID_[e]FW_mk_Mars[e]', {}, {92: F15}),
        'SID_[e]FW_Mars_with_Gladius': ('SID_[e]FW_Shenlo_with_Baozi', 'SID_[e]FW_mk_Gladius[e]', {}, {87: F15})}
for sid, (src, req, flat, rate) in PAIR.items():
    new(src, sid); clr(sid, 0); clr(sid, 2); clr(sid, 1); S.strs(sid, 3, []); S.nested(sid, 30, [[req]])
    for j in range(57, 66): S.num(sid, j, flat.get(j, 0))
    for j in range(86, 96):
        assert S.F[j][1] == 'float' and S.F[j][2] == 4; struct.pack_into('<I', S.K.data, S.o(sid) + S.F[j][3], rate.get(j, F10))
S.save(G + 'Skill.bin')
# ---------------- Person.bin 強制スキル (field 13)
P = SK(G + 'Person.bin')
ADD = {'PID_グラディウス': ['SID_[e]FW_mk_Gladius', 'SID_[e]FW_Gladius_with_Bertrand', 'SID_[e]FW_Gladius_with_Mars'],
       'PID_ベルトラン': ['SID_[e]FW_Bertrand_with_Gladius'],
       'PID_マーズ': ['SID_[e]FW_mk_Mars', 'SID_[e]FW_Mars_with_Gladius']}
assert 'SID_[e]FW_mk_Bertrand' in P.get('PID_ベルトラン', 13)
for pid, add in ADD.items():
    cur = P.get(pid, 13); miss = [x for x in add if x not in cur]
    if miss:
        disp = [x for x in cur if x.startswith('SID_[e]FW_disp_')]; rest = [x for x in cur if x not in disp]
        P.strs(pid, 13, rest + miss + disp)          # keep the display rows last, as hidden_display.py appends them
P.save(G + 'Person.bin')
# ---------------- Growth.bin LID_グラディウス rows (helpers as in build_c5_data.py)
K = IsFile(open(G + 'Growth.bin', 'rb').read())
def lid_sheet():
    sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; return inst, sc.types[inst['type']]
inst, t = lid_sheet(); FL = t['fields']
def hdr(name):
    inst, _ = lid_sheet()
    for r in range(inst['count']):
        a = inst['rows'] + 48 * r
        if key(K, a) == name: return a
def rows_of(name):
    a = hdr(name); cnt = struct.unpack_from('<H', K.data, a + 0x12)[0]; tg = K.target(a + 0x20)[1]
    return [[cell(K, tg + 72 * i, f) for f in FL] for i in range(cnt)]
def add_rows(lid, rows):
    have = [(r[0], r[1], r[2], r[3]) for r in rows_of(lid)]; rows = [r for r in rows if r not in have]
    if not rows: return
    a = hdr(lid); c = struct.unpack_from('<H', K.data, a + 0x12)[0]; b = K.target(a + 0x20)[1]
    inst, _ = lid_sheet(); ids = []
    for r in range(inst['count']):
        x = inst['rows'] + 48 * r; ids.append(struct.unpack_from('<H', K.data, x + 0x16)[0]); cc = struct.unpack_from('<H', K.data, x + 0x12)[0]
        if cc:
            tg = K.target(x + 0x20)[1]; ids += [struct.unpack_from('<H', K.data, tg + 72 * i + 0x16)[0] for i in range(cc)]
    nid = max(ids) + 1
    old = [(bytes(K.data[b + 72 * i:b + 72 * (i + 1)]), {r: K.ptr[b + 72 * i + r] for r in range(0, 72, 8) if (b + 72 * i + r) in K.ptr}) for i in range(c)]
    blk = K.append(bytes(72 * (c + len(rows))))
    for i, (raw, ptrs) in enumerate(old):
        o = blk + 72 * i; K.data[o:o + 72] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    for n, (lv, ty, rk, sk) in enumerate(rows):
        o = blk + 72 * (c + n); K.data[o:o + 72] = old[0][0]
        K.set_ptr(o + 8, ('s', lid)); struct.pack_into('<HHHH', K.data, o + 0x10, c + n, 1, 1, nid); nid += 1
        struct.pack_into('<BBB', K.data, o + 32, lv, ty, rk); K.set_ptr(o + 40, ('s', sk)); struct.pack_into('<HH', K.data, o + 56, 0, 8); K.ptr.pop(o + 64, None)
    a = hdr(lid); struct.pack_into('<H', K.data, a + 0x12, c + len(rows)); K.set_ptr(a + 0x20, ('d', blk)); print(lid, '+', rows)
add_rows('LID_グラディウス', [(20, 0, 0, 'SID_FW_拳語'), (35, 0, 0, 'SID_FW_拳語＋')])
open(G + 'Growth.bin', 'wb').write(K.encode())
print('LID_グラディウス', [r[:4] for r in rows_of('LID_グラディウス')])
# ---------------- Skill.msbt EN / CN
TXT = {'MSID_FW_BlowsWords': ('Blows, Not Words', '以拳代言'),
       'MSID_H_FW_BlowsWords': ('If foe attacks first, grants Avo+20, Crit+10 to unit\nduring combat.', '若战斗时为后攻，\n回避+20，必杀+10。'),
       'MSID_H_FW_BlowsWordsP': ('If foe attacks first, grants Avo+30, Crit+20, Atk+5\nto unit during combat.', '若战斗时为后攻，\n回避+30，必杀+20，攻击力+5。')}
C = zstandard.ZstdCompressor(level=19)
for i, lang in enumerate(('USen', 'CNzh')):
    fn = R + f'Msg/{lang}/Skill.msbt.zst'; M, _ = msbtx.load(fn); ch = False
    for lab, v in TXT.items():
        ls = v[i].split('\n'); assert len(ls) <= 3 and all(len(x) <= (55, 24)[i] for x in ls), (lab, ls)
        b = (v[i] + '\x00').encode()
        if lab not in M.labels: M.add(lab, b, 'MSID_FuriousCounter' if '_H_' not in lab else 'MSID_H_FuriousCounter+'); ch = True
        elif bytes(M.texts[M.labels[lab]]) != b: M.texts[M.labels[lab]] = b; ch = True
    if ch: open(fn, 'wb').write(C.compress(M.encode()))
# ---------------- display rows (hidden_display_data.py)
D = open(PR + 'hidden_display_data.py', encoding='utf-8').read()
OLD_B = """ ('PID_ベルトラン', 'Bertrand_bond', 'White-Maned Squire', '白鬃的侍从', 'When Bertrand and Maxim are within 2 spaces of each\\nother, both get Atk+4, Avo+15.', '贝特兰与马克西姆相距2格以内时，\\n双方攻击力+4，回避+15。', B),"""
NEW_B = """ ('PID_ベルトラン', 'Bertrand_bond', 'White-Maned Squire', '白鬃的侍从', 'Within 2 spaces of Maxim: Atk+4, Avo+15.\\nWithin 2 spaces of Gladius: Hit+20, Avo+10.', '与马克西姆相距2格以内时：\\n攻击力+4，回避+15。与古拉迪乌斯\\n相距2格以内时：命中+20，回避+10。', B),   # owner 2026-12-04: + Gladius (Same Teacher)"""
ADD_ROWS = """ ('PID_グラディウス', 'Gladius_bond', 'Same Teacher', '同源之武', 'Within 2 spaces of Bertrand: Crit+20.\\nWithin 2 spaces of Mars: Def x1.5.', '与贝特兰相距2格以内时：必杀+20。\\n与马兹相距2格以内时：防守×1.5。', B),   # owner 2026-12-04
 ('PID_マーズ', 'Mars_bond', 'Giant Hunters', '猎巨同袍', 'Within 2 spaces of Gladius: Str x1.5.', '与古拉迪乌斯相距2格以内时：\\n力量×1.5。', B),   # owner 2026-12-04
]"""
if 'Gladius_bond' not in D:
    assert D.count(OLD_B) == 1 and D.rstrip().endswith(']')
    D = D.replace(OLD_B, NEW_B); D = D.rstrip()[:-1] + ADD_ROWS + '\n'
    open(PR + 'hidden_display_data.py', 'w', encoding='utf-8').write(D)
# hidden_display.py rewrites every unit's 強制スキル list on each run (same content, but the file keeps growing with
# orphaned copies), so it runs only while the Gladius display row is still missing.
need_disp = 'SID_[e]FW_disp_Gladius_bond' not in SK(G + 'Skill.bin').rows
for s in (['hidden_display.py'] if need_disp else []) + ['skill_tiers_fix.py', 'check_class_abilities.py']:
    r = subprocess.run([sys.executable, PR + s], capture_output=True, text=True); print(s, r.returncode, r.stdout.strip()[-300:])
    assert r.returncode == 0, r.stderr[-2000:]
# ---------------- check against the backups
S0 = SK(BK + 'Skill.bin'); S = SK(G + 'Skill.bin')
added = [k for k in S.rows if k not in S0.rows]; changed = [k for k in S0.rows if k in S.rows and any(S.get(k, j) != S0.get(k, j) for j in range(len(S.F)))]
print('Skill rows added', added); print('Skill rows changed', changed)
P0 = SK(BK + 'Person.bin'); P = SK(G + 'Person.bin')
pch = [k for k in P.rows if k and any(P.get(k, j) != P0.get(k, j) for j in range(len(P.F)))]
print('Person rows changed', pch)
for pid in ADD: print(pid, P.get(pid, 13))
