"""Gaps of the added recruits found by the recruit audit (owner, 2026-12-28: "fix everything except for the first one"; the first one is
the battle voice of Churness and Chiara). native12/unit_audit.py lists them, native12/NEW_UNIT_CHECKLIST.md says what a recruit needs.
usage: unit_gaps.py <romfs of the mod> <1.2 romfs> [update or base romfs ...] . Runs once per tree, after waiting_lines.py.

- GmapEvent 待機会話: a child row for every Gmap_Wait text of UNITS that no row named. Chances and conditions as the game's own lines use
  them; Troy, Centurio and Tahonia had chance 0 on every line. Jurah, Smyrnos and Anna have their row in GmapEvent_P2.bin, which
  replaces the main one, so their lines go there.
- Variable: ファストトラベル_ rows of Fortuna and Solel with unused numbers inside section 限定 (see lyrah_ft_var.py).
- Profile: a year for each career line (unknown but the last), birthdays, heights, and the seniors nearly every unit has.
- Reliance 特殊支援: 21 pairs, so that everybody has at least five, one bonus each like the game's. 支援一覧 2 for them.
- Tutorial_P2 TIPS: the loading-screen tip of the personal ability once the unit has joined, like the game's for Jurah.
- Skill: the icon on the hidden class ability row of Baozi, Dyan and Orpheus.
Texts: unit_gaps_text.py. Voice files, cues and index: unit_gaps_voice.py."""
import re, shutil, struct, sys
from pathlib import Path
from nomved_data import Table, SK, key
import msbtx
import waiting_lines
import unit_gaps_text, unit_gaps_voice
UNITS = unit_gaps_text.UNITS
CONDITION = {'Condition01': (0, 50, 4), 'Condition02': (0, 20, 32), 'Condition03': (0, 50, 8), 'Condition04': (20, 0, 0), 'Condition05': (0, 50, 2),
             'Condition06': (0, 100, 128), 'Condition07': (0, 20, 256), 'Condition08': (0, 100, 64)}
HEAT = {'Mys', 'Shi'}      # they speak of heat, not sand: 0x14, as the game's lines about heat
TRAVEL = {'フォトナ': ('アナトリア', 1280), 'ソレル': ('ハルヴィン', 1311)}
PLAYED, PART3 = 1449, 1454
CAREER = {'Ish': PLAYED, 'Sol': PLAYED, 'Shi': PLAYED, 'Hyo': PLAYED, 'Gan': PLAYED, 'Gil': PLAYED, 'Day': PLAYED, 'Lec': PLAYED, 'Orp': PLAYED, 'Lyr': PART3, 'Lin': PART3}
BIRTH = {'Sol': (7, 1, None), 'Lyr': (11, 13, 170), 'Lin': (2, 26, 186)}
HERO = ['イシュマール', 'イシュマール（第三部）', 'イシュマール（第二部）', 'イシュマール（女性）', 'イシュマール（第三部・女性）', 'イシュマール（第二部・女性）']
GODS = ['ジュラ', 'マーズ', 'スミルノス', 'クレール', 'クレール（仮面で顔を隠した姿）', 'カーラ', 'アウロラ']
SENIOR = 'Mna Shi Hyo Gan Gil Day Lec Orp Lin'.split()
STAT = '物攻 魔攻 物防 魔防 命中 回避 必殺 必避 攻速'.split()
PAIRS = [('Jun', 'Mar', '物攻', 1), ('Jun', 'Smi', '魔攻', 1), ('Jun', 'Cla', '魔防', 1), ('Mar', 'Smi', '命中', 5), ('Mar', 'Car', '必殺', 5), ('Smi', 'Car', '必避', 5), ('Cla', 'Car', '回避', 5),
         ('Ann', 'Day', '必避', 5), ('Ann', 'Cir', '必殺', 5), ('Ann', 'Lec', '回避', 5), ('Ann', 'Cle', '魔攻', 1), ('Gra', 'Orp', '魔防', 1), ('Gra', 'Che', '命中', 5), ('Gra', 'Mys', '物防', 1),
         ('Gra', 'Hyo', '必殺', 5), ('Tah', 'Nat', '物防', 1), ('Tah', 'Hri', '攻速', 1), ('Tah', 'Gil', '必避', 5), ('Cir', 'Day', '回避', 5), ('Che', 'Hri', '命中', 5), ('Orp', 'Kou', '回避', 5)]
TIPS = {'Fot': 'SID_特別な踊り（個人）', 'Ish': 'SID_FW_献潮', 'Mna': 'SID_FW_冥護の歌（マーナ）', 'Sol': 'SID_FW_神力の覚醒_習得', 'Mar': 'SID_戦神の眼', 'Cla': 'SID_障壁（クレドナ）',
        'Car': 'SID_FW_守りの歌', 'Cle': 'SID_FW_学頭', 'Mys': 'SID_FW_詭弁', 'Gra': 'SID_覇気', 'Cas': 'SID_暴風', 'Lon': 'SID_気の熟知', 'Cir': 'SID_兄妹の連携', 'Che': 'SID_妹兄の連携',
        'Shi': 'SID_FW_鉄経', 'Hyo': 'SID_FW_巧舌', 'Gan': 'SID_FW_炉心', 'Gil': 'SID_FW_王命', 'Day': 'SID_FW_万全', 'Lec': 'SID_FW_放犬', 'Orp': 'SID_FW_久候', 'Lyr': 'SID_無明の天冠',
        'Lin': 'SID_FW_帰還の刃', 'Nom': 'SID_FW_静謐'}      # an ability of level 1
ICONS = 'ヒョウシ ダヤン オルフェウス'.split()

def people(romfs):
    """{voice code: PID} of the recruits"""
    p = SK(str(romfs / 'GameData/Person.bin')); out = {}
    for k in p.rows:
        if k and k.startswith('PID_') and p.get(k, 2) and p.get(k, 1) in {*UNITS, 'Nom'}: assert p.get(k, 1) not in out, k; out[p.get(k, 1)] = k
    assert out.keys() == {*UNITS, 'Nom'}, {*UNITS, 'Nom'} - out.keys(); return p, out

def waiting(main, over, texts):
    have = {str(path): dict(waiting_lines.read(path)) for path in (main, over)}; linked = {t for d in have.values() for v in d.values() for t, *_ in v}; new = {}
    for label in sorted(texts):
        c = re.fullmatch(r'MID_Gmap_(?:Fix_(\w+)|(Banquet))_(...)_m\d\d_001', label)
        if not c or c[3] not in UNITS or label in linked: continue
        kind = c[1] or c[2]; v = {'Normal': waiting_lines.PLAIN, 'Banquet': (0, 0, 0)}.get(kind) or CONDITION[kind]
        if kind == 'Condition01' and c[3] in HEAT: v = (0, 50, 0x14)
        new.setdefault(c[3], []).append((label, *v))
    for path in (main, over):
        own = have[str(path)]; want = {c: (own.get(c, []), new[c]) for c in new if (c in have[str(over)]) == (path == over)}
        if path == main:
            for c in ('Tro', 'Cen', 'Tah'): want[c] = ([(t, *(waiting_lines.PLAIN if '_Normal_' in t else v)) for t, *v in own[c]], new.get(c, []))
        put_rows(path, {c: a + b for c, (a, b) in want.items()})
    return sum(map(len, new.values()))

def put_rows(path, rows):
    """rows {code: [(text, chance, priority, condition)]}: replaces the lines of a code or adds its row at the end of the section"""
    before = waiting_lines.read(path); T = Table(path, '待機会話'); f = T.f; i, _ = T.info(); n = i['count']; old = [c for c, _ in before]
    add = [c for c in rows if c not in old]; end = i['rows'] + 48 * n; model = bytes(f.data[i['rows']:i['rows'] + 48])
    k = next(o for o in T.rows() if T.u16(o + 18)); child = bytes(f.data[f.target(k + 32)[1]:f.target(k + 32)[1] + 48])
    if add: f.insert(end, 48 * len(add))
    at = i['at'] + (48 * len(add) if add and i['at'] >= end else 0)
    for j, code in enumerate(add):
        o = end + 48 * j; f.data[o:o + 48] = model; T.text(o + 8, code); f.labels.append([o, code]); T.u16(o + 16, n + j)
    f.labels.sort(key=lambda e: e[0]); T.u16(at + 18, n + len(add)); now = {**dict(before), **rows}; gid = T.u16(i['rows'] + 22)
    for r in range(n + len(add)):      # the numbers run through the section: parent, its lines, next parent
        o = i['rows'] + 48 * r; code = f.target(o + 8)[1]; lines = now[code]
        if code in rows:
            b = f.append(bytes(48 * len(lines))); f.set_ptr(o + 32, ('d', b)); struct.pack_into('<HH', f.data, o + 18, len(lines), 0)
            for c, (text, *v) in enumerate(lines):
                q = b + 48 * c; f.data[q:q + 48] = child; T.text(q + 8, code); struct.pack_into('<3H', f.data, q + 16, c, 1, 1)
                T.text(q + 32, text); struct.pack_into('<BBH', f.data, q + 40, *v)
        T.u16(o + 22, gid); b = f.target(o + 32)[1] if lines else 0
        for c in range(len(lines)): T.u16(b + 48 * c + 22, gid + 1 + c)
        gid += 1 + len(lines)
    T.save(); assert waiting_lines.read(path) == [(c, now[c]) for c in old + add]

def travel(path):
    T = Table(path, '変数'); F = T.info()[1]['fields']; names = [T.get(o, F[0][0]) for o in T.rows()]
    for n, (after, number) in TRAVEL.items():
        names = [T.get(o, F[0][0]) for o in T.rows()]; at = names.index('ファストトラベル_' + after) + 1; assert 'ファストトラベル_' + n not in names
        labels = [e[:] for e in T.f.labels]; o = T.insert(names.index('ファストトラベル_グラディウス'), at); assert len(labels) == len(T.f.labels)
        T.text(o + F[0][3], 'ファストトラベル_' + n); outer = T.f.append(bytes(16)); T.strings(outer, ['面識_' + n])
        a = o + F[7][3]; assert F[7][1] == 'string[,]'; struct.pack_into('<HH', T.f.data, a, 1, 16); T.f.set_ptr(a + 8, ('d', outer)); T.u16(o + 22, number)
    nums = [T.u16(o + 22) for o in T.rows()]; assert nums == sorted(set(nums)); T.save()

def profile(path, p, pid):
    s = SK(str(path)); f = s.K
    for c in CAREER.keys() | set(SENIOR) | BIRTH.keys():
        k = p.get(pid[c], 21); o = s.o(k)
        if c in CAREER:
            n = len(s.get(k, 11)); assert n == 5 and len(s.get(k, 10)) < 2; a = o + s.F[10][3]
            struct.pack_into('<HH', f.data, a, n, 2); f.set_ptr(a + 8, ('d', f.append(struct.pack('<%dh' % n, *[-1] * (n - 1), CAREER[c]) + bytes(-2 * n % 8))))
        if c in BIRTH:
            m, d, cm = BIRTH[c]; assert not s.get(k, 3); s.num(k, 3, m); s.num(k, 4, d)
            if cm: assert not s.get(k, 5); s.num(k, 5, cm)
        if c in SENIOR: assert not s.get(k, 45); s.strs(k, 45, ['PRF_' + x for x in HERO + GODS])
    assert s.get(p.get(pid['Mys'], 21), 45) == ['PRF_' + x for x in HERO] and s.get('PRF_ペペ', 45) == ['PRF_' + x for x in GODS]; s.save(str(path))

def bonds(path, p, pid):
    r = SK(str(path)); ks = list(r.rows); T = Table(path, '特殊支援')
    order = {p.get(v, 20): ks.index(p.get(v, 20)) for v in pid.values()}
    for a, b, stat, v in PAIRS:
        a, b = sorted((pid[a], pid[b]), key=lambda x: order[p.get(x, 20)]); rows = T.rows()
        assert not any({a, b} == {T.get(o, '対象１'), T.get(o, '対象２')} for o in rows)
        own = [j for j, o in enumerate(rows) if T.get(o, '対象１') == a]; at = own[-1] + 1 if own else len(rows)
        o = T.insert(at - 1, at); T.text(o + 32, a); T.text(o + 48, b); T.f.data[o + 64:o + 83] = bytes(19); T.u16(o + 64 + 2 * STAT.index(stat), v)
    T.save(); r = SK(str(path))
    for a, b, *_ in PAIRS:
        i, j = sorted((order[p.get(pid[a], 20)], order[p.get(pid[b], 20)])); o = r.K.target(r.o(ks[i]) + r.F[0][3] + 8)[1] + j
        assert r.K.data[o] == 1, (a, b, r.K.data[o]); r.K.data[o] = 2
    r.save(str(path))

def tips(path, pid, skill, labels):
    T = Table(path, 'TIPS')
    src, = [j for j, o in enumerate(T.rows()) if key(T.f, o) == 'TIPS_女神の結界']; have = {key(T.f, o) for o in T.rows()}
    for c, k in TIPS.items():
        assert skill.get(k, 0) in labels and skill.get(k, 2) in labels, k
        label = 'TIPS_' + k[4:]; assert label not in have; have.add(label); o = T.insert(src, label=label)
        T.text(o + T.off('種類に応じたパラメータ1'), k); T.text(o + T.off('種類に応じたパラメータ2'), pid[c]); T.text(o + T.off('条件1パラメータ'), '加入_' + pid[c][4:])
        assert T.get(o, '種類') == 2 and T.get(o, '条件1種類') == 1 and not T.get(o, '条件2種類')
    T.save()

def icons(path):
    s = SK(str(path))
    for n in ICONS: k = 'SID_[e]FW_ucls_' + n; assert not s.get(k, 154); s.sptr(k, 154, s.get('SID_FW_ucls_' + n, 154))
    s.save(str(path))

def build(romfs, native, games):
    """changes the tree, returns the relative paths of the changed and new files"""
    new = []
    def stage(rel):
        q = romfs / rel
        if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(next(r / rel for r in (native, *games) if (r / rel).exists()), q)
        if rel not in new: new.append(rel)
        return q
    p, pid = people(romfs)
    assert not any(k in open(romfs / 'GameData/Variable.bin', 'rb').read().decode('utf-8', 'replace') for k in ['ファストトラベル_フォトナ'])
    names = next(r for r in (romfs, native, *games) if (r / 'Msg/CNzh/Person.msbt.zst').exists()); m, _ = msbtx.load(str(names / 'Msg/CNzh/Person.msbt.zst'))
    unit_gaps_text.write(romfs, stage, {k: m.texts[j].decode().strip('\0') for k, j in m.labels.items()})
    m, _ = msbtx.load(str(romfs / 'Msg/USen/Gmap_Wait.msbt.zst')); texts = [k for k, j in m.labels.items() if m.texts[j].strip(b'\0')]
    print(waiting(stage('GameData/GmapEvent.bin'), stage('GameData/GmapEvent_P2.bin'), texts), 'waiting lines linked')
    travel(stage('GameData/Variable.bin')); profile(stage('GameData/Profile.bin'), p, pid); bonds(stage('GameData/Reliance.bin'), p, pid)
    m, _ = msbtx.load(str(romfs / 'Msg/USen/Skill.msbt.zst')); tips(stage('GameData/Tutorial_P2.bin'), pid, SK(str(romfs / 'GameData/Skill.bin')), m.labels); icons(stage('GameData/Skill.bin'))
    new += unit_gaps_voice.write(romfs, [native, *games]); return new

if __name__ == '__main__':
    done = build(*map(Path, sys.argv[1:3]), [Path(a) for a in sys.argv[3:]]); print(len(done), 'files')
