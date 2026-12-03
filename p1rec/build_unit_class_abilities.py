"""One UNIQUE class ability per unit. Each is a copy of an existing game skill (so it uses that skill's real effect:
conditions, trigger %, helper effect skills), turned into a class-type skill (種類 11), forced on that unit only, and
additionally gated by the unit's designated-class marker skill, so it is lost on reclass. Replaces the shared
SID_FW_cls_<class> abilities in Person 強制スキル. Spec: p1rec/ucls_spec.py"""
import sys, struct, zstandard, json, shutil, os
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/p1rec'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
from ucls_spec import SPEC, TUNE, ICON
from isfile import IsFile
from isschema import Schema
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
CLS = {'バトルマスター': ('Battlemaster', '战斗大师'), 'フォートレス': ('Castle Knight', '城塞骑士'), 'ドルイド': ('Druid', '德鲁伊'),
 'ホーリーランサー': ('Sentinel', '圣枪兵'), 'ボウナイト': ('Bow Knight', '弓骑士'), 'ドラゴンマスター': ('Bau Lord', '龙骑统领'),
 'シャドーシーカー': ('Shadow Seeker', '暗影追寻者'), '聖天翼兵': ('Celestial Trooper', '圣天翼兵'), 'グレートナイト': ('Great Knight', '重装骑士'),
 '踊り子': ('Dancer', '舞者'), 'オリハルディア': ('Orichaldia', '神铜骑士'), 'カラドリオス': ('Caladrius', '卡拉德里奥斯'), 'ソードマスター': ('Swordmaster', '剑圣'),
 'トリックスター': ('Trickster', '诡术师'), 'ワイズマン': ('Wiseman', '贤者'), 'ザ・トライデント': ('The Trident', '三叉戟'), 'バトルモンク': ('War Monk', '战斗僧'),
 'ジ・アプサラス': ('The Apsara', '飞天'), 'ジ・アヴァタール': ('The Avatar', '化身'), 'ジ・エターナル': ('The Eternal', '永恒者'), 'マスターアーチ': ('Bow Adept', '弓术大师'),
 'ウァテス': ('Ovate', '占卜祭司'), '鍛冶師': ('Blacksmith', '铁匠'), 'セーレ': ('Seere', '赛蕾'), '戦象兵': ('Elephant Rider', '战象兵'), 'ヴァルキュリウム': ('Valkyrium', '瓦尔基里'),
 'バイヴ・カハ': ('Badhbh Cath', '战鸦'), 'ハイエピタフ': ('High Savant', '高阶学者'), '覚者': ('Awakened', '觉者'), 'ザ・ブレイド': ('The Blade', '剑神'),
 '戦車兵': ('Charioteer', '战车兵'), 'シドー': ('Shido', '士道')}
for f in ('GameData/Skill.bin', 'GameData/Person.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = '/home/claude/p1rec/' + os.path.basename(f) + '.before_ucls.' + f.split('/')[1]
    if not os.path.exists(b): shutil.copy(G + f, b)
S = SK(G + 'GameData/Skill.bin'); P = SK(G + 'GameData/Person.bin')
# unit-specific learnsets, to make sure nobody gets a copy of a skill of their own
K = IsFile(open(G + 'GameData/Growth.bin', 'rb').read()); sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; GF = sc.types[inst['type']]['fields']
L = {}
for r in range(inst['count']):
    a = inst['rows'] + 48 * r; cnt = struct.unpack_from('<H', K.data, a + 0x12)[0]
    L[key(K, a)] = [cell(K, K.target(a + 0x20)[1] + 72 * i, GF[3]) for i in range(cnt)] if cnt else []
base = lambda s: s.rstrip('＋')
M = {l: msbtx.load(G + f'Msg/{l}/Skill.msbt.zst')[0] for l in ('USen', 'CNzh')}
rows = []
for name, (pid, tm, en, cn) in SPEC.items():
    src = 'SID_' + tm; assert src in S.rows, src
    forced = list(P.get(pid, 13) or [])
    old = [s for s in forced if s.startswith('SID_FW_cls_') or s.startswith('SID_FW_ucls_')]
    assert len(old) == 1, (name, old)
    own = set(forced)
    for lid in (P.get(pid, 12) or []):
        if lid != 'LID_汎用': own |= set(L.get(lid, []))
    assert not [s for s in own if s and base(s) == base(src)], (name, src)
    if old[0].startswith('SID_FW_cls_'):
        cj = old[0][len('SID_FW_cls_'):]; mk = S.get(old[0], 30)[0][0]
    else:
        cj = json.load(open('/home/claude/p1rec/ucls_built.json'))[pid][0]; mk = json.load(open('/home/claude/p1rec/ucls_built.json'))[pid][1]
    cen, ccn = CLS[cj]
    ident = P.get(pid, 1); sid = 'SID_FW_ucls_' + pid[4:]
    if sid not in S.rows: S.clone(src, sid)
    nl, hl = 'MSID_FW_UCls_' + ident, 'MSID_H_FW_UCls_' + ident
    S.sptr(sid, 0, nl); S.sptr(sid, 2, hl); S.K.ptr.pop(S.o(sid) + S.F[1][3], None)
    S.num(sid, 8, 11); S.num(sid, 12, 0); S.num(sid, 13, 0); S.num(sid, 15, 0); S.num(sid, 140, 12)
    if tm in TUNE:
        for j, v in TUNE[tm][0].items(): S.num(sid, j, v)
        S.strs(sid, 3, TUNE[tm][1])
    req = [list(x) for x in (S.get(src, 30) or [])]
    req = [x + ([mk] if mk not in x else []) for x in req] if req else [[mk]]
    S.nested(sid, 30, req)
    inv = [list(x) for x in (S.get(src, 31) or []) if not any(base(y) == base(src) for y in x)]
    S.nested(sid, 31, inv)
    S.sptr(sid, 154, ICON[name])
    P.strs(pid, 13, [sid if s == old[0] else s for s in forced])
    for lang, m in M.items():
        hsrc = S.get(src, 2); raw = bytes(m.texts[m.labels[hsrc]]).rstrip(b'\x00')
        an = 'an' if cen[0] in 'AEIO' else 'a'
        tail = ('\nOnly works as %s %s.' % (an, cen)) if lang == 'USen' else ('\n仅在职业为%s时生效。' % ccn)
        for lab, b, like in ((nl, ((en if lang == 'USen' else cn) + '\x00').encode(), 'MSID_FWMOD_NimbleAvoid'), (hl, raw + tail.encode() + b'\x00', hsrc)):
            if lab in m.labels: m.texts[m.labels[lab]] = b
            else: m.add(lab, b, like)
    rows.append((pid, name, cj, mk, src, sid, req, inv, S.get(sid, 119), S.get(sid, 120)))
S.save(G + 'GameData/Skill.bin'); P.save(G + 'GameData/Person.bin')
C = zstandard.ZstdCompressor(level=19)
for lang, m in M.items(): open(G + f'Msg/{lang}/Skill.msbt.zst', 'wb').write(C.compress(m.encode()))
json.dump({r[0]: [r[2], r[3], r[4], r[5]] for r in rows}, open('/home/claude/p1rec/ucls_built.json', 'w'), ensure_ascii=False)
for r in rows: print(r[1], r[4], '->', r[5], 'req', r[6], 'inv', r[7], 'co', r[8], 'eff', r[9])
print(len(rows))
