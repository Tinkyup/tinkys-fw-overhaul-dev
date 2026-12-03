"""Anatolia's exchange also teaches: 6 Kunlun magic tomes and 7 qi skill manuals, new items cloned from Archive B
(use 16, 付与スキル = the spell / skill; same scheme as Tialla's manuals and Dietrich's scrolls). Added to the list
FW_Anatolia after her four gun trades. Price: Kunlun magic 2 Spellshards each, qi skills 2 Warrior's Soulstones each;
unlimited stock."""
import sys, struct, zstandard, re
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
KUN = ['SID_彷徨える壁', 'SID_硝子の車輪', 'SID_大地の顎', 'SID_砂嵐の大隊', 'SID_裁きの剣', 'SID_無垢なる巨人']
QI = ['SID_流気功１', 'SID_気の熟知', 'SID_FW_気功', 'SID_FW_逆掌', 'SID_FW_陰陽転', 'SID_連貫円滑', 'SID_経路増築']
I = SK(P); N = [f[0] for f in I.F]; S = SK(G + 'GameData/Skill.bin')
for s in KUN + QI: assert s in S.rows, s
for s in KUN: assert 'IID_' + s[4:] in I.rows and 'SID_崑崙魔法' in I.get('IID_' + s[4:], N.index('装備スキル')), s
ITEMS = []
for pre, lst in (('Kunlun', KUN), ('Qi', QI)):
    for n, s in enumerate(lst):
        iid = 'IID_FW_%s_%02d' % (pre, n)
        if iid not in I.rows: I.clone('IID_アーカイヴβ', iid)
        I.sptr(iid, 0, 'MIID_FW_%s_%02d' % (pre, n)); I.sptr(iid, 2, 'MIID_H_FW_%s' % pre); I.strs(iid, N.index('付与スキル'), [s])
        ITEMS.append((iid, pre, n, s))
I.save(P); I = SK(P)
C = zstandard.ZstdCompressor(level=19)
HELP = {'USen': {'Kunlun': 'Use to learn this Kunlun magic.\nNeeds the Authority Manuals patch.', 'Qi': 'Use to learn this qi skill.\nNeeds the Authority Manuals patch.'},
        'CNzh': {'Kunlun': '使用后习得这项昆仑魔法。\n需要安装“指挥教本”代码补丁。', 'Qi': '使用后习得这项气功技能。\n需要安装“指挥教本”代码补丁。'}}
for lang in ('USen', 'CNzh'):
    SM, _ = msbtx.load(G + f'Msg/{lang}/Skill.msbt.zst'); fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    def put(labl, txt, lk):
        b = (txt + '\x00').encode()
        if labl in M.labels: M.texts[M.labels[labl]] = b
        else: M.add(labl, b, lk)
    assert M.texts[M.labels['MIID_H_FW_Manual']].decode().split('\n')[1].rstrip('\x00') == HELP[lang]['Qi'].split('\n')[1]
    for pre in ('Kunlun', 'Qi'): put('MIID_H_FW_' + pre, HELP[lang][pre], 'MIID_H_FW_Scroll')
    for iid, pre, n, s in ITEMS:
        if pre == 'Kunlun': t = M.texts[M.labels[I.get('IID_' + s[4:], 0)]].split(b'\x00')[0].split(b'\x0e')[0].decode()
        else: t = SM.texts[SM.labels[S.get(s, 0)]].split(b'\x00')[0].split(b'\x0e')[0].decode()
        assert t and len(t) <= (23 if lang == 'USen' else 9), (s, t)
        put('MIID_FW_%s_%02d' % (pre, n), t, 'MIID_FW_Scroll_00')
    open(fn, 'wb').write(C.compress(M.encode()))
K = IsFile(open(P, 'rb').read()); RS = 112
lab = {n: l for l, n in K.labels}; h = lab['FW_Anatolia']; c0 = struct.unpack_from('<H', K.data, h + 0x12)[0]; b0 = K.target(h + 0x20)[1]
if c0 != 4: print('list already extended', c0); sys.exit()
def gmax():
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == '店' and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd'][0]
    cnt = struct.unpack_from('<H', K.data, a + 0x12)[0]; first = K.target(a + 40)[1]; m = 0
    for r in range(cnt):
        hh = first + 48 * r; m = max(m, struct.unpack_from('<H', K.data, hh + 0x16)[0]); c = struct.unpack_from('<H', K.data, hh + 0x12)[0]
        if (hh + 0x20) in K.ptr:
            b = K.target(hh + 0x20)[1]
            for j in range(c): m = max(m, struct.unpack_from('<H', K.data, b + RS * j + 0x16)[0])
    return m
gid = gmax(); total = c0 + len(ITEMS)
old = [(bytes(K.data[b0 + RS * j:b0 + RS * (j + 1)]), {t - (b0 + RS * j): K.ptr[t] for t in K.ptr if b0 + RS * j <= t < b0 + RS * (j + 1)}) for j in range(c0)]
blob = K.append(bytes(RS * total))
for j, (raw, ptrs) in enumerate(old):
    o = blob + RS * j; K.data[o:o + RS] = raw
    for rel, v in ptrs.items(): K.ptr[o + rel] = v
TB, TP = old[0]
for j, (iid, pre, n, s) in enumerate(ITEMS):
    o = blob + RS * (c0 + j); K.data[o:o + RS] = TB
    for rel, v in TP.items(): K.ptr[o + rel] = v
    gid += 1; struct.pack_into('<H', K.data, o + 0x10, c0 + j); struct.pack_into('<H', K.data, o + 0x16, gid)
    K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
    K.set_ptr(o + 40, ('s', iid))
    K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
    struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 0; K.data[o + 108] = 0
    arr = K.append(bytes(16)); K.set_ptr(arr, ('s', 'IID_マジックアレイ' if pre == 'Kunlun' else 'IID_戦魂石')); cn = K.append(bytes([2]) + bytes(8))
    struct.pack_into('<HH', K.data, o + 72, 1, 16); K.set_ptr(o + 80, ('d', arr)); struct.pack_into('<HH', K.data, o + 88, 1, 1); K.set_ptr(o + 96, ('d', cn))
struct.pack_into('<H', K.data, h + 0x12, total); K.set_ptr(h + 0x20, ('d', blob))
open(P, 'wb').write(K.encode()); print('items', len(ITEMS), 'list rows', total)
