"""Enemy AI pass 4 (owner, 2026-12-22: "check enemy behavior. i hardly ever notice any enemy using any combat art" / "give more enemies
potions and make them drink when hp is in range for healing" / "give captain units generic battalions that fit them too so they can use
gambits"). Original Difficulty keeps the base game's AI, items and battalions: 131072 builds revert ai_changes4.json in make_nodiff.py, a
native 1.2 stage only passes GameData/Dispos (never DispoN).
What the game does (131072 code, main.mem):
- Arts: command 70 (0x12C7000) runs only with an argument >= 0; an empty 攻撃引数 parses to -1 (0x120A6FC) and the command gives up. Pass 1
  (ai_arts.py) left it empty on 77 rows, so those never used their art / gambit. Argument n > 0: n + 1 phases until the next one (unit +0x7DB
  arts, +0x7DC gambits, counted down once a phase at 0x6E1748), so 1 = every other turn, the base game's usual value.
- The art must be in the unit's command list (0x856AA0): Person 強制戦技, the class, what is equipped, the weapon's own art. Common enemies
  have none of these (LID_汎用 teaches passives only).
- Gambits: 0x856F04 lists the battalion's gambit only for a class with 配備 1 (on foot) and a command rank >= the battalion's 指揮. The rank is
  raised to that requirement when the unit is made (0x6D3C64). Mounted classes never get a gambit, so mounted captains get no battalion.
- Potions: command 51 opens every AI_AT_ sequence; it needs AIフラグ 4 and HP% < 回復率B (0x1215050), 50 on nearly every row.
- A row with at least one item replaces the person's own items (0x6D7C98), so rows without items are never given one.
What this pass writes:
A. Person 強制戦技: enemies (story, side and world-map forces) that use physical weapons and have no art: one per weapon type, captains two.
   Persons that already have one, or whose base-game rows already try arts, are left alone.
B. Dispos 攻撃 AI_AT_Attack -> AI_AT_ArtsAttack, AI_AT_GambitAttack -> ...ToArtsAttackEach for those units, argument 1; the empty
   arguments of pass 1 -> 1. Encounter maps (Tr*) too: their rows give the AI to whichever unit is fielded. Targeted AI is left alone.
   The tutorial maps SC00_00-03 and the first two maps of each Part 1 route keep their AI (captains excepted on the latter).
C. Healing items: every third regular human enemy on story / side maps with a free slot, not dropped. Vulnerary, Part 3 _08+ Concoction.
   Every enemy carrying one: AIフラグ 4 and 回復率B at least 65 (Vulnerary), 55 (Concoction), 50 (Elixir).
D. Captains on foot (SID_将星 / SID_大将星 / SID_撃破対象) without a battalion: a generic one by weapon and chapter, and an AI that uses it.
   Not on the 1-on-1 duel maps (DB), scripted AI, monsters and gods.
Usage: enemy_ai_pass4.py [romfs] [--backup dir] [--vanilla GameData] [--log file] [--report file.md] [--dry]
Defaults: the 131072 source tree, bak_enemyai4/, gd/x/GameData, ai_changes4.json. In place, idempotent (a re-run starts from the backup)."""
import sys, glob, os, struct, json, shutil, collections, re
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from isfile import IsFile
from isschema import Schema
from dump import cell
from sk import SK

av = sys.argv[1:]
def opt(name, default):
    if name in av:
        i = av.index(name); v = av[i + 1]; del av[i:i + 2]; return v
    return default
DRY = '--dry' in av
if DRY: av.remove('--dry')
B = os.path.join(opt('--backup', '/home/claude/p1rec/bak_enemyai4'), '')
V = os.path.join(opt('--vanilla', '/home/claude/gd/x/GameData'), '')
LOG = opt('--log', '/home/claude/p1rec/ai_changes4.json'); REPORT = opt('--report', None)
G = os.path.join(av[0] if av else '/home/claude/out143/04007EF01F8AE000/Mods/romfs', 'GameData', ''); M = G + 'Dispos/'

# art choices: [Part 1 _02-07 / weak forces, Part 1 _08+ / Part 2 / side, Part 3]; regular enemies take one of the two, captains the third too
ARTS = {0: [('剛撃', '霞切り', '両断'), ('両断', '疾風の一撃', '双刃'), ('大剛撃', '踏み込み烈風', '双刃')],
        1: [('旋風槍', '流風槍', '烈風槍'), ('烈風槍', '守護突槍', '聖突槍'), ('テンペスト', '大一番槍', '翔閃槍')],
        2: [('スパイク', 'ハーフスパイク', 'スマッシュ'), ('スマッシュ', 'ライオット', 'ダブルアタック'), ('パワースパイク', 'ガードスパイク', '三段スパイク')],
        3: [('曲射', '警戒射撃', '急所撃ち'), ('囲いの矢', '急所撃ち', '螺旋射ち'), ('大強弓', '螺旋射ち', '流麗双射')],
        4: [('豪拳一撃', '用心一撃', '活殺一撃'), ('活殺一撃', 'ビートアップ', 'バトルラッシュ'), ('精魂一撃', 'バトルラッシュ', '剃刀鉄拳')]}
WSKILL = ['SID_剣', 'SID_槍', 'SID_斧', 'SID_弓', 'SID_格闘']
# battalions the base game gives its own enemies, by first weapon type (0 sword .. 4 gauntlets, 5 black magic) and chapter
LEGION = {0: ('LID_ダグザ戦士隊', 'LID_ダグザ突撃兵団', 'LID_乱闘兵団'), 1: ('LID_ダグザ槍兵隊', 'LID_ダグザ突撃兵団', 'LID_乱闘兵団'),
          2: ('LID_ダグザ戦士隊', 'LID_ダグザ突撃兵団', 'LID_乱闘兵団'), 3: ('LID_ダグザ弓兵隊', 'LID_ダグザ弓兵隊', 'LID_ダグザ突撃兵団'),
          4: ('LID_ダグザ戦士隊', 'LID_ダグザ突撃兵団', 'LID_乱闘兵団'), 5: ('LID_炎魔法兵団', 'LID_氷魔法兵団', 'LID_雷魔法兵団')}
HEAL = {'IID_傷薬': 65, 'IID_調合薬': 55, 'IID_特効薬': 50}
RANKS = {'SID_将星', 'SID_大将星', 'SID_撃破対象'}
GODS = {'JID_ジ・エターナル'}                                        # Dagda / Beltran's class: unique scripted bosses; Lyra by name below
SKIPF = ('GraphicCheck', 'Dummy', 'M000', 'M001', 'T001')
ITEMS = ['アイテム' + c for c in '１２３４５']
NEEDARG = {'AI_AT_ArtsAttack', 'AI_AT_GambitAttack', 'AI_AT_GambitAttackToArtsAttack', 'AI_AT_GambitAttackToArtsAttackEach', 'AI_AT_GambitAttackHeal'}
TOARTS = {'AI_AT_Attack': 'AI_AT_ArtsAttack', 'AI_AT_GambitAttack': 'AI_AT_GambitAttackToArtsAttackEach'}
TOGAMBIT = {'AI_AT_Attack', 'AI_AT_ArtsAttack'}

def tier(fn):
    m = re.match(r'SC(\d\d|XX)_(\d\d)', fn)
    if m and m[1] in ('11', '12', '13', '14'): return 0 if int(m[2]) <= 7 else 1
    return 2 if m and m[1] == '00' and int(m[2]) >= 7 else 1
def early(fn):                                                       # 2: tutorial, 1: first two maps of a route, 0: the rest
    if re.match(r'SC00_0[0-3]', fn): return 2
    return 1 if re.match(r'SC1\d_0[01]', fn) else 0

os.makedirs(B, exist_ok=True)
NEWF = B + '_new.json'; newf = set(json.load(open(NEWF))) if os.path.exists(NEWF) else set()
def original(fn):                                                    # path of the file as it was before this pass
    if fn in newf: return V + 'Dispos/' + fn
    if os.path.exists(B + fn): return B + fn
    return M + fn if os.path.exists(M + fn) else V + 'Dispos/' + fn
PB = B + 'Person.bin'; P = SK(PB if os.path.exists(PB) else G + 'Person.bin')
def table(n): return (G if os.path.exists(G + n) else V) + n             # not every table is in the pack
I, J, S, L = (SK(table(n + '.bin')) for n in ('Item', 'Job', 'Skill', 'Legion'))
PF = {n: i for i, n in reversed(list(enumerate(f[0] for f in P.F)))}
JF, IF, SF, LF = ({n: i for i, n in reversed(list(enumerate(f[0] for f in T.F)))} for T in (J, I, S, L))
for w, tiers in ARTS.items():                                        # every art exists, is an art and takes this weapon type alone
    for t in tiers:
        for a in t: assert S.get('SID_' + a, SF['種類']) == 2 and S.get('SID_' + a, SF['必要スキル']) == [[WSKILL[w]]], a
for t in LEGION.values():
    for l in t: assert S.get(L.get(l, LF['計略']), SF['種類']) == 5, l

def person(pid, f): return P.get(pid, PF[f]) if pid in P.rows else None
def job(pid): return person(pid, '兵種')
def human(pid): return job(pid) in J.rows and J.get(job(pid), JF['配備']) != 0
def captain(pid): return bool(RANKS & set(person(pid, '強制スキル') or []))
def wtypes(items): return [I.get(i, IF['種類']) for i in items if i in I.rows and I.get(i, IF['用途']) == 1]

class Dispos:
    def __init__(s, path):
        s.K = IsFile(open(path, 'rb').read()); sc = Schema(s.K); t = sc.types[sc.inst[0]['type']]
        s.F = {f[0]: f for f in t['fields']}; s.rs = t['rs']
    def rows(s):
        if 'AIフラグ' not in s.F: return
        for lo, nm in s.K.labels:
            nm = nm if isinstance(nm, str) else s.K.pstr(nm)
            try: c = struct.unpack_from('<H', s.K.data, lo + 0x12)[0]; slot = s.K.target(lo + 0x20)
            except Exception: continue
            if not slot or slot[0] != 'd' or nm == '配置': continue
            for k in range(c):
                if cell(s.K, slot[1] + s.rs * k, s.F['軍']) == 1: yield nm, k, slot[1] + s.rs * k
    def get(s, o, f): return cell(s.K, o, s.F[f])
    def set(s, o, f, v):
        a = o + s.F[f][3]
        if isinstance(v, str): s.K.set_ptr(a, ('s', v))
        else: struct.pack_into({'u8': '<B', 's8': '<b', 'u32': '<I', 'b32': '<I', 's32': '<i'}[s.F[f][1]], s.K.data, a, v)

files = sorted({os.path.basename(f) for d in (V + 'Dispos/', M) for f in glob.glob(d + '*.bin')} - {''})
files = [f for f in files if '_Display' not in f and not f.startswith(SKIPF)]
D = {f: Dispos(original(f)) for f in files}

# A. who gets an art
use = collections.defaultdict(list); lowest = {}; basearts = set()
for fn in files:
    for nm, k, o in D[fn].rows():
        g = lambda f: D[fn].get(o, f); pid = g('個人')
        if fn.startswith('Tr') or pid not in P.rows or nm.startswith('Event') or early(fn) == 2: continue
        use[pid] += [w for w in dict.fromkeys(wtypes(g(i) for i in ITEMS)) if w not in use[pid]]
        lowest[pid] = min(lowest.get(pid, 9), tier(fn))
    p = V + 'Dispos/' + fn
    if os.path.exists(p):
        d = Dispos(p); basearts |= {d.get(o, '個人') for _, _, o in d.rows() if 'Arts' in (d.get(o, '攻撃') or '')}
# world-map forces: weapon types from the growth list (rows 4-7 = weapon slots), chapter from its name
K = IsFile(open(table('Growth.bin'), 'rb').read()); sc = Schema(K); t = sc.types[[x for x in sc.inst if x['name'] == '成長リスト'][0]['type']]; GL = {}
for lo, nm in K.labels:
    nm = nm if isinstance(nm, str) else K.pstr(nm)
    if not nm.startswith('GLID'): continue
    c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; a = K.target(lo + 0x20)[1]; rows = [[cell(K, a + t['rs'] * k, f) for f in t['fields']] for k in range(c)]
    GL[nm] = (['IID_' + x for r in rows if r[0] in (4, 5, 6, 7) for x in r[1:] if x], ['JID_' + x for r in rows if r[0] == 0 for x in r[1:] if x])   # names there have no prefix
K = IsFile(open(table('Gmap.bin'), 'rb').read()); sc = Schema(K); force = set()
for name, fs in (('勢力', ('メンバー', 'メンバー_ショートバトル')), ('増員', None)):
    i = [x for x in sc.inst if x['name'] == name][0]; t = sc.types[i['type']]; F = {f[0]: f for f in t['fields']}
    for r in range(i['count']):
        o = i['rows'] + t['rs'] * r
        for f in ([F[x] for x in fs] if fs else [t['fields'][0]]): force |= set(cell(K, o, f) or [])
forcehuman = set()
for pid in sorted(force & set(P.rows)):
    gl = person(pid, '成長リスト')
    if gl not in GL: continue
    weapons, jobs = GL[gl]; jobs = jobs or [job(pid)]
    if not all(j in J.rows and J.get(j, JF['配備']) for j in jobs): continue
    forcehuman.add(pid); use[pid] += [w for w in dict.fromkeys(wtypes(weapons)) if w not in use[pid]]
    lowest[pid] = min(lowest.get(pid, 9), 0 if '弱' in gl else 2 if '第3部' in gl else 1)
given = {}; stats = collections.Counter()
for n, pid in enumerate(sorted(use)):
    phys = [w for w in use[pid] if w < 5]
    if not phys or '投石器' in pid or not (human(pid) or pid in forcehuman) or person(pid, 'フラグ') & 1: continue
    if person(pid, '強制戦技'): stats['persons that already had an art'] += 1; continue
    if pid in basearts: stats['persons left: base rows already try arts'] += 1; continue
    arts = []
    for w in phys:
        a, b, c = ARTS[w][lowest[pid]]; arts.append('SID_' + (b if n % 2 else a))
        if captain(pid): arts.append('SID_' + c)
    given[pid] = arts[:4]
hasart = set(given) | {p for p in use if person(p, '強制戦技')} | basearts

# B-D. rows
log = []; caps = []; potions = collections.Counter(); mounted = set()
for fn in files:
    d = D[fn]; ch = []; count = 0; tr = fn.startswith('Tr')
    for nm, k, o in d.rows():
        g = lambda f: d.get(o, f); pid = g('個人')
        def put(f, v):
            old = g(f)
            if old != v: d.set(o, f, v); ch.append(dict(group=nm, idx=k, pid=pid, field=f, old=old, new=v)); stats[f] += 1
        if nm.startswith('Event'): continue
        cap = captain(pid); hum = human(pid); at = g('攻撃'); its = [g(i) for i in ITEMS]
        if at in NEEDARG and not g('攻撃引数'): put('攻撃引数', '1'); stats['rows of pass 1 fixed'] += 1
        if early(fn) == 2: continue
        # D. battalion
        ws = [w for w in wtypes(its) if w in LEGION]
        if cap and hum and not tr and not fn.startswith('DB') and not g('軍団兵') and at in TOGAMBIT and ws and job(pid) not in GODS and 'ライラー' not in pid:
            if J.get(job(pid), JF['配備']) == 1:
                lid = LEGION[ws[0]][tier(fn)]; put('軍団兵', lid); caps.append((fn, pid, lid))
                put('攻撃', 'AI_AT_GambitAttackToArtsAttackEach' if min(ws) < 5 else 'AI_AT_GambitAttack'); put('攻撃引数', '1')
            else: mounted.add(pid)
        # B. arts
        at = g('攻撃')
        if at in TOARTS and (tr or pid in hasart) and (cap or not early(fn)): put('攻撃', TOARTS[at]); put('攻撃引数', '1'); stats['rows that now try arts'] += 1
        # C. healing items
        if tr or not hum: continue
        if not cap and any(its) and None in its and not set(HEAL) & set(its) and not early(fn):
            count += 1
            if count % 3 == 1:
                iid = 'IID_調合薬' if tier(fn) == 2 and int(fn[5:7]) >= 8 else 'IID_傷薬'
                put(ITEMS[its.index(None)], iid); potions[iid] += 1; its = [g(i) for i in ITEMS]
        have = [HEAL[i] for i in its if i in HEAL]
        if have: put('AIフラグ', g('AIフラグ') | 4); put('回復率B', max(have + [g('回復率B')]))
    if ch:
        new = fn in newf or not os.path.exists(M + fn)
        if not DRY:
            if not new and not os.path.exists(B + fn): shutil.copy2(M + fn, B + fn)
            if new: newf.add(fn)
            open(M + fn, 'wb').write(d.K.encode())
        log.append(dict(file=fn, new_file=new, changes=ch))
if not DRY:
    json.dump(sorted(newf), open(NEWF, 'w'))
    if not os.path.exists(PB): shutil.copy2(G + 'Person.bin', PB)
    for pid, arts in given.items(): P.strs(pid, PF['強制戦技'], arts)
    P.save(G + 'Person.bin'); json.dump(log, open(LOG, 'w'), ensure_ascii=False, indent=1)
print('DRY RUN' if DRY else 'written', '| files', len(log), '(new to the pack: %d)' % sum(f['new_file'] for f in log), '| cells', sum(len(f['changes']) for f in log))
print('persons given arts', len(given), 'of them in world-map forces', len(set(given) & forcehuman), 'captains', sum(map(captain, given)))
print(dict(stats)); print('potions added', dict(potions), '| captains given a battalion', len(caps), '| mounted captains without', len(mounted))
if REPORT: json.dump(dict(arts=given, captains=caps, mounted=sorted(mounted), potions=potions, stats=stats), open(REPORT, 'w'), ensure_ascii=False, indent=1)
