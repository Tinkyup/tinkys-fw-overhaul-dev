"""Saves: add Eishet (Lv 50 The Eternal) and Yanjin (Lv 50 Druid) to the army, built from that save's Maria record
(all classes unlocked, masteries maxed), and append them to the Part 2 clear roster where the save has one.
usage: save_pair.py <file name in save_pair_mid>"""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/lord195'); sys.path.insert(0, '/home/claude/work160')
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/save143'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
import fefw_core as core
from num import num_at
from rl import route_lists
from sk import SK
from isfile import IsFile
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice; NOCHECK = []
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: NOCHECK.append(at); return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
I = SK(G + 'Item.bin'); ROW = {H(k): n for n, k in enumerate(I.rows) if k}; S = SK(G + 'Skill.bin')
K = IsFile(open(G + 'Growth.bin', 'rb').read()); lab = {n: l for l, n in K.labels}
def lid(L):
    h = lab[L]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    return [K.pstr(K.ptr[b + 72 * q + 40][1]) for q in range(c)]
GEN = set(lid('LID_汎用')); MARIA_L = lid('LID_マーナ'); MARIA = H('PID_マーナ')
UNITS = [dict(pid='PID_イシエト', job='JID_ジ・エターナル', lid=lid('LID_イシエト'), per=[88, 82, 70, 65, 54, 28, 69, 52, 54],
              arts=['SID_キラースパイク', 'SID_血風鉄火', 'SID_バトルラッシュ', 'SID_豪拳一撃'], abil=['SID_斧術の深奥', 'SID_黒魔術の深奥', 'SID_FW_引潮＋', 'SID_神命'],
              weapons=['IID_邪斧ヴェレルハイト', 'IID_邪斧ガンドギャ', 'IID_闇甲ガゼリア', 'IID_調合薬']),
         dict(pid='PID_ガンシン', job='JID_ジ・アヴァタール', lid=lid('LID_ガンシン'), per=[62, 34, 83, 65, 74, 46, 46, 69, 44],
              arts=['SID_封魔の矢', 'SID_魔法の矢', 'SID_スナイプ', 'SID_曲射'], abil=['SID_黒魔術の深奥', 'SID_弓術の深奥', 'SID_FW_不壊の核＋', 'SID_神命'],
              weapons=['IID_調合薬']),
         dict(pid='PID_ギルキルス', job='JID_ザ・キャバリアー', lid=lid('LID_ギルキルス'), per=[99, 73, 34, 69, 38, 64, 93, 35, 48],
              arts=['SID_FW_王命', 'SID_暴虐の号令', 'SID_葬騎の連撃', 'SID_血風鉄火'], abil=['SID_槍術の深奥', 'SID_斧術の深奥', 'SID_FW_血の代償＋', 'SID_幸運の大防御'],
              weapons=['IID_銀の槍＋３', 'IID_銀の斧＋３', 'IID_調合薬']),
         dict(pid='PID_レヒネル', job='JID_ザ・カラミティ', lid=lid('LID_レヒネル'), per=[69, 66, 38, 63, 77, 50, 70, 44, 52],
              arts=['SID_囲いの矢', 'SID_奇襲の矢', 'SID_離脱射撃', 'SID_落影の刃'], abil=['SID_弓術の深奥', 'SID_FW_弄び＋', 'SID_駆け抜け', 'SID_歩行再移動'],
              weapons=['IID_マーズの闇剣', 'IID_アガゼの弓', 'IID_ヘダグの闇弓', 'IID_調合薬']),
         dict(pid='PID_シンラ', job='JID_覚者', lid=lid('LID_シンラ'), per=[62, 46, 87, 74, 48, 51, 46, 75, 58],
              arts=['SID_パワーコンボ', 'SID_バトルラッシュ', 'SID_マジックブロー', 'SID_マジックカット'], abil=['SID_格闘術の深奥', 'SID_黒魔術の深奥', 'SID_FW_忿怒相＋', 'SID_すり抜け'],
              weapons=['IID_闇甲ガゼリア', 'IID_邪甲ガゼリア', 'IID_鬼面の闇髑髏', 'IID_調合薬']),
         dict(pid='PID_チルネシュ', job='JID_シャドーシーカー', lid=lid('LID_チルネシュ'), per=[64, 70, 25, 57, 39, 42, 60, 30, 63],
              arts=['SID_囲いの矢', 'SID_螺旋射ち', 'SID_空割り', 'SID_必閃の一撃'], abil=['SID_剣術の深奥', 'SID_弓術の深奥', 'SID_FW_殺角＋', 'SID_優位戦闘術'],
              weapons=['IID_銀の剣＋３', 'IID_銀の弓＋３', 'IID_調合薬']),
         dict(pid='PID_チェイエン', job='JID_マスターアーチ', lid=lid('LID_チェイエン'), per=[64, 62, 30, 69, 55, 45, 50, 35, 40],
              arts=['SID_警戒射撃', 'SID_封魔の矢', 'SID_ブレイクアロー', 'SID_精霊弓'], abil=['SID_弓術の深奥', 'SID_FW_兎跳＋', 'SID_優位戦闘術', 'SID_窮地の回避術'],
              weapons=['IID_銀の弓＋３', 'IID_調合薬']),
         dict(pid='PID_クレオブロス', job='JID_ドルイド', lid=lid('LID_クレオブロス'), per=[49, 45, 52, 57, 59, 35, 45, 50, 53],
              arts=['SID_魔刃', 'SID_ダークレイズ', 'SID_影詰め', 'SID_魔法指揮＋＋'], abil=['SID_黒魔術の深奥', 'SID_FW_叱責＋', 'SID_優位戦闘術', 'SID_魔防の呪縛'],
              weapons=['IID_銀の剣＋３', 'IID_調合薬']),
         dict(pid='PID_ミュソン', job='JID_踊り子', lid=lid('LID_ミュソン'), per=[64, 30, 60, 35, 44, 45, 35, 60, 6],
              arts=['SID_魔法の矢', 'SID_影眩みの矢', 'SID_曲射', 'SID_凪呼び'], abil=['SID_黒魔術の深奥', 'SID_FW_謎歩＋', 'SID_対魔法戦略＋', 'SID_すり抜け'],
              weapons=['IID_銀の弓＋３', 'IID_調合薬'])]
for c in UNITS:
    for x in c['arts'] + c['abil']: assert x in S.rows, x
    for x in c['weapons']: assert x in I.rows, x
    c['spells'] = [S.get(x, 124) for x in c['lid'] if x in S.rows and isinstance(S.get(x, 124), str) and S.get(x, 124) in I.rows and I.get(S.get(x, 124), 4) in (5, 6)]
def squad_at(q, st, end):
    for j in range(end - 11, st, -1):
        if q[j] == 4 and q[j + 1] == 0 and q[j + 2] == 5 and q[j + 3] <= 16:
            s = j + 4 + 8 * q[j + 3]
            if 7 <= end - s <= 10 and not any(q[s + 7:end]): return s
    return None
def clean(q, v):
    t = core.tail_at(q, v.start, v.end); q[t - 9] = 0
    s = squad_at(q, v.start, v.end)
    if s is not None: q[s:s + 7] = b'\x00\x00\x00\x00\x00\xff\xff'
path = sys.argv[1]; fn = os.path.basename(path)
raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
exec(open('/home/claude/p1rec/up_pre.py', encoding='utf8').read())
def find(pid):
    f = core.SaveFile(p); return f, next((x for x in f.units() if x.person == pid), None)
for c in UNITS:
    PID = H(c['pid']); f, me = find(PID); f, mr = find(MARIA)
    if me is not None: log.append((c['pid'], 'already present')); continue
    if mr is None: log.append((c['pid'], 'no Maria record to build from - not added')); continue
    tm = [x for x in core.unit_items(f, mr) if x.magic and x.extra]
    p = bytearray(core.copy_unit(f, mr, f)); f = core.SaveFile(p); u = f.units()[-1]
    struct.pack_into('<I', p, u.start + 10, PID); struct.pack_into('<I', p, u.start + 14, H(c['job']))
    used_ids = {bytes(p[x.start + 18:x.start + 26]) for x in f.units()[:-1]}
    base = struct.unpack('<Q', bytes(p[u.start + 18:u.start + 26]))[0]; rid = bytearray(p[u.start + 18:u.start + 26]); k = 1
    while bytes(rid) in used_ids:
        struct.pack_into('<Q', rid, 0, (base + 0x9E3779B1 * k) & 0xFFFFFFFFFFFFFFFF); k += 1
    p[u.start + 18:u.start + 26] = rid
    for i, per in enumerate(c['per']):
        tot = per * (LEVEL - 1); struct.pack_into('<h', p, u.start + 37 + 2 * i, tot // 100); p[u.start + 26 + i] = tot % 100
    p[u.start + 59] = LEVEL; struct.pack_into('<H', p, u.start + 60, 0)
    cl = list(core.SaveUnit.read(core.SaveFile(p), u.start).classes)
    if H(c['job']) not in {x[0] for x in cl}:
        f2 = core.SaveFile(p); u2 = core.SaveUnit.read(f2, u.start); p = bytearray(core.with_lists(f2, u2, u2.masteries, cl + [(H(c['job']), 254, 4)])); log.append('class entry added')
    f, u = find(PID)
    g = core.gear(f, u)
    if g and (g.legion or g.ride):
        p = bytearray(core.with_gear(f, u, g, None, None)); f, u = find(PID)
    a = num_at(p, u)
    if a is not None:
        used = {p[num_at(p, x)] for x in f.units() if x.person != PID and num_at(p, x) is not None}
        p[a] = next(i for i in range(1, 250) if i not in used)
    # skills
    f, u = find(PID); lists = [list(l) for l in u.skill_lists]
    mine = [H(x) for x in c['lid']]; drop = {H(x) for x in MARIA_L if x not in GEN and x not in c['lid']}
    learned = [x for x in lists[5] if x not in drop] + mine + [H(x) for x in c['arts'] + c['abil']]
    seen = set(); learned = [x for x in learned if not (x in seen or seen.add(x))]
    arts = [H(x) for x in c['arts']]; abil = [H(x) for x in c['abil']]
    for idx, new in ((6, learned), (1, arts), (4, arts), (2, abil)):
        f, u = find(PID); p = bytearray(core.with_skill_list(f, u, idx, new))
    # items
    f, u = find(PID); items = [core.Item(H(w)) for w in c['weapons']]
    for sp in c['spells']: items.append(core.Item(H(sp), b'', True))
    p = bytearray(core.with_items(f, u, items))
    f, u = find(PID)
    log.append((c['pid'], 'lvl', p[u.start + 59], 'class ok', u.klass == H(c['job']), 'gains', u.stats, 'items', len(core.unit_items(f, u)), 'spells', len(c['spells']), 'learned', len(learned)))
# clear roster
r = route_lists(p)
if r is not None:
    for c in UNITS:
        PID = H(c['pid']); f, T, i, ks, L = route_lists(p)
        slot = max(range(9), key=lambda j: len(L[j]))
        if L[slot] and PID not in {v.person for v in L[slot]}:
            fl, lu = find(PID)
            if lu is not None:
                sT = core.SaveTree.read(p); node = sT.node_at(lu.start); ro = L[slot]; at = ro[-1].end; cnt_at = T.nodes[ks[slot]].start + 5
                assert p[cnt_at] == len(ro), (p[cnt_at], len(ro))
                p = bytearray(T.splice(ks[slot], at, 0, sT.copy_object(node, at))); p[cnt_at] = len(ro) + 1
                f, T, i, ks, L = route_lists(p); v = next(x for x in L[slot] if x.person == PID); clean(p, v)
                log.append(('roster slot', slot, 'now', len(L[slot])))
RECLASS = {H('PID_クレオブロス'): ('JID_ドルイド', ['SID_FW_学頭', 'SID_FW_叱責＋']), H('PID_ミュソン'): ('JID_踊り子', ['SID_FW_詭弁', 'SID_FW_謎歩＋'])}
for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True):
    f = core.SaveFile(p); u = f.unit_at(st)
    if u.person not in RECLASS: continue
    job, add = RECLASS[u.person]
    if H(job) not in {x[0] for x in u.classes}: log.append(('no class entry', job, st))
    struct.pack_into('<I', p, st + 14, H(job))
    cur = list(core.skill_list(f, u, 6)); new = cur + [H(x) for x in add if H(x) not in cur]
    if new != cur: p = bytearray(core.with_skill_list(f, u, 6, new))
    log.append(('reclass', job, 'skills +', len(new) - len(cur)))
core.SaveTree.read(p); core.SaveFile(p).units()
exec(open('/home/claude/p1rec/c5_post.py', encoding='utf8').read())
open(path, 'wb').write(core.pack(raw, p))
print(fn, log, 'nocheck' if NOCHECK else '', flush=True)
