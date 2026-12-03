"""Lyrah's unique black magic Beckoning (owner 2026-12-02, approved plan): data + text. Idempotent.
Item IID_FW_誘引: clone of Berserk (IID_バサーク: Hit 60, range 1-10, 1 use), made black magic (種類 5, 黒魔 1, 白魔 0),
  inflicts SID_[e]FW_誘引 instead of Confusion.
Skill SID_FW_誘引: spell skill (clone of SID_バサーク) giving IID_FW_誘引; Lyrah learns it at black magic rank 9 (row added
  at the end of LID_ライラー).
Status SID_[e]FW_誘引 'Beckoned': clone of Confusion (SID_混乱効果) without its attack ban / dying flag / resistance,
  寿命 3. Only a mark: the code (beckon_code.py) moves a marked non-boss foe to the ally army at the next phase
  start or end.
Markers SID_[e]FW_誘引1/2/3 (clones of the inert SID_エフェクト_操り), added by the code to the beckoned unit's
  equipped list: 1 when it changes sides, 2 / 3 at the next two Player Phase starts; at the Player Phase start after 3
  gets marker 4.
Marker SID_[e]FW_誘引4 (owner 2026-12-02 'proper removal animation'): clone of Poison (SID_毒: timing 15 = start of the
  unit's own phase, effect 10 HP change) with the value -999 instead of -10, no resistance / immunity, no status visuals:
  the game's own phase-start damage is meant to defeat the unit at the start of its next (ally) phase. Not verified
  that this damage can defeat a unit; if it survives, the code removes it at the next Player Phase start."""
import sys, os, struct, shutil, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; V = '/home/claude/msg_in/usen/'
BK = '/home/claude/p1rec/bak_beckon/'; os.makedirs(BK, exist_ok=True)
for f in ('Skill.bin', 'Item.bin', 'Growth.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
ST, SP, M = 'SID_[e]FW_誘引', 'SID_FW_誘引', ['SID_[e]FW_誘引%d' % i for i in (1, 2, 3)]
IID = 'IID_FW_誘引'
M4 = 'SID_[e]FW_誘引4'
# ---------------- Skill.bin
S = SK(G + 'Skill.bin')
for k in ('SID_バサーク', 'SID_混乱効果', 'SID_エフェクト_操り', 'SID_状態異常', 'SID_撃破対象'): assert k in S.rows, k
assert S.get('SID_バサーク', 124) == 'IID_バサーク' and S.get('SID_バサーク', 38) == 20
assert S.get('SID_混乱効果', 119) == ['SID_状態異常', 'SID_攻撃禁止効果', 'SID_瀕死'] and S.get('SID_混乱効果', 53) == 1
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
def new(src, sid):
    if sid not in S.rows: S.clone(src, sid)
new('SID_バサーク', SP); S.sptr(SP, 124, IID)
new('SID_混乱効果', ST); S.sptr(ST, 0, 'MSID_FW_Beckoned'); S.sptr(ST, 2, 'MSID_H_FW_Beckoned'); S.strs(ST, 3, [])
S.strs(ST, 119, ['SID_状態異常']); clr(ST, 121); S.num(ST, 53, 3)
for i, k in enumerate(M, 1):
    new('SID_エフェクト_操り', k); S.sptr(k, 0, 'MSID_FW_Beckoned'); S.sptr(k, 2, 'MSID_H_FW_Beckoned%d' % i); S.num(k, 140, 15)
assert S.get('SID_毒', 19) == 15 and S.get('SID_毒', 38) == 10 and S.get('SID_毒', 39) == ['f6ff']
new('SID_毒', M4); S.sptr(M4, 0, 'MSID_FW_Beckoned'); S.sptr(M4, 2, 'MSID_H_FW_Beckoned4'); S.strs(M4, 3, [])
S.strs(M4, 39, ['19fc']); S.nested(M4, 31, []); clr(M4, 121); clr(M4, 152); clr(M4, 154); S.num(M4, 140, 15)
S.save(G + 'Skill.bin')
# ---------------- Item.bin
I = SK(G + 'Item.bin')
assert I.get('IID_バサーク', 4) == 6 and I.get('IID_バサーク', 5) == 7 and I.get('IID_バサーク', 30) == 1 and I.get('IID_バサーク', 55) == ['SID_混乱効果']
if IID not in I.rows: I.clone('IID_バサーク', IID)
I.sptr(IID, 0, 'MIID_FW_Beckoning'); I.sptr(IID, 2, 'MIID_H_FW_Beckoning')
I.num(IID, 4, 5); I.num(IID, 29, 1); I.num(IID, 30, 0); I.strs(IID, 55, [ST])
I.save(G + 'Item.bin')
# ---------------- Growth.bin: one row (Lv 0, black magic, rank 9, SID_FW_誘引) at the end of LID_ライラー
K = IsFile(open(G + 'Growth.bin', 'rb').read())
def sheet():
    sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; return inst, sc.types[inst['type']]
inst, t = sheet(); F = t['fields']
def hdr(name):
    inst, _ = sheet()
    for r in range(inst['count']):
        a = inst['rows'] + 48 * r
        if key(K, a) == name: return a
h = hdr('LID_ライラー'); cnt = struct.unpack_from('<H', K.data, h + 0x12)[0]; tg = K.target(h + 0x20)[1]
rows = [[cell(K, tg + 72 * i, f) for f in F] for i in range(cnt)]
if any(r[3] == SP for r in rows): print('LID_ライラー already has', SP)
else:
    ids = []
    for r in range(inst['count']):
        a = inst['rows'] + 48 * r; ids.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
        c = struct.unpack_from('<H', K.data, a + 0x12)[0]
        if c:
            b = K.target(a + 0x20)[1]; ids += [struct.unpack_from('<H', K.data, b + 72 * i + 0x16)[0] for i in range(c)]
    last = tg + 72 * (cnt - 1); tpl = bytes(K.data[last:last + 72]); end = tg + 72 * cnt
    K.insert(end, 72)
    for sl in [x for x in K.ptr if end <= x < end + 72]: K.ptr.pop(sl)
    K.data[end:end + 72] = tpl
    K.set_ptr(end + 8, ('s', 'LID_ライラー')); struct.pack_into('<HHHH', K.data, end + 0x10, cnt, 1, 1, max(ids) + 1)
    struct.pack_into('<BBB', K.data, end + 32, 0, 5, 9); K.set_ptr(end + 40, ('s', SP))
    struct.pack_into('<HH', K.data, end + 56, 0, 8)
    h = hdr('LID_ライラー'); struct.pack_into('<H', K.data, h + 0x12, cnt + 1)
    open(G + 'Growth.bin', 'wb').write(K.encode())
    K = IsFile(open(G + 'Growth.bin', 'rb').read()); h = hdr('LID_ライラー'); tg = K.target(h + 0x20)[1]
    c2 = struct.unpack_from('<H', K.data, h + 0x12)[0]; F = sheet()[1]['fields']
    rr = [[cell(K, tg + 72 * i, f) for f in F] for i in range(c2)]
    assert c2 == cnt + 1 and rr[:cnt] == rows and tuple(rr[-1][:4]) == (0, 5, 9, SP), rr[-1]
    print('LID_ライラー', cnt, '->', c2, rr[-1])
# ---------------- text (USen, CNzh)
TX = {'Skill': {'MSID_FW_Beckoned': ('Beckoned', '被诱引'),
                'MSID_H_FW_Beckoned': ('Will defect to your side when the next phase\nbegins or ends. No effect on bosses.',
                                       '下一阶段开始或结束时\n倒戈加入我方。\n对首领无效。'),
                'MSID_H_FW_Beckoned1': ('Fights as an ally. Perishes when its phase\nbegins, 3 turns from now.', '作为友军战斗。\n3回合后自身阶段开始时死亡。'),
                'MSID_H_FW_Beckoned2': ('Fights as an ally. Perishes when its phase\nbegins, 2 turns from now.', '作为友军战斗。\n2回合后自身阶段开始时死亡。'),
                'MSID_H_FW_Beckoned3': ('Fights as an ally. Perishes when its phase\nbegins next turn.', '作为友军战斗。\n下回合自身阶段开始时死亡。'),
                'MSID_H_FW_Beckoned4': ('Perishes when its phase begins.', '自身阶段开始时死亡。')},
      'Item': {'MIID_FW_Beckoning': ('Beckoning', '诱引'),
               'MIID_H_FW_Beckoning': ("Dark magic that bends a foe's will. The foe\nfights as an ally for 3 turns, then perishes.\nNo effect on bosses.",
                                       '扭曲敌人意志的暗魔法。\n使敌人作为友军战斗3回合后死亡。\n对首领无效。')}}
C = zstandard.ZstdCompressor(level=19)
for fn, d in TX.items():
    for lang, li in (('USen', 0), ('CNzh', 1)):
        p = R + f'Msg/{lang}/{fn}.msbt.zst'; src = p if os.path.exists(p) else V + f'{lang}/{fn}.msbt.zst'
        Mm, _ = msbtx.load(src)
        like = 'MSID_H_Confusion' if fn == 'Skill' else 'MIID_H_Basark'
        for lab, tt in d.items():
            txt = tt[li]
            for ln in txt.split('\n'): assert len(ln) <= (55 if li == 0 else 24), (lab, ln)
            assert txt.count('\n') <= 2, lab
            b = (txt + '\x00').encode()
            if lab in Mm.labels: Mm.texts[Mm.labels[lab]] = b
            else: Mm.add(lab, b, like)
        open(p, 'wb').write(C.compress(Mm.encode()))
print('done')
