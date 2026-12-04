"""Owner 2026-12-04: Part 1 tutorial skip. At the start of chosen tutorial segments a Yes/No prompt
"Skip the tutorial?" (System_Hub MID_FW_SkipTutorial) appears. No = the segment plays unchanged. Yes = the talks, camera
moves, walking, tutorial pop-ups and facility walk-throughs are skipped; the items / gold the segment gives and its
flag changes are kept, then the timeline moves on (hub::ReserveJumpNextTimeline, the call each segment ends with).

Script/hub/Hub_000_<route> (AngelScript bytecode, asf/asf.py; sources hubx/*.bin = the update's files, checked equal).
Each target function starts SUSPEND / CALLBND EventStart / SUSPEND (asserted). Inserted at index 3:
    PGA "" ; PGA "MID_FW_SkipTutorial" ; CALLSYS hub::talk::ShowYesNoDialog ; SUSPEND
    CALLSYS hub::talk::IsYesNoDialogResult ; JLowZ 4 ; CALL FWSkipTut_<n> ; CALLBND EventEnd ; SUSPEND ; RET 0
(the same call pattern as Hub_000_LED RunUnitClassChangeDance). Nothing is constructed before index 3, so the early RET
leaves no object behind; no jump crosses index 3 (asserted); object-variable info positions >= 3 are shifted.
FWSkipTut_<n> (new function) only makes the kept calls, with the arguments read from the original function (asserted):
  Arena (108, all routes; entry *_108_m01): hub::ui::GainGoldFund(300).
  Certification exam (109, receptionist talk *_109_m01 / _m02): RunItemGainCount("下級資格手形", 1),
      hub::EntryFlag("禁止_転職", false).
  Vandahl Trading Company (106, all routes; entry *_106_m01): nothing kept (the tutorial gives nothing;
      拠点_ヴァンダル商会取引開示済 is left to the game's own shop code).
  Dietrich Boost Combat Arts (TG12_002, entry _m01): RunItemGainCount("魔響石", 40), event::NoticeNewAction("戦技強化").
  Dietrich Teach Secrets (TG12_004, entry _m01): RunItemGainCount("魔響石", 50), event::NoticeNewAction("伝授").
  then hub::ReserveJumpNextTimeline.
Not kept on Yes: the hub::ui::Tutorial pop-ups (so those tutorials are not added to the Tutorials menu) and
hub::StartFacilityInstruction walk-throughs.
Messages: System_Hub.msbt (USen, CNzh) gains MID_FW_SkipTutorial (attributes copied from MID_ClassTrialMenu_ChangeConfirm).
Source of System_Hub: the update's file, copied once to bak_tutskip/ (the mod had no System_Hub before).
Idempotent: everything is rebuilt from the unchanged sources each run."""
import os, sys, copy, shutil, zstandard
sys.path.insert(0, '/home/claude/asf'); sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
import asf, msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BK = '/home/claude/p1rec/bak_tutskip/'; os.makedirs(BK, exist_ok=True)
UPD = '/mnt/user-data/uploads/131072/romfs/'
C = zstandard.ZstdCompressor(level=19)
OP = {o[0]: i for i, o in enumerate(asf.OPS)}; NAME = {i: o[0] for i, o in enumerate(asf.OPS)}
JUMPS = {OP[x] for x in ('JMP', 'JZ', 'JNZ', 'JS', 'JNS', 'JP', 'JNP', 'JLowZ', 'JLowNZ')}
MID = 'MID_FW_SkipTutorial'
TEXT = {'USen': 'Skip the tutorial?', 'CNzh': '是否跳过指南？'}
VOID = (80, None, 0)
LED = asf.load('/home/claude/hubx/Hub_000_LED.bin')

def uf(m, ns, name):
    for i, u in enumerate(m['ufuncs']):
        if u and u[0] == 'a' and u[1]['name'] == name and u[1].get('ns') == ns: return i
    return None

def need_uf(m, ns, name):
    i = uf(m, ns, name)
    if i is None:
        for src in [LED] + [asf.load('/home/claude/hubx/Hub_000_%s.bin' % r) for r in ('DIT', 'KAI', 'SEO')]:
            j = uf(src, ns, name)
            if j is not None:
                m['ufuncs'].append(copy.deepcopy(src['ufuncs'][j])); return len(m['ufuncs']) - 1
        raise SystemExit('no ufunc %s::%s' % (ns, name))
    return i

def bind(m, name, nparams):
    hits = [i for i, (f, s) in enumerate(m['binds']) if f['name'] == name and len(f['params']) == nparams]
    assert len(hits) == 1, (name, hits); return hits[0]

def callname(m, ins):
    if NAME[ins[0]] == 'CALLSYS': u = m['ufuncs'][ins[1]][1]; return u.get('ns', b'').decode() + '::' + u['name'].decode()
    if NAME[ins[0]] == 'CALLBND': return 'bind:' + m['binds'][ins[1]][0]['name'].decode()
    return None

def kept_calls(m, f):
    """the kept calls of the original function, with their constant arguments"""
    out = []; bc = f['bc']
    for k, ins in enumerate(bc):
        n = callname(m, ins)
        if n not in ('hub::ui::GainGoldFund', 'bind:RunItemGainCount', 'event::NoticeNewAction', 'hub::EntryFlag'): continue
        args = []
        for j in range(k - 1, max(k - 14, 0), -1):
            p = bc[j]
            if NAME[p[0]] == 'SUSPEND': break
            if NAME[p[0]] == 'PGA': args.append(m['ustrings'][p[1] // 2].decode())
            if NAME[p[0]] == 'PshC4': args.append(p[1])
            if NAME[p[0]] == 'SetV1': args.append(bool(p[2]))
        out.append((n.split(':')[-1], tuple(args)))
    return out

def str_template(m):
    """the module's own sequence for passing a string constant by value: PSF a, PGA, PSF b, CALLSYS beh0, PSF b, ALLOC t f,
    PSF b, CALLSYS beh2, VAR a, GETOBJ 0"""
    for f in m['funcs']:
        bc = f['bc']
        for k in range(len(bc) - 10):
            s = bc[k:k + 10]
            if [NAME[x[0]] for x in s] == ['PSF', 'PGA', 'PSF', 'CALLSYS', 'PSF', 'ALLOC', 'PSF', 'CALLSYS', 'VAR', 'GETOBJ'] and s[9] == [OP['GETOBJ'], 0]:
                c0, c1 = s[3][1], s[7][1]
                assert m['ufuncs'][c0][1]['name'] == b'$beh0' and m['ufuncs'][c1][1]['name'] == b'$beh2'
                return c0, s[5][1:], c1
    raise SystemExit('no string template')

def build(route, jobs):
    src = '/home/claude/hubx/Hub_000_%s.bin' % route
    raw0 = open(src, 'rb').read(); assert asf.dump(asf.load(src)) == raw0
    m = asf.load(src); assert m['nodebug'] == 1
    def S(t):
        b = t.encode()
        if b not in m['ustrings']: m['ustrings'].append(b)
        return m['ustrings'].index(b) * 2
    c0, alloc, c1 = str_template(m)
    SYN = need_uf(m, b'hub::talk', b'ShowYesNoDialog'); ISYN = need_uf(m, b'hub::talk', b'IsYesNoDialogResult')
    RJ = need_uf(m, b'hub', b'ReserveJumpNextTimeline')
    EV_START = bind(m, b'EventStart', 0); EV_END = bind(m, b'EventEnd', 0)
    done = []
    for n, (entry, ref, expect, keep) in enumerate(jobs):
        fs = [f for f in m['funcs'] if f['name'] == entry.encode()]; assert len(fs) == 1, entry; f = fs[0]
        rf = [x for x in m['funcs'] if x['name'] == ref.encode()][0]
        got = kept_calls(m, rf)
        assert got == expect, (route, ref, got)
        # skip function
        bc = [[OP['SUSPEND']]]; ovi = []
        for name, args in keep:
            if name == 'GainGoldFund':
                bc += [[OP['PshC4'], args[0]], [OP['CALLSYS'], need_uf(m, b'hub::ui', b'GainGoldFund')], [OP['SUSPEND']]]
            elif name == 'RunItemGainCount':
                item, count = args
                bc += [[OP['PshC4'], count], [OP['PSF'], 8], [OP['PGA'], S(item)], [OP['PSF'], 4], [OP['CALLSYS'], c0]]
                ovi.append((len(bc), 4, 1))
                bc += [[OP['PSF'], 4], [OP['ALLOC']] + list(alloc), [OP['PSF'], 4], [OP['CALLSYS'], c1]]
                ovi.append((len(bc), 4, 0))
                bc += [[OP['VAR'], 8], [OP['GETOBJ'], 0], [OP['CALLBND'], bind(m, b'RunItemGainCount', 2)], [OP['SUSPEND']]]
            elif name == 'NoticeNewAction':
                bc += [[OP['PGA'], S(args[0])], [OP['CALLSYS'], need_uf(m, b'event', b'NoticeNewAction')], [OP['SUSPEND']]]
            elif name == 'EntryFlag':
                flag, on = args
                bc += [[OP['SetV1'], 12, int(on)], [OP['PshV4'], 12], [OP['PGA'], S(flag)], [OP['CALLSYS'], need_uf(m, b'hub', b'EntryFlag')], [OP['SUSPEND']]]
            else: raise SystemExit(name)
        bc += [[OP['CALLSYS'], RJ], [OP['SUSPEND']], [OP['RET'], 0]]
        sig = {'name': ('FWSkipTut_%d' % n).encode(), 'ret': VOID, 'params': [], 'inout': [], 'ftype': 1, 'defargs': [], 'obj': None, 'ns': b''}
        nf = dict(sig); nf.update({'bits': 8, 'bc': bc, 'vspace': 16, 'ovt': [(('o', b'string', b''), 8), (('o', b'string', b''), 4)], 'onheap': 1, 'ovi': ovi})
        m['funcs'].append(nf); m['gfuncs'].append(nf); m['ufuncs'].append(('m', dict(sig))); FW = len(m['ufuncs']) - 1
        # prompt in the entry function
        b0 = f['bc']
        assert b0[0] == [OP['SUSPEND']] and b0[1] == [OP['CALLBND'], EV_START] and b0[2] == [OP['SUSPEND']], (entry, b0[:3])
        for k, ins in enumerate(b0):
            if ins[0] in JUMPS:
                t = k + 1 + ins[1]; assert (k < 3) == (t < 3) or t == 3 and k < 3, (entry, k, t)
        ins3 = [[OP['PGA'], S('')], [OP['PGA'], S(MID)], [OP['CALLSYS'], SYN], [OP['SUSPEND']],
                [OP['CALLSYS'], ISYN], [OP['JLowZ'], 4], [OP['CALL'], FW], [OP['CALLBND'], EV_END], [OP['SUSPEND']], [OP['RET'], 0]]
        f['bc'] = b0[:3] + ins3 + b0[3:]
        f['ovi'] = [(p + len(ins3) if p >= 3 else p, a, c) for p, a, c in f['ovi']]
        done.append((entry, keep))
    raw = asf.dump(m)
    tmp = '/tmp/claude-1000/tutskip_%s.bin' % route; os.makedirs('/tmp/claude-1000', exist_ok=True)
    open(tmp, 'wb').write(raw); m2 = asf.load(tmp); assert asf.dump(m2) == raw and len(m2['funcs']) == len(m['funcs'])
    for entry, _ in done:
        g = [x for x in m2['funcs'] if x['name'] == entry.encode()][0]; assert g['bc'][5] == [OP['CALLSYS'], SYN]
    open(R + 'Script/hub/Hub_000_%s.bin.zst' % route, 'wb').write(C.compress(raw))
    print(route, 'functions', len(m['funcs']), 'size', len(raw0), '->', len(raw), done)

G = ('GainGoldFund', (300,))
ARENA = ([G, ('EntryFlag', ('施設チュートリアル_Hur', True)), G, ('EntryFlag', ('施設チュートリアル_Hur', False))], [G])
EXAM = ([('RunItemGainCount', ('下級資格手形', 1)), ('EntryFlag', ('禁止_転職', False))],) * 2
NONE = ([], [])
BOOST = ([('RunItemGainCount', ('魔響石', 40)), ('NoticeNewAction', ('戦技強化',))],) * 2
TEACH = ([('RunItemGainCount', ('魔響石', 50)), ('NoticeNewAction', ('伝授',))],) * 2
os.makedirs(R + 'Script/hub', exist_ok=True)
for route, tg, ex in (('DIT', 'TG12', '_m01'), ('KAI', 'TG11', '_m02'), ('SEO', 'TG13', '_m02'), ('LED', 'TG14', '_m02')):
    P = 'MID_LGV_1%s_%s_' % (route, tg)
    end108 = {'DIT': '108_m02', 'KAI': '108_m02', 'SEO': '108_m03', 'LED': '108_m03'}[route]
    end106 = {'DIT': '106_m04', 'KAI': '106_m05', 'SEO': '106_m05', 'LED': '106_m04'}[route]
    jobs = [(P + '108_m01', P + end108) + ARENA, (P + '109' + ex, P + '109' + ex) + EXAM, (P + '106_m01', P + end106) + NONE]
    if route == 'DIT': jobs += [(P + '002_m01', P + '002_m06') + BOOST, (P + '004_m01', P + '004_m02') + TEACH]
    build(route, jobs)
for lang in ('USen', 'CNzh'):
    bk = BK + 'System_Hub.%s.msbt.zst' % lang
    if not os.path.exists(bk): shutil.copy(UPD + 'Msg/%s/System_Hub.msbt.zst' % lang, bk)
    M, raw = msbtx.load(bk); assert M.encode() == raw, lang
    t = TEXT[lang]; assert len(t) <= (55 if lang == 'USen' else 24)
    M.add(MID, (t + '\x00').encode(), 'MID_ClassTrialMenu_ChangeConfirm')
    out = R + 'Msg/%s/System_Hub.msbt.zst' % lang; open(out, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(out); assert M2.texts[M2.labels[MID]] == (t + '\x00').encode() and len(M2.labels) == len(M.labels)
    print(lang, 'System_Hub +', MID, repr(t), 'labels', len(M2.labels))
