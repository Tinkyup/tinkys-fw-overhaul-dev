"""Anna's Part 3 shop: a premium selection that changes with the weekday. Seven lists FW_Anna_<weekday> (gold prices =
each item's own price, stock 1, restocked every chapter) and seven weekday hub rows in place of her one Part 3 row.
Mon the ten stat boosters; Tue the six rings + Haze Badge + Sea-Spirit Charm; Wed the five break amulets; Thu / Fri
the thirteen gems; Sat the six skill treatises + luxury food crates; Sun the six skill manuals + the two weapon crates.
Her Part 1 chapter stock (list 帝都ダグシオン_アンナの店) is untouched."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
DAYS = ['月', '火', '水', '木', '金', '土', '日']
SEL = {
 '月': ['IID_天使の衣', 'IID_力のしずく', 'IID_精霊の粉', 'IID_秘伝の書', 'IID_はやての羽', 'IID_女神の像', 'IID_大亀の甲羅', 'IID_魔除け', 'IID_黒真珠', 'IID_風呼びの靴'],
 '火': ['IID_射手の指輪', 'IID_幻影の指輪', 'IID_狩人の指輪', 'IID_女神の指輪', 'IID_巨人の指輪', 'IID_疾風の指輪', 'IID_陽炎の勲章', 'IID_海霊のお守り'],
 '水': ['IID_剣殺しの護符', 'IID_槍殺しの護符', 'IID_斧殺しの護符', 'IID_弓殺しの護符', 'IID_籠手殺しの護符'],
 '木': ['IID_風来の宝珠', 'IID_追撃の宝珠', 'IID_迅雷の宝珠', 'IID_轟炎の宝珠', 'IID_翠嵐の宝珠', 'IID_絶風の宝珠', 'IID_精霊の宝珠'],
 '金': ['IID_祝勝の宝珠', 'IID_毒狩の宝珠', 'IID_毒喰の宝珠', 'IID_挑戦の宝珠', 'IID_必聖の宝珠', 'IID_奇跡の宝珠'],
 '土': ['IID_秘蔵の戦術書', 'IID_秘蔵の馬術書', 'IID_秘蔵の重装術書', 'IID_秘蔵の飛行術書', 'IID_秘蔵の黒魔術書', 'IID_秘蔵の白魔術書', 'IID_高級肉箱', 'IID_高級野菜箱', 'IID_高級魚箱'],
 '日': ['IID_戦術書', 'IID_馬術書', 'IID_重装術書', 'IID_飛行術書', 'IID_黒魔術書', 'IID_白魔術書', 'IID_高級な武具箱', 'IID_ダ・ミナの武具箱']}
I = SK(P); N = [f[0] for f in I.F]
for d in DAYS:
    for k in SEL[d]: assert k in I.rows and I.get(k, N.index('値段')) > 0, k
K = IsFile(open(P, 'rb').read()); RS = 112
def state():
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == '店' and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd'][0]
    return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 40)[1]
def gmax():
    a, cnt, first = state(); m = 0
    for r in range(cnt):
        h = first + 48 * r; m = max(m, struct.unpack_from('<H', K.data, h + 0x16)[0]); c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        if (h + 0x20) in K.ptr:
            b = K.target(h + 0x20)[1]
            for j in range(c): m = max(m, struct.unpack_from('<H', K.data, b + RS * j + 0x16)[0])
    return m
lab = {n: l for l, n in K.labels}
mk = lab['帝都ダグシオン_市場']; tb0 = K.target(mk + 0x20)[1]
TB = bytes(K.data[tb0:tb0 + RS]); TP = {t - tb0: K.ptr[t] for t in K.ptr if tb0 <= t < tb0 + RS}
HB = bytes(K.data[mk:mk + 48]); HP = {t - mk: K.ptr[t] for t in K.ptr if mk <= t < mk + 48}
gid = gmax(); made = 0
for d in DAYS:
    name = 'FW_Anna_' + d; rows = SEL[d]
    if name in lab: continue
    a, cnt, first = state(); at = first + 48 * cnt
    K.insert(at, 48); a, cnt, first = state()
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', name)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, cnt); struct.pack_into('<H', K.data, at + 0x12, len(rows)); struct.pack_into('<H', K.data, at + 0x16, gid)
    blob = K.append(bytes(RS * len(rows)))
    a, cnt, first = state(); at = first + 48 * cnt
    K.set_ptr(at + 0x20, ('d', blob))
    for j, it in enumerate(rows):
        o = blob + RS * j; K.data[o:o + RS] = TB
        for rel, v in TP.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
        if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
        K.set_ptr(o + 40, ('s', it))
        K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
        for q in (80, 96): K.ptr.pop(o + q, None)
        K.data[o + 72:o + 104] = bytes(32)
        struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 1; K.data[o + 108] = 1
    a, cnt, first = state(); at = first + 48 * cnt
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1); made += 1
open(P, 'wb').write(K.encode()); print('lists', made, 'items', sum(len(v) for v in SEL.values()))
# --- hub rows (conditions in slots 1-3, action in slot 4)
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab2(o): return s(o + OFF['識別ラベル'])
G3 = 'キャラ_A30_3部'
def sc(d): return [('曜日指定', [d]), ('施設アクセス可拡張', ['Shop', 'FW_Anna_' + d]), ('フラグチェック', ['共有_特殊_ソレル外伝_クリア']), ('施設開始拡張', ['月会話', 'Shop', 'FW_Anna_' + d])]
r = [o for o in rows_of(G3) if lab2(o) == 'アンナさんの店']; n = 0
if len(r) == 1:
    cur = get_scripts(r[0], sl)
    assert cur == [('施設アクセス可拡張', ['Shop', '帝都ダグシオン_アンナの店']), ('フラグチェック', ['共有_特殊_ソレル外伝_クリア']), ('施設開始拡張', ['月会話', 'Shop', '帝都ダグシオン_アンナの店'])], cur
    set_scripts(r[0], sl, sc('月')); n += 1
    for d in DAYS[1:]:
        a = [o for o in rows_of(G3) if lab2(o) == 'アンナさんの店'][0]
        o = append_row(G3, rs, a); set_scripts(o, sl, sc(d)); n += 1
open(P, 'wb').write(F.encode()); print('hub rows', n)
