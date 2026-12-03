"""Part 3 unit shops, item side: new shop lists in Item.bin 店 (one per weekday for the rotating sellers), Anatolia's
gun exchange, Tialla's authority-art manuals (new items, use 16 = learn 付与スキル) traded for book gifts."""
import sys, struct, json, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/p1rec')
import msbtx
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
DAYS = ['月', '火', '水', '木', '金', '土', '日']
I = SK(P); N = [f[0] for f in I.F]; PR = N.index('値段')
def cat(u, cs): return [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == u and I.get(k, 72) in cs and '_SC' not in k]
FISH = cat(20, range(24, 33)); MEAT = cat(20, range(20, 24)); PLANT = cat(20, range(33, 40)); LEAF = cat(20, [40])
CRATE = [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 17]
METAL = [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 13]
TOME = [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 16 and not k.startswith('IID_FW_')]
ECHO = [k for k in I.rows if I.get(k, 4) == 14 and (I.get(k, 5) == 23 or (I.get(k, 5) == 22 and I.get(k, 72) == 43))]
BOOK = [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 19 and '本' in (I.get(k, 71) or [])]
DEF = {'fish': 100, 'meat': 100, 'plant': 100, 'leaf': 300, 'crate': 3000, 'metal': 1000, 'tome': 10000, 'echo': 2000}
def price(k, kind): return 0 if I.get(k, PR) else DEF[kind]
# --- Tialla's manuals
G1 = __import__('importlib').import_module('importlib')
sys.argv = ['x']
exec(open('/tmp/gr2.py').read().split("VAN=learn")[0])
MOD = learn(G + 'GameData/Growth.bin')
CMD = []
for lid, L in MOD.items():
    for v in L:
        if v[1] == 12 and v[2] and str(v[3]) not in CMD: CMD.append(str(v[3]))
S = SK(G + 'GameData/Skill.bin')
CMD = [s for s in CMD if s in S.rows]
names = {}
for lang in ('USen', 'CNzh'):
    M, _ = msbtx.load(G + f'Msg/{lang}/Skill.msbt.zst')
    for s in CMD:
        lab = S.get(s, 0); t = M.texts[M.labels[lab]].split(b'\x0e')[0].decode('utf8', 'replace').rstrip('\x00') if lab in M.labels else s[4:]
        plus = len(s) - len(s.rstrip('＋'))
        if plus and not t.rstrip().endswith(('+', '＋')): t += ('+' if lang == 'USen' else '＋') * plus
        names.setdefault(s, {})[lang] = t
MAN = []
for n, s in enumerate(CMD):
    iid = 'IID_FW_Manual_%02d' % n
    if iid not in I.rows: I.clone('IID_アーカイヴβ', iid)
    I.sptr(iid, 0, 'MIID_FW_Manual_%02d' % n); I.sptr(iid, 2, 'MIID_H_FW_Manual'); I.strs(iid, N.index('付与スキル'), [s])
    MAN.append((iid, s))
I.save(P)
C = zstandard.ZstdCompressor(level=19)
for lang, pre, hlp in (('USen', 'Manual: ', 'Use to learn the authority art it describes.'), ('CNzh', '教本：', '使用后习得书中记载的指挥战技。')):
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    like = I.get('IID_アーカイヴβ', 0); likeh = I.get('IID_アーカイヴβ', 2)
    def put(lab, txt, lk):
        b = (txt + '\x00').encode()
        if lab in M.labels: M.texts[M.labels[lab]] = b
        else: M.add(lab, b, lk)
    put('MIID_H_FW_Manual', hlp, likeh)
    for n, s in enumerate(CMD): put('MIID_FW_Manual_%02d' % n, pre + names[s][lang], like)
    open(fn, 'wb').write(C.compress(M.encode()))
# --- shop lists
def rot(items, kind, d, frac=3):
    out = []
    for i, k in enumerate(items):
        if frac and (i + d) % frac == 0: continue
        st = 1 + (i * 3 + d * 5) % 5
        out.append(dict(item=k, price=price(k, kind), stock=st, restock=st))
    return out
SHOPS = {}
for d, day in enumerate(DAYS):
    SHOPS['FW_Esmeralda_' + day] = rot(FISH, 'fish', d)
    SHOPS['FW_Leda_' + day] = rot(LEAF, 'leaf', d, frac=0)
    SHOPS['FW_Talimun_' + day] = rot(CRATE, 'crate', d)
    SHOPS['FW_Credna_' + day] = rot(METAL, 'metal', d)
    SHOPS['FW_Majide_' + day] = rot(MEAT, 'meat', d)
    SHOPS['FW_Mu_' + day] = rot(PLANT, 'plant', d)
SHOPS['FW_Dietrich'] = [dict(item=k, price=price(k, 'echo'), stock=0, restock=0) for k in ECHO]
SHOPS['FW_Fabio'] = [dict(item=k, price=price(k, 'tome'), stock=1, restock=1) for k in TOME]
GUN = [('IID_サラマンダー', [('IID_太陽石', 2), ('IID_錬成石', 3)]), ('IID_サラマンダー＋５', [('IID_太陽石', 6), ('IID_戦魂石', 1), ('IID_オリハルコン', 1)]),
       ('IID_ツェルベロス', [('IID_アガルチウム', 2), ('IID_錬成石', 3)]), ('IID_ツェルベロス＋３', [('IID_アガルチウム', 3), ('IID_戦魂石', 1)])]
for g, ex in GUN:
    assert g in I.rows, g
    for m, c in ex: assert m in I.rows, m
SHOPS['FW_Anatolia'] = [dict(item=g, price=0, stock=0, restock=0, ex=ex) for g, ex in GUN]
SHOPS['FW_Tialla'] = [dict(item=iid, price=0, stock=1, restock=0, ex=[(BOOK[n % len(BOOK)], 1)]) for n, (iid, s) in enumerate(MAN)]
K = IsFile(open(P, 'rb').read()); Sc = Schema(K)
inst = [x for x in Sc.inst if x['name'] == '店'][0]; RS = 112
def desc():
    for t, (k, v) in K.ptr.items():
        if k == 's' and K.pstr(v) == '店' and (t + 32) in K.ptr and K.ptr[t + 32][0] == 'd' and (t - 8 + 0x12) < len(K.data):
            a = t - 8
            if (a + 40) in K.ptr: return a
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
for name, rows in SHOPS.items():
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
    for j, r in enumerate(rows):
        o = blob + RS * j; K.data[o:o + RS] = TB
        for rel, v in TP.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
        if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
        K.set_ptr(o + 40, ('s', r['item']))
        K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
        struct.pack_into('<H', K.data, o + 104, r['price']); K.data[o + 107] = r['stock']; K.data[o + 108] = r['restock']
    for j, r in enumerate(rows):
        if not r.get('ex'): continue
        ex = r['ex']; arr = K.append(bytes(16 * len(ex)))
        for q, (m, c) in enumerate(ex): K.set_ptr(arr + 16 * q, ('s', m))
        cn = K.append(bytes([c for m, c in ex]) + bytes(8))
        o = K.target(state()[2] + 48 * state()[1] + 0x20)[1] + RS * j
        struct.pack_into('<HH', K.data, o + 72, len(ex), 16); K.set_ptr(o + 80, ('d', arr))
        struct.pack_into('<HH', K.data, o + 88, len(ex), 1); K.set_ptr(o + 96, ('d', cn))
    a, cnt, first = state(); at = first + 48 * cnt
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1); made += 1
open(P, 'wb').write(K.encode())
json.dump({k: len(v) for k, v in SHOPS.items()}, open('/home/claude/p1rec/unit_shops.json', 'w'), ensure_ascii=False)
print('manual items', len(MAN), 'books', len(BOOK), 'shops made', made, 'rows', sum(len(v) for v in SHOPS.values()),
      dict(fish=len(FISH), meat=len(MEAT), plant=len(PLANT), leaf=len(LEAF), crate=len(CRATE), metal=len(METAL), tome=len(TOME), echo=len(ECHO)))
