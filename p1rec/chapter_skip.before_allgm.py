"""Owner 2026-12-04: Part 1 tutorial skip, one prompt per chapter (supersedes the per-tutorial-only tutorial_skip.py,
whose prompts are kept below for players who answer No).

At the first tutorial step of a Part 1 chapter a Yes/No prompt appears: "Skip this chapter's tutorials?"
(System_Hub MID_FW_SkipTutorialChapter). No = vanilla (the later per-tutorial prompts still come). Yes = the chapter goes
straight to its free-time phase, and everything the skipped tutorials give is granted by script:
  * a chapter flag FW_チュートリアル省略_<route><n>章 is set (Variable.bin rows added in section 限定, free numbers
    1138+ after 敵対_サラン; a timeline 条件 that names an undefined variable reads ON, so they must be defined);
  * the timeline rows of the skipped tutorial phases get 条件 [['!<flag>']] (a false 条件 skips the row and the
    timeline goes on: 0x891200 / 0x894B20). Timeline_Part1_<route>.bin is rebuilt from the game's file each run;
  * world-map tutorial rows (type 16) are rewritten in place (row count unchanged): the lasting commands
    (スポットオン, 勢力配置, 獲得, 軍団兵獲得, UI表示) first, then フラグスキップ(<flag>), then the rest of the original list
    in order. With the flag set the list ends after the lasting commands. The row-start scan (0x1576EC0) still sees
    通知/コマンド強制 in the list, so the world-map commands (探索, 刃鳴り, おびき寄せ, 畑, 兵士募集, 派兵, 興行) unlock
    as in vanilla. World-map visits inside the chapter are merged into one (the ty41/ty40 pairs between get the 条件);
  * the hub script's entry function gets the prompt; Yes calls FWChap_<n> (new function): the quest accepts / reports,
    items, gold, flags, notices and recruits of the skipped tutorials, then hub::ReserveJumpNextTimeline (ends the
    current phase; the next rows with the 条件 are passed over);
  * free-time entry scripts that contain a tutorial (Cai ch4 lessons, Theodora ch5 hand-in / scout) skip it silently
    when the chapter flag is set, and prompt otherwise; Theodora ch4's battalion script skips its talks when the flag
    is set but still gives the battalion, opens the assignment menu and starts the battle SL_01 (owner: still fight);
  * HubDispos/Hub_000.bin conditions that depend on skipped talks or on the scout areas are patched (in place, idempotent).
Owner decisions (2026-12-04): scout tutorials recruit the target, including the vanilla failed scouts (Sophia, Catania);
world-map one-time results are granted; Cai's Nigria Mine + First Delivery and Dietrich's bounty board / Nigria Mine and
Leda's tavern show are skipped and completed; Theodora's battalion menu is kept.
Not verified (needs in-game testing): hub::JoinPersonScout (no vanilla script imports it; ufunc copied from
Hub_000_Part3 JoinPersonCreate and renamed), RunQuestDone + RunTalkSelectQuestMenuAccept as a report outside Leda's show,
条件 on ty40/ty41 rows, フラグスキップ's end-of-list handling, the persistence of the new flags.
Idempotent: hub scripts and timelines are rebuilt from the game's files; Variable.bin / Hub_000.bin edits check their state."""
import os, sys, copy, shutil, struct, zstandard
sys.path.insert(0, '/home/claude/asf'); sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
import asf, msbtx
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BK = '/home/claude/p1rec/bak_chapskip/'; os.makedirs(BK, exist_ok=True)
BK_OLD = '/home/claude/p1rec/bak_tutskip/'
UPD = '/mnt/user-data/uploads/131072/romfs/'
VAN = '/home/claude/gd/x/GameData/'
HUBX = '/home/claude/hubx/'
C = zstandard.ZstdCompressor(level=19)
OP = {o[0]: i for i, o in enumerate(asf.OPS)}; NAME = {i: o[0] for i, o in enumerate(asf.OPS)}
JUMPS = {OP[x] for x in ('JMP', 'JZ', 'JNZ', 'JS', 'JNS', 'JP', 'JNP', 'JLowZ', 'JLowNZ')}
MID1, MIDC = 'MID_FW_SkipTutorial', 'MID_FW_SkipTutorialChapter'
TEXT = {MID1: {'USen': 'Skip the tutorial?', 'CNzh': '是否跳过指南？'},
        MIDC: {'USen': "Skip this chapter's tutorials?", 'CNzh': '是否跳过本章的指南？'}}
VOID, BOOL = (80, None, 0), (65, None, 0)
STR = ('o', b'string', b'')
ROUTE_JP = {'DIT': 'ディートリヒ篇', 'KAI': 'カイ篇', 'SEO': 'セオドラ篇', 'LED': 'レダ篇'}
def FL(route, ch): return 'FW_チュートリアル省略_%s%d章' % (ROUTE_JP[route], ch)
CHAPTERS = [('DIT', 4), ('DIT', 5), ('DIT', 6), ('KAI', 3), ('KAI', 4), ('KAI', 5), ('KAI', 6),
            ('SEO', 4), ('SEO', 5), ('SEO', 6), ('SEO', 7), ('LED', 4), ('LED', 5)]
FLAGS = [FL(r, c) for r, c in CHAPTERS]
SRC_MODS = {n: asf.load(HUBX + 'Hub_000_%s.bin' % n) for n in ('LED', 'DIT', 'KAI', 'SEO', 'Part3', 'Common')}

# ------------------------------------------------------------------------------------------------ hub script jobs
# act kinds: gold n | item name n | flag name bool | notice name | accept sqid | done sqid | recruit lid | legionmenu |
# battle field | reserve event | hide bool | scout pid | jump.  A leading '+' = not in the vanilla functions of `refs`
# (added by the skip); every other act is asserted to appear in them with the same arguments.
G300 = ('gold', 300)
EXAM = [('item', '下級資格手形', 1), ('flag', '禁止_転職', False)]
def P(route): return 'MID_LGV_1%s_%s_' % (route, {'DIT': 'TG12', 'KAI': 'TG11', 'SEO': 'TG13', 'LED': 'TG14'}[route])
JOBS = {r: [] for r in ROUTE_JP}
def job(route, entry, mode, mid, acts, refs, at=3, chk=None):
    assert (mode == 'prompt') == (chk is None), entry
    JOBS[route].append(dict(entry=entry, mode=mode, mid=mid, acts=acts, refs=refs, at=at, chk=chk))
# --- Dietrich
d = P('DIT')
job('DIT', d + '001_m01', 'prompt', MIDC, [
    ('hide', True), ('flag', '機能開放_冒険手帳_名声の記録', True),
    ('item', '素朴なゴーシュ', 1), ('+scout', 'PID_ヨーカイ'),
    ('item', '魔響石', 40), ('notice', '戦技強化'),
    ('+flag', FL('DIT', 4), True), ('jump',)],
    [d + '001_m01', d + '103_m01', d + '002_m06'], at=7)
job('DIT', d + '108_m01', 'prompt', MIDC, [
    G300] + EXAM + [
    ('flag', '機能開放_冒険手帳_クエスト一覧', True), ('flag', 'ディートリヒ篇_手配屋チュートリアル済', True),
    ('accept', 'SQID_ディートリヒ篇_挑戦状1'), ('+done', 'SQID_ディートリヒ篇_挑戦状1'), ('accept', 'SQID_ディートリヒ篇_挑戦状1'),
    ('+flag', FL('DIT', 5), True), ('jump',)],
    [d + '108_m02', d + '109_m01', 'MID_LGV_1DIT_c06_LG12_005_m15', d + '003_m05'])
job('DIT', d + '106_m01', 'prompt', MIDC, [('+flag', FL('DIT', 6), True), ('jump',)], [d + '106_m04'])
# --- Cai
k = P('KAI')
job('KAI', k + '002_m01', 'prompt', MIDC, [
    ('flag', '機能開放_冒険手帳_名声の記録', True),
    ('accept', 'SQID_カイ篇_初めての納品'), ('+item', '少女の髪留め', 1), ('+done', 'SQID_カイ篇_初めての納品'),
    ('accept', 'SQID_カイ篇_初めての納品'),
    ('item', '熟成ゴーシュ', 1), ('+scout', 'PID_グザラン'),
    ('+flag', FL('KAI', 3), True), ('jump',)],
    [k + '002_m01', 'MID_LGV_SQID_KAI_FirstDelivery_B01_m02_001', 'MID_LGV_1KAI_c03_LG11_Scout'])
job('KAI', k + '106_m01', 'prompt', MIDC, [('+flag', FL('KAI', 4), True), ('jump',)], [k + '106_m05'])
job('KAI', k + '003_m01', 'flag_or_prompt', MID1, [('notice', '稽古'), ('+flag', FL('KAI', 4), True)], [k + '003_m01'], chk=FL('KAI', 4))
job('KAI', k + '004_Closed_m01', 'prompt', MIDC, [G300] + EXAM + [('+flag', FL('KAI', 5), True), ('jump',)],
    [k + '108_m02', k + '109_m02'])
job('KAI', k + '005_m01', 'prompt', MIDC, [
    ('accept', 'SQID_カイ篇_お取り寄せ野菜'), ('flag', 'カイ篇_畑サブクエ依頼済', True), ('item', '試供種', 1),
    ('+flag', FL('KAI', 6), True), ('jump',)], [k + '005_m01'])
# --- Theodora
s = P('SEO')
job('SEO', s + '108_m01', 'prompt', MIDC, [G300] + EXAM + [('+flag', FL('SEO', 4), True), ('jump',)],
    [s + '108_m03', s + '109_m02'])
job('SEO', s + '001_m01', 'flag_only', None, [
    ('recruit', 'LID_駆け出し傭兵団E'), ('legionmenu',), ('battle', 'SL_01'), ('reserve', 'Return_SL_01')],
    [s + '001_m01'], at=23, chk=FL('SEO', 4))
job('SEO', 'MID_LGV_1SEO_c05_TEST_m01', 'prompt', MIDC, [
    ('accept', 'SQID_セオドラ篇_仕送り1'), ('flag', '機能開放_冒険手帳_クエスト一覧', True), ('+item', 'ヒシバナ', 5),
    ('+flag', FL('SEO', 5), True), ('jump',)], ['MID_LGV_1SEO_c05_TEST_m01'])
job('SEO', 'MID_LGV_1SEO_c05_TEST_m07', 'flag_or_prompt', MID1, [
    ('accept', 'SQID_セオドラ篇_仕送り1'), ('flag', '機能開放_冒険手帳_名声の記録', True), ('accept', 'SQID_セオドラ篇_仕送り4'),
    ('item', 'サラミスの菓子', 1), ('+scout', 'PID_ソフィア'), ('+flag', FL('SEO', 5), True)],
    ['MID_LGV_1SEO_c05_TEST_m07'], chk=FL('SEO', 5))
job('SEO', s + '106_m01', 'prompt', MIDC, [('+recruit', 'LID_下級戦士隊E'), ('+flag', FL('SEO', 6), True), ('jump',)],
    [s + '106_m05'])
job('SEO', s + '005_m01', 'prompt', MID1, [('+flag', FL('SEO', 7), True)], [s + '005_m01'])
# --- Leda
l = P('LED')
job('LED', l + '103_m01', 'prompt', MIDC, [
    ('item', '真紅の薔薇の花束', 1), ('+scout', 'PID_カターニャ'),
    ('accept', 'SQID_レダ篇_酒場興行1'), ('flag', '機能開放_冒険手帳_クエスト一覧', True),
    ('done', 'SQID_レダ篇_酒場興行1'), ('accept', 'SQID_レダ篇_酒場興行1'),
    ('flag', '機能開放_冒険手帳_名声の記録', True), ('accept', 'SQID_レダ篇_地方興行1'),
    ('+flag', FL('LED', 4), True), ('jump',)],
    [l + '103_m01', l + '001_m01', l + '001_m03'])
job('LED', l + '108_m01', 'prompt', MIDC, [G300] + EXAM + [('+flag', FL('LED', 5), True), ('jump',)],
    [l + '108_m03', l + '109_m02'])
# --- per-tutorial prompts kept from tutorial_skip.py (No at the chapter prompt, or a lone tutorial)
for route, ex in (('DIT', '_m01'), ('KAI', '_m02'), ('SEO', '_m02'), ('LED', '_m02')):
    p = P(route)
    job(route, p + '109' + ex, 'prompt', MID1, EXAM + [('jump',)], [p + '109' + ex])
    if route == 'KAI': job(route, p + '108_m01', 'prompt', MID1, [G300, ('jump',)], [p + '108_m02'])
    if route == 'LED': job(route, p + '106_m01', 'prompt', MID1, [('jump',)], [p + '106_m04'])
job('DIT', d + '002_m01', 'prompt', MID1, [('item', '魔響石', 40), ('notice', '戦技強化'), ('jump',)], [d + '002_m06'])
job('DIT', d + '004_m01', 'prompt', MID1, [('item', '魔響石', 50), ('notice', '伝授'), ('jump',)], [d + '004_m02'])
# --- bool condition functions for HubDispos (name, route, flag, talk label): IsActiveFlag(flag) || IsAlreadyRead(label)
READFN = [('FWRead_KAI4', 'KAI', FL('KAI', 4), 'MID_LGV_1KAI_TG11_003_m02')]

KIND = {'gold': 'GainGoldFund', 'item': 'RunItemGainCount', 'flag': 'EntryFlag', 'notice': 'NoticeNewAction',
        'accept': 'RunTalkSelectQuestMenuAccept', 'done': 'RunQuestDone', 'recruit': 'RunRecruitResult',
        'legionmenu': 'ShowLegionDeployMenu', 'battle': 'RunBattleField', 'reserve': 'SaveReserveEnterEvent',
        'hide': 'SetHideNearest'}

def callname(m, ins):
    if NAME[ins[0]] == 'CALLSYS': return m['ufuncs'][ins[1]][1]['name'].decode()
    if NAME[ins[0]] == 'CALLBND': return m['binds'][ins[1]][0]['name'].decode()
    return None

def vanilla_calls(m, f):
    out = []; bc = f['bc']
    for k, ins in enumerate(bc):
        n = callname(m, ins)
        if n not in KIND.values(): continue
        args = []
        for j in range(k - 1, max(k - 14, 0), -1):
            p = bc[j]
            if NAME[p[0]] == 'SUSPEND': break
            if NAME[p[0]] == 'PGA': args.append(m['ustrings'][p[1] // 2].decode())
            if NAME[p[0]] == 'PshC4': args.append(p[1])
            if NAME[p[0]] == 'SetV1': args.append(bool(p[2]))
        out.append((n, tuple(args)))
    return out

def ufunc_idx(m, name, ns=None):
    hits = [i for i, u in enumerate(m['ufuncs']) if u and u[0] == 'a' and u[1]['name'] == name and (ns is None or u[1].get('ns') == ns)]
    assert len(hits) <= 1, (name, hits); return hits[0] if hits else None

def need_uf(m, name, rename=None):
    """index of imported native `rename or name` in m, copying the entry of `name` from a game module when missing"""
    want = (rename or name).encode()
    i = ufunc_idx(m, want, b'hub' if rename else None)
    if i is not None: return i
    for src in SRC_MODS.values():
        j = ufunc_idx(src, name.encode())
        if j is not None:
            e = copy.deepcopy(src['ufuncs'][j])
            if rename: e[1]['name'] = want; assert e[1]['ns'] == b'hub'
            m['ufuncs'].append(e); return len(m['ufuncs']) - 1
    raise SystemExit('no ufunc ' + name)

def bind(m, name, nparams):
    hits = [i for i, (f, s_) in enumerate(m['binds']) if f['name'] == name and len(f['params']) == nparams]
    assert len(hits) == 1, (name, hits); return hits[0]

def str_template(m):
    for f in m['funcs']:
        bc = f['bc']
        for k in range(len(bc) - 10):
            s_ = bc[k:k + 10]
            if [NAME[x[0]] for x in s_] == ['PSF', 'PGA', 'PSF', 'CALLSYS', 'PSF', 'ALLOC', 'PSF', 'CALLSYS', 'VAR', 'GETOBJ'] and s_[9] == [OP['GETOBJ'], 0]:
                c0, c1 = s_[3][1], s_[7][1]
                assert m['ufuncs'][c0][1]['name'] == b'$beh0' and m['ufuncs'][c1][1]['name'] == b'$beh2'
                return c0, s_[5][1:], c1
    raise SystemExit('no string template')

def build_route(route):
    src = HUBX + 'Hub_000_%s.bin' % route
    raw0 = open(src, 'rb').read(); assert asf.dump(asf.load(src)) == raw0
    m = asf.load(src); assert m['nodebug'] == 1
    def S(t):
        b = t.encode()
        if b not in m['ustrings']: m['ustrings'].append(b)
        return m['ustrings'].index(b) * 2
    c0, alloc, c1 = str_template(m)
    SYN = need_uf(m, 'ShowYesNoDialog'); ISYN = need_uf(m, 'IsYesNoDialogResult'); IAF = need_uf(m, 'IsActiveFlag')
    EV_START = bind(m, b'EventStart', 0); EV_END = bind(m, b'EventEnd', 0)
    fnames = {f['name'] for f in m['funcs']}
    def add_func(name, ret, bc, ovi, vspace, ovt, callable_):
        assert name.encode() not in fnames, name; fnames.add(name.encode())
        sig = {'name': name.encode(), 'ret': ret, 'params': [], 'inout': [], 'ftype': 1, 'defargs': [], 'obj': None, 'ns': b''}
        nf = dict(sig); nf.update({'bits': 8, 'bc': bc, 'vspace': vspace, 'ovt': ovt, 'onheap': 1 if ovt else 0, 'ovi': ovi})
        m['funcs'].append(nf); m['gfuncs'].append(nf)
        if callable_: m['ufuncs'].append(('m', dict(sig))); return len(m['ufuncs']) - 1
    done = []
    for n, j in enumerate(JOBS[route]):
        fs = [f for f in m['funcs'] if f['name'] == j['entry'].encode()]; assert len(fs) == 1, j['entry']; f = fs[0]
        van = sum([vanilla_calls(m, [x for x in m['funcs'] if x['name'] == r.encode()][0]) for r in j['refs']], [])
        bc = [[OP['SUSPEND']]]; ovi = []
        def by_value(text):
            bc.extend([[OP['PSF'], 8], [OP['PGA'], S(text)], [OP['PSF'], 4], [OP['CALLSYS'], c0]]); ovi.append((len(bc), 4, 1))
            bc.extend([[OP['PSF'], 4], [OP['ALLOC']] + list(alloc), [OP['PSF'], 4], [OP['CALLSYS'], c1]]); ovi.append((len(bc), 4, 0))
            bc.extend([[OP['VAR'], 8], [OP['GETOBJ'], 0]])
        for a in j['acts']:
            kind = a[0].lstrip('+'); args = a[1:]
            if kind in KIND and not a[0].startswith('+'):
                assert (KIND[kind], tuple(args)) in van, (route, j['entry'], a, van)
            if kind == 'gold': bc += [[OP['PshC4'], args[0]], [OP['CALLSYS'], need_uf(m, 'GainGoldFund')]]
            elif kind == 'item':
                bc.append([OP['PshC4'], args[1]]); by_value(args[0]); bc.append([OP['CALLBND'], bind(m, b'RunItemGainCount', 2)])
            elif kind == 'flag': bc += [[OP['SetV1'], 12, int(args[1])], [OP['PshV4'], 12], [OP['PGA'], S(args[0])], [OP['CALLSYS'], need_uf(m, 'EntryFlag')]]
            elif kind == 'hide': bc += [[OP['SetV1'], 12, int(args[0])], [OP['PshV4'], 12], [OP['CALLSYS'], need_uf(m, 'SetHideNearest')]]
            elif kind in ('accept', 'done'): by_value(args[0]); bc.append([OP['CALLSYS'], need_uf(m, KIND[kind])])
            elif kind in ('notice', 'recruit', 'battle', 'reserve'): bc += [[OP['PGA'], S(args[0])], [OP['CALLSYS'], need_uf(m, KIND[kind])]]
            elif kind == 'scout': bc += [[OP['PGA'], S(args[0])], [OP['CALLSYS'], need_uf(m, 'JoinPersonCreate', 'JoinPersonScout')]]
            elif kind == 'legionmenu': bc.append([OP['CALLSYS'], need_uf(m, 'ShowLegionDeployMenu')])
            elif kind == 'jump': bc.append([OP['CALLSYS'], need_uf(m, 'ReserveJumpNextTimeline')])
            else: raise SystemExit(a)
            bc.append([OP['SUSPEND']])
        bc.append([OP['RET'], 0])
        FW = add_func('FWChap_%d' % n, VOID, bc, ovi, 16, [(STR, 8), (STR, 4)], True)
        # the inserted block
        b0 = f['bc']; p = j['at']
        assert b0[p - 3] == [OP['SUSPEND']] and b0[p - 2] == [OP['CALLBND'], EV_START] and b0[p - 1] == [OP['SUSPEND']], (j['entry'], b0[p - 3:p])
        live = {}
        for pos, var, kind in sorted(f.get('ovi') or []):
            if pos < p and kind in (0, 1): live[var] = kind
        assert not any(v == 1 for v in live.values()), (j['entry'], live)   # no object alive at the insertion point
        tail = [[OP['CALL'], FW], [OP['CALLBND'], EV_END], [OP['SUSPEND']], [OP['RET'], 0]]
        prompt = lambda mid: [[OP['PGA'], S('')], [OP['PGA'], S(mid)], [OP['CALLSYS'], SYN], [OP['SUSPEND']], [OP['CALLSYS'], ISYN], [OP['JLowZ'], 4]]
        flagchk = lambda op, off: [[OP['PGA'], S(j['chk'])], [OP['CALLSYS'], IAF], [OP[op], off]]
        if j['mode'] == 'prompt': ins = prompt(j['mid']) + tail
        elif j['mode'] == 'flag_or_prompt': ins = flagchk('JLowNZ', 6) + prompt(j['mid']) + tail
        elif j['mode'] == 'flag_only': ins = flagchk('JLowZ', 4) + tail
        L = len(ins)
        # jumps: offsets relative to the next instruction; targets at/after p move by L (a forward jump onto p lands on
        # the inserted block, which then falls through to the original code)
        nb = []
        for kk, i2 in enumerate(b0):
            i2 = list(i2)
            if i2[0] in JUMPS:
                t = kk + 1 + i2[1]; assert not (kk >= p and t <= p), (j['entry'], kk, t)
                nk = kk + L if kk >= p else kk; nt = t + L if t > p else t
                i2[1] = nt - (nk + 1)
            nb.append(i2)
        f['bc'] = nb[:p] + ins + nb[p:]
        for kk, i2 in enumerate(ins):
            if i2[0] in JUMPS: assert 0 <= kk + 1 + i2[1] <= L, (j['entry'], kk)
        if f.get('ovi') is not None: f['ovi'] = [(q + L if q >= p else q, a_, c_) for q, a_, c_ in f['ovi']]
        done.append((j['entry'], j['mode'], [a for a in j['acts']]))
    for name, r2, flag, label in READFN:
        if r2 != route: continue
        IAR = need_uf(m, 'IsAlreadyRead')
        bc = [[OP['SUSPEND']], [OP['PGA'], S(flag)], [OP['CALLSYS'], IAF], [OP['JLowZ'], 2], [OP['SetV1'], 8, 1], [OP['JMP'], 4],
              [OP['PGA'], S(label)], [OP['CALLSYS'], IAR], [OP['CpyRtoV4'], 12], [OP['CpyVtoV4'], 8, 12], [OP['CpyVtoR4'], 8], [OP['RET'], 0]]
        assert bc[3 + 1 + 2][0] == OP['PGA'] and bc[5 + 1 + 4][0] == OP['CpyVtoR4']
        add_func(name, BOOL, bc, [], 12, [], False)
        done.append((name, 'bool', [flag, label]))
    raw = asf.dump(m)
    tmp = '/tmp/claude-1000/chapskip_%s.bin' % route; os.makedirs('/tmp/claude-1000', exist_ok=True)
    open(tmp, 'wb').write(raw); m2 = asf.load(tmp); assert asf.dump(m2) == raw and len(m2['funcs']) == len(m['funcs'])
    open(R + 'Script/hub/Hub_000_%s.bin.zst' % route, 'wb').write(C.compress(raw))
    print(route, 'functions', len(m['funcs']), 'size', len(raw0), '->', len(raw))
    for e, mode, acts in done: print('   ', mode, e, acts)

# ------------------------------------------------------------------------------------------------ timelines
# Owner 2026-12-05: Cai ch. 3 skip left the party stuck on the world map (no node selectable). The tutorial-mode rows
# (79 / 82, Dietrich 156) only finish when the party reaches their goal, and フラグスキップ does not mark it reached, while
# the ty40 lock (78 / 155) keeps every other node shut. A skipper now passes the whole locked stretch (lock, tutorial
# rows, unlock); its lasting スポットオン move to the last world-map row of the stretch (88 / 162: no tutorial mode, goal
# Dagsion). Previous version: chapter_skip.before_gmfix.py.
COND = {'DIT': {5: [150, 151, 153, 155, 156, 157, 158, 159, 160, 161, 163, 165, 166], 4: [113, 115]},
        'KAI': {3: [76, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 89, 90, 91, 94], 5: [153, 155, 156, 158], 6: [182]},
        'SEO': {4: [79]},
        'LED': {4: [96, 103], 5: [138]}}
GM = {'DIT': [(108, 4, ['スポットオン(帝都ダグシオン-アルシネウス大橋)']), (109, 4, []),
              (162, 5, ['スポットオン(ニグリア鉱山-そよ風の丘-帝都ダグシオン)'], ['スポットオン(ニグリア鉱山)', 'スポットオン(帝都ダグシオン-ニグリア鉱山)']),
              (198, 6, ['スポットオン(ネイピアの森)', 'スポットオン(帝都ダグシオン-ネイピアの森)'])],
      'KAI': [(88, 3, ['勢力配置(PID_兵種_闘士_男_汎用グレー/グランナダ砦跡)', 'スポットオン(ゴーラ草原帯)', 'スポットオン(ニグリア鉱山-そよ風の丘-帝都ダグシオン)'],
               ['スポットオン(ニグリア鉱山)', 'スポットオン(帝都ダグシオン-ニグリア鉱山)', 'スポットオン(グランナダ砦跡-ニグリア鉱山)']),
              (152, 5, ['スポットオン(エリッサ平原)', 'スポットオン(帝都ダグシオン-エリッサ平原)', '獲得(試供餌/2)']),
              (180, 6, ['スポットオン(そよ風の丘)', 'スポットオン(帝都ダグシオン-そよ風の丘)']), (181, 6, [])],
      'SEO': [(107, 5, ['スポットオン(ネイピアの森)', 'スポットオン(帝都ダグシオン-ネイピアの森)', '軍団兵獲得(神官見習いたちE)']),
              (139, 6, ['スポットオン(レギアの町)', 'スポットオン(帝都ダグシオン-中スポット010-レギアの町)', 'UI表示'])],
      'LED': [(100, 4, ['スポットオン(ヤーマン村)', 'スポットオン(帝都ダグシオン-ヤーマン村)'])]}
# Owner 2026-12-09: Cai ch. 4 stuck at the Search tutorial (world map, goal Napier Woods). Row 129 (ty16, tutorial mode, goal
# Napier Woods) is left as in vanilla for everyone: the skip no longer rewrites it (the rewrite also put commands ahead of the
# list's leading '*', a layout no vanilla row has). Previous version: chapter_skip.before_kai4gm.py.
TLF = {'DIT': 'Dit', 'KAI': 'Kai', 'SEO': 'Seo', 'LED': 'Led'}

def build_timeline(route):
    fn = 'Timeline_Part1_%s.bin' % TLF[route]; raw0 = open(VAN + fn, 'rb').read()
    K = IsFile(raw0); assert K.encode() == raw0
    Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; F = {f[0]: f for f in t['fields']}; RS = t['rs']
    assert (F['引数'][3], F['条件'][3]) == (40, 56)
    lo = K.find_label(ROUTE_JP[route]); cnt = struct.unpack_from('<H', K.data, lo + 0x12)[0]; base = K.target(lo + 0x20)[1]
    row = lambda r: base + RS * r
    def strs(lst):
        arr = K.append(bytes(8 * len(lst)))
        for q, x in enumerate(lst): K.set_ptr(arr + 8 * q, ('s', x))
        return arr
    log = []
    for ch, rows in COND[route].items():
        for r in rows:
            o = row(r); assert cell(K, o, F['条件']) == [], (route, r)
            inner = K.append(bytes(16)); struct.pack_into('<HH', K.data, inner, 1, 8); K.set_ptr(inner + 8, ('d', strs(['!' + FL(route, ch)])))
            struct.pack_into('<HH', K.data, o + 56, 1, 16); K.set_ptr(o + 64, ('d', inner))
            log.append((r, cell(K, o, F['種類']), 'cond'))
    for g in GM[route]:
        r, ch, kept = g[:3]; extra = g[3] if len(g) > 3 else []   # extra: lasting commands of the skipped rows before it
        o = row(r); assert cell(K, o, F['種類']) == 16 and cell(K, o, F['条件']) == [], (route, r)
        old = cell(K, o, F['引数']); rest = list(old)
        for c in kept: assert c in rest, (route, r, c); rest.remove(c)
        for c in extra: assert c not in old, (route, r, c)
        new = extra + kept + ['フラグスキップ(%s)' % FL(route, ch)] + rest
        struct.pack_into('<HH', K.data, o + 40, len(new), 8); K.set_ptr(o + 48, ('d', strs(new)))
        log.append((r, 16, 'list +%d' % (len(new) - len(old))))
    out = K.encode(); open(R + 'GameData/' + fn, 'wb').write(out)
    # check: re-read, every row equal to vanilla except the edited ones
    K2 = IsFile(out); K0 = IsFile(raw0)
    for r in range(cnt):
        a = [cell(K0, row(r), F[n]) for n in F]; b = [cell(K2, row(r), F[n]) for n in F]
        ed = [x for x in log if x[0] == r]
        if not ed: assert a == b, (route, r)
        else:
            diff = [n for n, x, y in zip(F, a, b) if x != y]; assert diff in (['条件'], ['引数']), (route, r, diff)
    print('Timeline', route, 'rows', cnt, 'edited', len(log), log)

# ------------------------------------------------------------------------------------------------ Variable.bin
def build_variables():
    P_ = R + 'GameData/Variable.bin'; bk = BK + 'Variable.before_chapskip.bin'
    if not os.path.exists(bk): shutil.copy(P_, bk)
    K = IsFile(open(P_, 'rb').read()); Sc = Schema(K); i = Sc.inst[0]; t = Sc.types[i['type']]; rs = t['rs']; F = t['fields']
    names = [cell(K, i['rows'] + rs * r, F[0]) for r in range(i['count'])]
    have = [n for n in FLAGS if n in names]
    if have: assert have == FLAGS, have; print('Variable.bin: flags already present'); return
    anchor = names.index('敵対_サラン'); a_num = struct.unpack_from('<H', K.data, i['rows'] + rs * anchor + 0x16)[0]
    n_num = struct.unpack_from('<H', K.data, i['rows'] + rs * (anchor + 1) + 0x16)[0]
    assert n_num - a_num - 1 >= len(FLAGS), (a_num, n_num)
    tmpl = names.index('拠点_進行_初回自由行動'); assert tmpl < anchor
    Merger(K, K).insert_rows(i['name'], None, [i['rows'] + rs * tmpl] * len(FLAGS), rs, at_index=anchor + 1)
    Sc = Schema(K); i = Sc.inst[0]
    for q, nm in enumerate(FLAGS):
        o = i['rows'] + rs * (anchor + 1 + q); assert cell(K, o, F[0]) == '拠点_進行_初回自由行動'
        K.set_ptr(o + F[0][3], ('s', nm)); struct.pack_into('<H', K.data, o + 0x16, a_num + 1 + q)
    open(P_, 'wb').write(K.encode())
    K2 = IsFile(open(P_, 'rb').read()); S2 = Schema(K2); i2 = S2.inst[0]
    rows2 = [[cell(K2, i2['rows'] + rs * r, f) for f in F] for r in range(i2['count'])]
    K0 = IsFile(open(bk, 'rb').read()); S0 = Schema(K0); i0 = S0.inst[0]
    rows0 = [[cell(K0, i0['rows'] + rs * r, f) for f in F] for r in range(i0['count'])]
    assert rows2[:anchor + 1] == rows0[:anchor + 1] and rows2[anchor + 1 + len(FLAGS):] == rows0[anchor + 1:]
    nums = [(struct.unpack_from('<H', K2.data, i2['rows'] + rs * r + 0x10)[0], struct.unpack_from('<H', K2.data, i2['rows'] + rs * r + 0x16)[0]) for r in range(i2['count'])]
    assert [x[0] for x in nums] == list(range(i2['count'])) and [x[1] for x in nums] == sorted(x[1] for x in nums) and len({x[1] for x in nums}) == len(nums)
    sec = sorted(((l_ - i2['rows']) // rs, nm) for l_, nm in K2.labels if i2['rows'] <= l_ < i2['rows'] + rs * i2['count'] and (l_ - i2['rows']) % rs == 0)
    secname = [nm for s_, nm in sec if s_ <= anchor + 1][-1]; assert secname == '限定', secname
    for q, nm in enumerate(FLAGS):
        assert rows2[anchor + 1 + q][0] == nm and rows2[anchor + 1 + q][1:] == rows0[tmpl][1:]
    print('Variable.bin: +%d rows after 敵対_サラン (section %s, numbers %d-%d)' % (len(FLAGS), secname, a_num + 1, a_num + len(FLAGS)))

# ------------------------------------------------------------------------------------------------ HubDispos
# (sheet group, row, label, slot, expected current value or None for empty, new value)
DISPOS = [
    ('イベントDIT_A1_1部4章', 13, 'ヨーカイスカウト成功イベント', 1, None, ('フラグチェック', ['拠点_ディートリヒ篇1部4章_行動制限5'])),
    ('イベントKAI_A1_1部3章', 8, 'グザランスカウト成功イベント', 1, None, ('フラグチェック', ['拠点_カイ篇1部3章_行動制限6'])),
    ('キャラKAI_A1_1部4章', 10, 'セントリオン', 1, ('!既読済', ['MID_LGV_1KAI_TG11_003_m02']), ('!FWRead_KAI4', [])),
    ('キャラKAI_A1_1部4章', 15, 'ヨーカイ', 1, ('既読済', ['MID_LGV_1KAI_TG11_003_m02']), ('FWRead_KAI4', [])),
] + [('キャラSEO_A1_1部5章', r, lab, 2, None, ('!フラグチェック', [FL('SEO', 5)]))
     for r, lab in ((22, 'トビヤス'), (23, 'ボナパルテ'), (24, 'リリアン'), (25, 'ライサンダー'))] + [
    ('キャラSEO_A1_1部7章', 0, 'ボナパルテ', 1, None, ('!フラグチェック', [FL('SEO', 7)]))]

def build_dispos():
    P_ = R + 'GameData/HubDispos/Hub_000.bin'; bk = BK + 'Hub_000.before_chapskip.bin'
    if not os.path.exists(bk): shutil.copy(P_, bk)
    K = IsFile(open(P_, 'rb').read()); Sc = Schema(K)
    sheets = sorted((i['rows'], i) for i in Sc.inst)
    def s_(o): return K.target(o)[1] if o in K.ptr else None
    def layout(lo):
        ins = [i for r_, i in sheets if r_ <= lo][-1]; t = Sc.types[ins['type']]; fl = t['fields']
        slots = [(f[3], fl[q + 1][3]) for q, f in enumerate(fl) if f[0] == 'スクリプト']
        labs = [f[3] for f in fl if f[0] in ('識別ラベル', '配置ラベル')]
        return ins['name'], t['rs'], slots, labs
    def get(o, so, ao):
        nm = s_(o + so)
        if not nm: return None
        c = struct.unpack_from('<H', K.data, o + ao)[0]; arr = K.target(o + ao + 8)[1] if c else None
        return (nm, [K.target(arr + 8 * q)[1] for q in range(c)] if c else [])
    def put(o, so, ao, item):
        for r_ in (so, ao + 8): K.ptr.pop(o + r_, None)
        struct.pack_into('<Q', K.data, o + so, 0); struct.pack_into('<HH', K.data, o + ao, 0, 8)
        name, args = item; K.set_ptr(o + so, ('s', name))
        if args:
            arr = K.append(bytes(8 * len(args)))
            for q, x in enumerate(args): K.set_ptr(arr + 8 * q, ('s', x))
            struct.pack_into('<HH', K.data, o + ao, len(args), 8); K.set_ptr(o + ao + 8, ('d', arr))
    ch = []
    for g, r, lab, slot, cur, new in DISPOS:
        lo = K.find_label(g); assert lo is not None, g
        sheet, rs, slots, labs = layout(lo)
        c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; base = K.target(lo + 0x20)[1]; assert r < c
        o = base + rs * r; assert lab in [s_(o + x) for x in labs], (g, r, lab, [s_(o + x) for x in labs])
        so, ao = slots[slot]; now = get(o, so, ao)
        if now == (new[0], new[1]): continue
        assert now == cur, (g, r, slot, now, cur)
        put(o, so, ao, new); assert get(o, so, ao) == (new[0], new[1]); ch.append((sheet, g, r, lab, slot, cur, new))
    if ch: open(P_, 'wb').write(K.encode())
    K2 = IsFile(open(P_, 'rb').read()); assert K2.encode() == open(P_, 'rb').read()
    print('HubDispos: changed', len(ch), 'of', len(DISPOS))
    for x in ch: print('   ', x)

# ------------------------------------------------------------------------------------------------ messages
def build_msbt():
    for lang in ('USen', 'CNzh'):
        bk = BK_OLD + 'System_Hub.%s.msbt.zst' % lang
        if not os.path.exists(bk): shutil.copy(UPD + 'Msg/%s/System_Hub.msbt.zst' % lang, bk)
        M, raw = msbtx.load(bk); assert M.encode() == raw, lang
        for mid in (MID1, MIDC):
            t = TEXT[mid][lang]; assert len(t) <= (55 if lang == 'USen' else 24)
            M.add(mid, (t + '\x00').encode(), 'MID_ClassTrialMenu_ChangeConfirm')
        out = R + 'Msg/%s/System_Hub.msbt.zst' % lang; open(out, 'wb').write(C.compress(M.encode()))
        M2, _ = msbtx.load(out)
        for mid in (MID1, MIDC): assert M2.texts[M2.labels[mid]] == (TEXT[mid][lang] + '\x00').encode()
        print(lang, 'System_Hub', {mid: TEXT[mid][lang] for mid in (MID1, MIDC)}, 'labels', len(M2.labels))

if __name__ == '__main__':
    os.makedirs(R + 'Script/hub', exist_ok=True)
    for route in ROUTE_JP: build_route(route)
    for route in ROUTE_JP: build_timeline(route)
    build_variables()
    build_dispos()
    build_msbt()
