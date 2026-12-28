"""Owner 2026-12-28: "Add nomved as a recruitable unit. Renown 11. Create recruit switch for Lind and nomved same as other ones and group
then together. Make sure every area a recruitable character should have is covered (combat, hub life, etc)".
usage: nomved_data.py [romfs folder] [--backup folder]. Default: the out143 tree, backup p1rec/bak_nomved. A tree that already has the
playable Nomved is left alone. Texts are in nomved_text.py. The code part (the recruit switches also hold for the random free-roam
placement) is native12/recruit_gate.py. Modelled on Lind (lind_data.py) and Gladius (gladius_recruit.py).
- Skill 7 rows at the end of the table, in the order of the learning tiers; SID_[e]FW_zz_exclpad keeps the highest number.
- Person / Profile PID_ノムヴェデ: the game's own row filled in. Base stats and proficiencies the game gives him stay; growths are the
  game's +20 each (the game's 240 in total is far below every other recruit), caps 255 like the others.
- Growth LID_ノムヴェデ. Reliance: 91st 支援一覧 row, five 特殊支援 pairs, nine offers. The save stores the bonds by name (written at 0x8EBF60,
  read at 0x8EC180), so old saves need no change.
- Switches: Reward kinds 71 (Lind, 11章以降) and 72 (Nomved, 12章以降), right after Gladius's. The offer and the hub row check them.
- Hub_000: before the festival he keeps the game's rows in the temple; from then on one row with the offer and the monthly talks comes
  first. A person that is already placed is skipped in later rows, so the game's rows stay as they are."""
import sys, struct, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / p) for p in ('', 'gd', 'work72', 'work33', 'p1rec')]
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from bird_data import A
from command_state import ensure_state
from nomved_text import bird_answers, write_messages
PID, NM, RID, PR, LID = 'PID_ノムヴェデ', 'ノムヴェデ', 'RID_ノムヴェデ', 'PRF_ノムヴェデ', 'LID_ノムヴェデ'
LIND = 'PID_FW_リンド'
FEST = '進行_開始_ダグシオン大剣闘祭_開催'
PAD = 'SID_[e]FW_zz_exclpad'
CLS, BASE, PRE, LOW, HEAL, HEAL2, AURA = ('SID_FW_ucls_ノムヴェデ', 'SID_FW_静謐', 'SID_FW_P_静謐', 'SID_[e]FW_ucls_ノムヴェデ', 'SID_FW_慈悲',
                                          'SID_FW_慈悲＋', 'SID_FW_ucls_ノムヴェデ[h]')
JOB = 'SID_[e]FW_job_ジ・アヴァタール＋ワイズマン'
SWITCHES = {71: ('11章以降', LIND), 72: ('12章以降', PID)}
VAR = {pid: '因果報酬_状態_' + k for k, pid in SWITCHES.values()}
PAIRS = {'PID_ニネ': (70, 1), 'PID_オルヘル': (74, 5), 'PID_ディエゴ': (72, 5), 'PID_ロレッタ': (78, 5), 'PID_クレール': (68, 1)}

class Table:
    """rows of one section of a table file"""
    def __init__(s, path, name): s.path = path; s.f = IsFile(path.read_bytes()); s.name = name
    def info(s):
        sc = Schema(s.f); i, = [i for i in sc.inst if i['name'] == s.name]; return i, sc.types[i['type']]
    def rows(s): i, t = s.info(); return [i['rows'] + r * t['rs'] for r in range(i['count'])]
    def get(s, o, n): return cell(s.f, o, {x[0]: x for x in s.info()[1]['fields']}[n])
    def who(s, o): return s.f.target(o + 32)[1] if o + 32 in s.f.ptr else None
    def off(s, n): return {x[0]: x[3] for x in s.info()[1]['fields']}[n]
    def u16(s, o, v=None):
        if v is None: return struct.unpack_from('<H', s.f.data, o)[0]
        struct.pack_into('<H', s.f.data, o, v)
    def text(s, o, v): s.f.set_ptr(o, ('s', v))
    def strings(s, o, items):
        a = s.f.append(bytes(8 * len(items)))
        for j, v in enumerate(items): s.text(a + 8 * j, v)
        struct.pack_into('<HH', s.f.data, o, len(items), 8); s.f.set_ptr(o + 8, ('d', a))
    def insert(s, src, at=None, label=None):
        """copy of row number src before row number at (default: the end); returns its offset"""
        f = s.f; i, t = s.info(); b, rs, c = i['rows'], t['rs'], i['count']; at = c if at is None else at; assert 0 < at <= c
        assert [s.u16(b + r * rs + 16) for r in range(c)] == list(range(c)), s.name
        gid = max(s.u16(b + r * rs + 22) for r in range(c)) + 1; dst = b + rs * at; f.insert(dst, rs); a = b + rs * (src + (src >= at))
        f.data[dst:dst + rs] = f.data[a:a + rs]
        for x, v in [(x, v) for x, v in f.ptr.items() if a <= x < a + rs and x != a + 8]:
            f.ptr[dst + x - a] = v; f.slot_order.append(dst + x - a)
        if label: s.text(dst + 8, label); f.labels.append([dst, label]); f.labels.sort(key=lambda e: e[0])
        s.u16(dst + 22, gid); s.u16(i['at'] + (rs if i['at'] >= dst else 0) + 18, c + 1)
        for r in range(at, c + 1): s.u16(b + r * rs + 16, r)
        return dst
    def save(s): out = s.f.encode(); Schema(IsFile(out)); s.path.write_bytes(out)

def skills(stage):
    p = stage('GameData/Skill.bin'); s = SK(str(p))
    for new, src in ((CLS, 'SID_FW_ucls_ウルタンド'), (BASE, 'SID_FW_終祷'), (PRE, 'SID_FW_終祷'), (LOW, 'SID_FW_ucls_ミュソン'),
                     (HEAL, 'SID_治癒の心得'), (HEAL2, 'SID_治癒の心得'), (AURA, 'SID_FW_ucls_ミュソン[h]')): s.clone(src, new)
    number = lambda k: struct.unpack_from('<H', s.K.data, s.o(k) + 22)[0]
    top = number(AURA); struct.pack_into('<H', s.K.data, s.o(PAD) + 22, top + 1)
    assert [number(k) for k in (CLS, BASE, PRE, LOW, HEAL, HEAL2, AURA)] == list(range(top - 6, top + 1))
    def ident(k, name, icon, text=None): s.sptr(k, 0, 'MSID_FW_' + name); s.sptr(k, 2, 'MSID_H_FW_' + (text or name)); s.strs(k, 3, []); s.sptr(k, 154, icon)
    def nums(k, d):
        for j, v in d.items(): s.num(k, j, v)
    none = 'SID_個人スキル無効'
    ident(BASE, 'Stillness', 'IconSkill_SID_淑光'); ident(PRE, 'P_Stillness', 'IconRD_Tdde588')
    s.nested(BASE, 31, [[none], [PRE]]); s.nested(PRE, 31, [[none]])
    def pct(k, d):      # unit stats are % of the unit's own stat, like every other ability
        for j, n in d.items(): struct.pack_into('<f', s.K.data, s.o(k) + s.F[j][3], 1 + n / 100)
    nums(BASE, {8: 10, 12: 1, 15: 0, 19: 2, 22: 3, 23: 1012, 24: 4, 25: 1014, 26: 3, 27: 0, 28: 0, 29: 0, 37: 3071, 61: 0, 62: 15, 63: 0, 140: 12}); pct(BASE, {93: 10})
    nums(PRE, {8: 10, 12: 2, 15: 0, 19: 2, 22: 3, 23: 0, 24: 0, 25: 0, 26: 3, 27: 0, 28: 0, 29: 0, 37: 3071, 61: 0, 62: 25, 63: 0, 140: 12}); pct(PRE, {92: 10, 93: 20})
    for k, tier, first, hp, text in ((HEAL, 1, 200, 10, 'MercyRite'), (HEAL2, 2, 210, 20, 'MercyRitePlus')):
        ident(k, 'MercyRite', 'IconSkill_SID_信仰の賜物', text); nums(k, {8: 1, 12: tier, 15: first, 38: 10}); s.val(k, hp)      # effect 10: % of the healed ally's max HP (0x7ad3c0)
        s.nested(k, 31, [[HEAL2]] if tier == 1 else [])
    s.sptr(HEAL2, 1, 'MID_Plus')
    ident(CLS, 'UCls_Nom', 'IconRD_062'); s.nested(CLS, 30, [[JOB, 'SID_回復魔法']])
    ident(LOW, 'UCls_Nom', 'IconRD_062'); s.nested(LOW, 30, [[JOB]]); s.strs(LOW, 120, [AURA]); nums(LOW, {8: 0, 140: 32772})
    ident(AURA, 'UCls_Nom', 'IconRD_062')
    s.save(str(p)); return s

def learn(stage, s):
    T = Table(stage('GameData/Growth.bin'), '技能習得'); f = T.f; i, t = T.info(); assert t['rs'] == 72
    head = [i['rows'] + 48 * r for r in range(i['count'])]
    sub = lambda h: [f.target(h + 32)[1] + 72 * r for r in range(T.u16(h + 18))] if T.u16(h + 18) else []
    gid = 1 + max([T.u16(h + 22) for h in head] + [T.u16(x + 22) for h in head for x in sub(h)])
    def lessons(lid): return [(*f.data[x + 32:x + 35], f.target(x + 40)[1]) for x in sub(f.find_label(lid))]
    rows = [r for r in lessons('LID_ソフィア') if not r[0] and r[1] != 1] + [r for r in lessons('LID_ニネ') if not r[0] and r[1] == 1]
    rows = [(1, 0, 0, BASE), (20, 0, 0, HEAL), (35, 0, 0, HEAL2)] + sorted(rows, key=lambda r: r[1:3]) + [(100, 0, 0, PRE)]
    parent = f.find_label('LID_ソフィア'); sample = bytes(f.data[sub(parent)[0]:sub(parent)[0] + 72]); n = i['count']; end = i['rows'] + 48 * n
    f.insert(end, 48); f.data[end:end + 48] = f.data[parent:parent + 48]
    T.text(end + 8, LID); f.labels.append([end, LID]); f.labels.sort(key=lambda e: e[0]); struct.pack_into('<4H', f.data, end + 16, n, len(rows), 0, gid)
    b = f.append(bytes(72 * len(rows))); f.set_ptr(end + 32, ('d', b))
    for j, (lv, ty, rk, k) in enumerate(rows):
        assert k in s.rows, k
        o = b + 72 * j; f.data[o:o + 72] = sample; T.text(o + 8, LID); struct.pack_into('<4H', f.data, o + 16, j, 1, 1, gid + 1 + j)
        struct.pack_into('<BBB', f.data, o + 32, lv, ty, rk); T.text(o + 40, k); struct.pack_into('<HHI', f.data, o + 56, 0, 8, 0); struct.pack_into('<Q', f.data, o + 64, 0)
    T.u16(i['at'] + (48 if i['at'] >= end else 0) + 18, n + 1); T.save()

def person(stage, s):
    path = stage('GameData/Person.bin'); p = SK(str(path)); assert not [k for k in p.rows if k and p.get(k, 2) == 93]
    for j, v in {2: 93, 3: 39, 33: 1, 85: 2, 110: 5, 115: 9, 117: 3, 121: 5}.items(): p.num(PID, j, v)
    assert p.get(PID, 6) == 1
    for j in range(87, 96): p.num(PID, j, p.get(PID, j) + 20)
    for j in range(98, 107): p.num(PID, j, 255)
    p.sptr(PID, 7, 'JID_ビショップ'); p.sptr(PID, 20, RID); p.strs(PID, 11, ['IID_癒しの杖']); p.strs(PID, 12, ['LID_汎用', LID]); p.strs(PID, 14, [PAD])
    forced = p.get(PID, 13) + [CLS, LOW]; assert forced[:3] == ['SID_冥府値', 'SID_孤高の天冠', 'SID_血印持ち'] and all(k in s.rows for k in forced)
    p.strs(PID, 13, forced); p.save(str(path))
    path = stage('GameData/Profile.bin'); t = SK(str(path)); t.sptr(PR, 8, 'MID_ScoutInfo_Characteristic_Nom')
    for j, v in {19: 2, 20: 0, 31: 2, 34: 2, 33: 1, 44: 1}.items(): t.num(PR, j, v)
    for j, v in {40: ['IID_東方の最高級茶葉'], 42: ['飲み物', '本'], 43: ['酒']}.items(): t.strs(PR, j, v)
    t.save(str(path))

def reliance(stage):
    path = stage('GameData/Reliance.bin'); r = SK(str(path)); old = {k: [int(x, 16) for x in r.get(k, 0)] for k in r.rows}; n = len(old)
    assert all(len(v) == n for v in old.values()); r.clone('RID_FW_リンド', RID)
    friends = {'RID_' + k[4:] for k in PAIRS}; assert friends <= set(old)
    for k, v in [*old.items(), (RID, [0] * n)]:
        a = r.o(k) + r.F[0][3]; struct.pack_into('<HH', r.K.data, a, n + 1, 1)
        r.K.set_ptr(a + 8, ('d', r.K.append(bytes(v + [0 if k == RID else 3 if k in friends else 1]))))
    r.save(str(path))
    T = Table(path, '特殊支援'); assert T.info()[1]['rs'] == 88
    for other, (off, value) in PAIRS.items():
        own = [j for j, o in enumerate(T.rows()) if T.get(o, '対象１') == other]; at = own[-1] + 1 if own else len(T.rows())
        o = T.insert(at - 1, at); T.text(o + 32, other); T.text(o + 48, PID); T.f.data[o + 64:o + 83] = bytes(19); T.u16(o + off, value)
    T.name = 'スカウト'; ks = [key(T.f, o) for o in T.rows()]; first = ks.index('PID_グラディウス'); assert not any(ks[first + 1:first + 9])
    for j in range(9):
        o = T.insert(first + j, label=PID if not j else None); assert T.get(o, 'ルート') == j + 1 and T.get(o, '名声レベル') == 11
        T.strings(o + T.off('スカウト終了フラグ'), [VAR[PID]])
    o, = [o for o in T.rows() if key(T.f, o) == LIND]; assert T.get(o, 'ルート') == 9 and not T.get(o, 'スカウト終了フラグ')
    T.strings(o + T.off('スカウト終了フラグ'), [VAR[LIND]]); T.save()

def reward(stage):
    T = Table(stage('GameData/Reward.bin'), '因果報酬')
    for kind, (suffix, pid) in SWITCHES.items():
        ks = [key(T.f, o) for o in T.rows()]; assert suffix not in ks and kind not in [T.f.data[o + 0x38] for o in T.rows()]
        o = T.insert(ks.index('7章以降'), label=suffix); T.f.data[o + 0x38] = kind
        T.text(o + 0x20, 'MATID_Reward_FW_Recruit_%d' % kind); T.text(o + 0x30, 'MATID_H_Reward_FW_Recruit_%d' % kind)
    T.save()

def life(stage):
    T = Table(stage('GameData/FacilityScene.bin'), '施設_キャラ反応')
    j, = [j for j, o in enumerate(T.rows()) if T.who(o) == LIND]; T.text(T.insert(j, label='キャラ反応_' + NM) + 32, PID); T.save()
    T = Table(stage('GameData/Facility.bin'), '止まり木質問')
    j, = [j for j, o in enumerate(T.rows()) if T.who(o) == LIND]; o = T.insert(j, label='PCHQ_' + NM); T.text(o + 32, PID)
    for n, a in enumerate(bird_answers): T.text(o + T.off('正答%d' % (n + 1)), A[a])
    T.save()
    T = Table(stage('GameData/Ending.bin'), '後日談_表示順')
    j, = [j for j, o in enumerate(T.rows()) if T.get(o, '人物') == LIND]; T.text(T.insert(j, j + 1) + 32, PID); T.save()
    # whereabouts: anywhere in Dagsion (like Shenlo), no longer only the temple, so that the random placement may pick him
    T = Table(stage('GameData/Situation.bin'), '状況'); rows = T.rows(); j, = [j for j, o in enumerate(rows) if key(T.f, o) == PID]
    o = rows[j + 1]; assert key(T.f, o) is None and T.get(o, '配置位置') == 'A161'
    T.f.ptr.pop(o + T.off('配置位置')); struct.pack_into('<Q', T.f.data, o + T.off('配置位置'), 0); T.save()
    T = Table(stage('GameData/Variable.bin'), '変数'); fields = T.info()[1]['fields']; by = {T.get(o, fields[0][0]): o for o in T.rows()}
    o, g = by['ファストトラベル_' + NM], by['ファストトラベル_グラディウス']; assert not T.f.data[o + fields[5][3]]
    for j in (5, 6): a, n = fields[j][3], fields[j][2]; T.f.data[o + a:o + a + n] = T.f.data[g + a:g + a + n]
    assert fields[7][1] == 'string[,]'
    outer = T.f.append(bytes(16)); T.strings(outer, ['面識_' + NM]); a = o + fields[7][3]; struct.pack_into('<HH', T.f.data, a, 1, 16); T.f.set_ptr(a + 8, ('d', outer))
    T.save(); T.path.write_bytes(ensure_state(T.path.read_bytes(), [PID]))

def allow(stage):
    """メインスカウト許可: one more talk that may start the offer"""
    path = stage('GameData/Timeline_Com.bin'); f = IsFile(path.read_bytes()); rs = 216; u = lambda a: struct.unpack_from('<H', f.data, a)[0]
    def rows(h): return [f.target(h + 32)[1] + rs * q for q in range(u(h + 18))]
    name = lambda x: f.target(f.target(x + 48)[1])[1]
    h = f.find_label('メインスカウト許可'); own = rows(h); src, = [x for x in own if name(x) == 'グラディウス']; assert NM not in map(name, own)
    top = max(u(x + 22) for a, _ in f.labels if f.ptr.get(a + 32, ' ')[0] == 'd' and u(a + 18) and f.target(a + 32)[1] + rs * u(a + 18) <= len(f.data) for x in rows(a))
    block = f.append(bytes(rs * (len(own) + 1)))
    for j, x in enumerate(own + [src]):
        y = block + rs * j; f.data[y:y + rs] = f.data[x:x + rs]
        for z in range(0, rs, 8):
            if x + z in f.ptr: f.ptr[y + z] = f.ptr[x + z]; f.slot_order.append(y + z)
    struct.pack_into('<H', f.data, y + 16, len(own)); struct.pack_into('<H', f.data, y + 22, top + 1)
    a = f.append(bytes(8)); f.set_ptr(a, ('s', NM)); f.set_ptr(y + 48, ('d', a)); struct.pack_into('<H', f.data, h + 18, len(own) + 1); f.set_ptr(h + 32, ('d', block))
    out = f.encode(); IsFile(out); path.write_bytes(out)

def hub(stage):
    path = stage('GameData/HubDispos/Hub_000.bin'); src = (ROOT / 'p1rec/build_hub2.py').read_text().split('log=[]')[0]
    line, = [x for x in src.splitlines() if x.startswith("P='")]; ns = {}; exec(src.replace(line, 'P=%r' % str(path)), ns)
    F, (rs, slots) = ns['F'], ns['CH']; group = 'キャラ_A161_1部'
    game = ns['find_rows'](group, rs, PID); assert len(game) == 3; first = (game[0] - ns['grp'](group)[2]) // rs
    daily, = [o for o in game if ('曜日指定', ['月', '水', '木', '日']) in ns['get_scripts'](o, slots)]
    o = ns['append_row'](group, rs, daily)
    # slots 1-3 hold conditions, slots 4-6 what the row does
    ns['set_scripts'](o, slots, [('!フラグチェック', [VAR[PID]]), ('フラグチェック', [FEST]), ('自由行動', []), ('月会話', [])])
    lo, c, b = ns['grp'](group); keep = lambda r: (bytes(F.data[b + rs * r:b + rs * (r + 1)]), {x - b - rs * r: F.ptr[x] for x in F.ptr if b + rs * r <= x < b + rs * (r + 1)})
    rows = [keep(r) for r in range(c)]; order = [*range(first), c - 1, *range(first, c - 1)]
    for r in range(first, c):
        a = b + rs * r
        for x in [x for x in F.ptr if a <= x < a + rs]: F.ptr.pop(x)
        data, ptr = rows[order[r]]; own = bytes(F.data[a + 16:a + 18]) + bytes(F.data[a + 22:a + 24]); F.data[a:a + rs] = data; F.data[a + 16:a + 18] = own[:2]; F.data[a + 22:a + 24] = own[2:]
        for x, v in ptr.items():
            F.ptr[a + x] = v
            if a + x not in F.slot_order: F.slot_order.append(a + x)
    o, = ns['find_rows']('キャラ_A1_3部', rs, LIND); assert ns['get_scripts'](o, slots)[0] == ('フラグチェック', ['FW_周回'])
    ns['set_scripts'](o, slots, [('!フラグチェック', [VAR[LIND]]), ('フラグチェック', ['FW_周回']), ('自由行動', []), ('月会話', [])])
    out = F.encode(); Schema(IsFile(out)); path.write_bytes(out)

def build(romfs, backup):
    if SK(str(romfs / 'GameData/Person.bin')).get(PID, 2): print('Nomved is already playable in', romfs); return []
    changed = []
    def stage(rel):
        if rel not in changed:
            b = backup / rel; b.parent.mkdir(parents=True, exist_ok=True)
            if b.exists(): assert b.read_bytes() == (romfs / rel).read_bytes(), ('backup differs', rel)
            else: shutil.copyfile(romfs / rel, b)
            changed.append(rel)
        return romfs / rel
    s = skills(stage); learn(stage, s); person(stage, s); reliance(stage); reward(stage); life(stage); allow(stage); hub(stage); write_messages(stage)
    print(len(changed), 'files'); return changed

if __name__ == '__main__':
    args = sys.argv[1:]; backup = ROOT / 'p1rec/bak_nomved'
    if '--backup' in args: i = args.index('--backup'); backup = Path(args[i + 1]); del args[i:i + 2]
    build(Path(args[0]) if args else ROOT / 'out143/04007EF01F8AE000/Mods/romfs', backup)
