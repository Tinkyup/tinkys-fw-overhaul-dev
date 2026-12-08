"""Owner 2026-12-08: "Faster Renown : approved", "Better gifts: approved - can you make it so it lists each unit's favorite gifts and
disliked gifts".
1. Optional folder 'Faster Renown': every positive Renown gain is doubled at its one entry point 0x8B8A10 (0x8B8A34 'mov w19,w1' -> stub).
   Not the table (必要経験 halved): the save stores the points, so an old save would jump levels on loading and the skipped levels'
   rewards / unlock flags (written only when a gain changes the level, 0x7188A0) would be lost. Doubling the gain has the same speed.
2. Optional folder 'Better Gifts': the points of a given gift are doubled (0x102623C 'mov w21,w0' -> 'lsl w21,w0,#1'). The reaction
   lines use the undoubled value. Adds up with Supports x2 (that one doubles again in 0x8EC500).
3. Base mod: the help box of the Gifts command lists the person's favorite gifts (Profile.bin 贈り物_好; liked types 分類_好 when there
   are none) and dislikes (贈り物_嫌 + 分類_嫌 types for which some gift really gives 0). 0xEB2804 -> stub: label
   '<施設会話用識別子>_<number of 経歴 rows + 256 x 演説 + 4096 x number of 贈り物_好>' of the active profile row; when the text is missing (other languages) the game's help stays.
   Texts: System_Hub.msbt USen / CNzh, at most 3 lines. Re-run after changes to Profile.bin, gift items or System_Hub.msbt,
   and after scripts that rebuild the base IPS. Idempotent; backups and records in bak_gifthelp/."""
import os, sys, json, struct, shutil, itertools
import zstandard
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_gifthelp/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/exefs', '/home/claude/p1rec'): sys.path.insert(0, p)
os.chdir('/home/claude/exefs')
import msbtx
from isfile import IsFile; from isschema import Schema; from dump import cell, key
def rd(f):
    d = open(f, 'rb').read(); r = {}; p = 5
    while d[p:p + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', d, p); p += 6; r[a] = d[p:p + n]; p += n
    return r
def wr(rs, f):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(bytes(o + b'EEOF'))
# ---- texts
def table(f, n):
    K = IsFile(open(R + 'Mods/romfs/GameData/' + f, 'rb').read()); Sc = Schema(K); i = next(x for x in Sc.inst if x['name'] == n)
    t = Sc.types[i['type']]; F = {q[0]: q for q in t['fields']}
    for r in range(i['count']):
        a = i['rows'] + t['rs'] * r; yield str(key(K, a)), (lambda c, a=a: cell(K, a, F[c]))
TYPE = {'飲み物': ('drinks', '饮品'), '子供': ('kids\' things', '儿童用品'), '甘味': ('sweets', '甜食'), 'テフ': ('coffee', '特芙'), '動物': ('animals', '动物'),
  '服飾': ('clothing', '服饰'), '女性': ('romance', '女性用品'), '野菜': ('vegetables', '蔬菜'), '音楽': ('music', '音乐'), '料理': ('cooking', '料理'),
  '旅行': ('travel', '旅行'), '魔法': ('magic', '魔法'), '芸術': ('art', '艺术'), '戦闘': ('combat', '战斗'), '鍛錬': ('training', '锻炼'), '馬': ('horses', '马'),
  'チェス': ('board games', '桌上游戏'), '本': ('books', '书籍'), '農業': ('farming', '农业'), '釣り': ('fishing', '钓鱼'), '魚': ('fish', '鱼'), '弓': ('bows', '弓'),
  '勲章': ('medals', '勋章'), '辛味': ('spicy food', '辣味'), '宝石': ('jewels', '宝石'), '化粧': ('cosmetics', '化妆品'), '刃物': ('blades', '刀具'),
  '絵': ('paintings', '绘画'), '肉': ('meat', '肉'), '酒': ('liquor', '酒'), '花': ('flowers', '花'), '高級品': ('luxuries', '高级品'), '遺物': ('relics', '遗物')}
GIFT = {k: (g('名前'), list(g('分類') or [])) for k, g in table('Item.bin', 'アイテム') if g('用途') == 19}
def points0(t, it):   # the game's own test, 0x981DE0: True = gives no points
    if it in t[0]: return False
    if it in t[1]: return True
    return sum(c in t[2] for c in GIFT[it][1]) < sum(c in t[3] for c in GIFT[it][1])
T = {}; src = {}
for k, g in table('Profile.bin', 'プロフィール'):
    t = tuple(tuple(g(c) or ()) for c in ('贈り物_好', '贈り物_嫌', '分類_好', '分類_嫌')); c = g('施設会話用識別子')
    if c and (t[0] or t[2]):
        lab = '%s_%d' % (c, len(g('経歴') or []) + 256 * g('演説') + 4096 * len(t[0])); src.setdefault(lab, []).append(k)
        if T.setdefault(lab, t) != t: sys.exit('two tastes for one label: %s %s' % (lab, src[lab]))
def wrap(head, words, w, sep, sp):
    out = []; cur = head
    for i, x in enumerate(words):
        x += sep if i < len(words) - 1 else ''
        if len(cur) + len(sp) + len(x) > w and i: out.append(cur); cur = x
        elif len(cur) + len(sp) + len(x) > w: out.append(cur); cur = x
        else: cur += sp + x
    return out + [cur]
NM = {}; cutn = []
def text(lang, lab):
    t = T[lab]; j = 0 if lang == 'USen' else 1; w = (36, 16)[j]; sep = (',', '、')[j]; sp = (' ', '')[j]; N = NM[lang]
    name = lambda i: N[GIFT[i][0]]
    fav = [name(i) for i in t[0] if i in GIFT] or None
    z = [c for c in t[3] if any(c in GIFT[i][1] and points0(t, i) for i in GIFT)]
    dis = [name(i) for i in t[1] if i in GIFT and not set(GIFT[i][1]) & set(z)] + [TYPE[c][j] for c in z]
    A = (('Favorites:', '最喜欢：')[j], fav) if fav else (('Likes:', '喜欢：')[j], [TYPE[c][j] for c in t[2] if c != 'なし'])
    best = lambda h, ws: min((wrap(h, list(q), w, sep, sp) for q in itertools.permutations(ws)), key=len) if len(ws) < 6 else wrap(h, ws, w, sep, sp)
    d = best(('Dislikes:', '不喜欢：')[j], dis or [('none', '无')[j]]); a = best(A[0], A[1]); n = len(A[1])
    if len(a) + len(d) > 3: a = best(('Likes:', '喜欢：')[j], A[1])     # shorter heading before anything is left out
    while len(a) + len(d) > 3: n -= 1; a = best(A[0], A[1][:n])
    if n < len(A[1]): cutn.append((lang, lab, A[1][n:], d))
    s = '\n'.join(a + d); assert all(len(x) <= w for x in s.split('\n')), (lab, s); return s
for lang in ('USen', 'CNzh'):
    P = R + 'Mods/romfs/Msg/%s/' % lang; f = P + 'System_Hub.msbt.zst'
    if not os.path.exists(BK + lang + '.zst'): shutil.copy(f, BK + lang + '.zst')
    m, _ = msbtx.load(P + 'Item.msbt.zst'); NM[lang] = {k: m.texts[i].rstrip(b'\0').decode() for k, i in m.labels.items() if k.startswith('MIID_') and not k.startswith('MIID_H_')}
    m, _ = msbtx.load(f); old = {k: m.texts[i] for k, i in m.labels.items() if k not in T}; like = 'MID_HubMenu_Gift_Help'
    for lab in T:
        b_ = text(lang, lab).encode() + b'\0'
        if lab in m.labels: m.texts[m.labels[lab]] = b_
        else: m.add(lab, b_, like)
    raw = m.encode(); z = zstandard.ZstdCompressor(level=19).compress(raw)
    if msbtx.raw(f) != raw: open(f, 'wb').write(z)
    m2, _ = msbtx.load(f); assert all(m2.texts[m2.labels[k]] == v for k, v in old.items()) and len(m2.labels) == len(old) + len(T)
    print(lang, 'texts', len(T), 'others unchanged', len(old))
print('lists cut to fit:', len(cutn)); [print('  ', c) for c in cutn]
# ---- code
RECS = rd(BP)
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
OPT = {'Faster Renown': R + 'Faster Renown/exefs/%s.ips' % bid, 'Better Gifts': R + 'Better Gifts/exefs/%s.ips' % bid}
for f in OPT.values():
    if os.path.exists(f): os.remove(f)
wr(RECS, BP); BEFORE = dict(RECS)
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
def free(a):
    for d, _, fs in os.walk(R):
        for f in fs:
            if f.endswith('.ips'):
                for o, v in rd(os.path.join(d, f)).items(): assert not (o < a + 0x104 and a + 0x100 < o + len(v)), (hex(a), d)
def stub(items, lo0):
    for lo in [lo0] + list(range(0x700000, 0x1a00000, 0x80000)):
        try: return fwsw.make_gaps2(gapasm)(lo, lo + 0xe0000).assemble(items)
        except (IndexError, StopIteration): pass
chk(0xeb2804, 'ldr x20, [x0, #0x58]'); chk(0xeb2808, 'mov w0, #0x13'); free(0xeb2804)
assert mem[0x1add93b:0x1add941] == b'%s_%d\0'
lb, code = stub([('L', 'S'), 'ldr x20,[x0,#0x58]', 'sub sp,sp,#0x10', 'cbz x20,{e}', 'ldr x0,[x20,#0x120]', 'cbz x0,{e}', 'bl @0x982200', 'cbz x0,{e}',
  'ldr x1,[x0,#0xa0]', 'cbz x1,{e}', 'ldrh w2,[x0,#0x78]', 'ldrb w3,[x0,#0x130]', 'add w2,w2,w3,lsl #8', 'ldrh w3,[x0,#0xf0]', 'add w2,w2,w3,lsl #12', 'adrp x0,0x1add000', 'add x0,x0,#0x93b', 'bl @0x7abde0', 'str x0,[sp]',
  'adrp x8,0x216a000', 'ldr x8,[x8,#0x778]', 'ldr x0,[x8]', 'cbz x0,{e}', 'mov w8,#0x3938', 'add x0,x0,x8', 'mov x1,sp', 'bl @0xa66f00', 'cbz x0,{e}',
  'ldr x1,[sp]', 'add x0,x19,#8', 'bl @0x60a020', ('L', 'e'), 'add sp,sp,#0x10', 'b @0xeb2808'], 0xe80000)
code[0xeb2804] = b(0xeb2804, lb['S'], False)
new = {a + 0x100: struct.pack('<I', x) for a, x in code.items()}; assert not set(new) & set(RECS)
RECS.update(new); wr(RECS, BP); json.dump(sorted(new), open(WR, 'w'))
now = rd(BP); assert all(now[a] == v for a, v in BEFORE.items()) and set(now) - set(BEFORE) == set(new)
print('gift help stub', hex(lb['S']), len(code), 'words; base records', len(BEFORE), '->', len(now))
chk(0x8b8a34, 'mov w19, w1'); chk(0x8b8a38, 'bl #0x826370'); free(0x8b8a34)
l2, c2 = stub([('L', 'S'), 'cmp w1,#0', 'lsl w19,w1,#1', 'csel w19,w19,w1,gt', 'b @0x8b8a38'], 0x880000); c2[0x8b8a34] = b(0x8b8a34, l2['S'], False)
wr({a + 0x100: struct.pack('<I', x) for a, x in c2.items()}, OPT['Faster Renown'])
chk(0x102623c, 'mov w21, w0'); free(0x102623c); wr({0x102633c: struct.pack('<I', asm('lsl w21,w0,#1'))}, OPT['Better Gifts'])
for n, f in OPT.items(): print(n, [(hex(a - 0x100), ' '.join((i.mnemonic, i.op_str))) for a, v in sorted(rd(f).items()) for i in md.disasm(v, a - 0x100)])
if '-v' in sys.argv:
    show(code, lb['S'], 60)
    for k in ('USen', 'CNzh'): [print(lab, src[lab][0], '|', text(k, lab).replace('\n', ' / ')) for lab in list(T)[::9]]
