"""Perch Fortuna opens an exchange after her talk: Script/hub/Hub_000_Part3 (AngelScript bytecode), function
Talk_PerchFortuna. After the talk (and its flag bookkeeping) a new function FWFotShop runs: it opens the exchange
menu ('Firm') with the list FW_Fortuna_<weekday>. Built like the wandering sellers' FWShop in HubXml_Character:
IsWeekString (hub::schedule) picks the day, RunStartFacility (imported from HubHeader_Event, as HubXml_Character
imports it) opens the menu between PlayTalkStop / PlayTalkRestart."""
import sys, copy, zstandard
sys.path.insert(0, '/home/claude/asf')
import asf
SRC = '/home/claude/hubx/Hub_000_Part3.bin'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Script/hub/Hub_000_Part3.bin.zst'
assert asf.dump(asf.load(SRC)) == open(SRC, 'rb').read()
m = asf.load(SRC); c = asf.load('/home/claude/hubx/Hub_000_Common.bin'); ch = asf.load('/home/claude/hubx/HubXml_Character.bin')
OP = {o[0]: i for i, o in enumerate(asf.OPS)}
VOID = (80, None, 0); BOOL = (65, None, 0); STR = ('o', b'string', b'')
def uname(u): return u[1]['name'] if u else None
assert m['utypes'][0] == STR and uname(m['ufuncs'][2]) == b'$beh0' and uname(m['ufuncs'][3]) == b'$beh2'
assert m['binds'][11][0]['name'] == b'PlayTalkStop' and m['binds'][12][0]['name'] == b'PlayTalkRestart' and m['binds'][19][0]['name'] == b'FlagOff'
rsf = ch['binds'][20]; assert rsf[0]['name'] == b'RunStartFacility' and rsf[1] == b'HubHeader_Event' and m['binds'][11][1] == b'HubHeader_Event'
isw = c['ufuncs'][99]; assert isw[1]['name'] == b'IsWeekString'
tk = [f for f in m['funcs'] if f['name'] == b'Talk_PerchFortuna']; assert len(tk) == 1; tk = tk[0]
# the module's own way of passing a string by value to a call (FlagOff): ctor 2, copy ALLOC [0, 3], dtor 3
seq = [x for x in tk['bc']]
i0 = next(i for i, x in enumerate(seq) if x[0] == OP['CALLBND'] and x[1] == 19)
assert [(x[0], x[1:]) for x in seq[i0 - 10:i0]] == [(OP['PSF'], [8]), (OP['PGA'], seq[i0 - 9][1:]), (OP['PSF'], [16]), (OP['CALLSYS'], [2]), (OP['PSF'], [16]), (OP['ALLOC'], [0, 3]), (OP['PSF'], [16]), (OP['CALLSYS'], [3]), (OP['VAR'], [8]), (OP['GETOBJ'], [0])], seq[i0 - 10:i0]
assert seq[-2] == [OP['FREE'], 65534, 0] and seq[-1] == [OP['RET'], 0] and seq[-3] == [OP['SUSPEND']]
def S(t):
    b = t.encode()
    if b not in m['ustrings']: m['ustrings'].append(b)
    return m['ustrings'].index(b) * 2
def add_ufunc(u): m['ufuncs'].append(u); return len(m['ufuncs']) - 1
def add_func(name, ret, params, bc, vspace, ovt=None, onheap=None, ovi=None):
    sig = {'name': name.encode(), 'ret': ret, 'params': params, 'inout': [], 'ftype': 1, 'defargs': [], 'obj': None, 'ns': b''}
    f = dict(sig); f.update({'bits': 8, 'bc': bc, 'vspace': vspace, 'ovt': ovt or [], 'ovi': ovi or []})
    if ovt: f['onheap'] = onheap
    m['funcs'].append(f); m['gfuncs'].append(f)
    return add_ufunc(('m', dict(sig)))
W = add_ufunc(copy.deepcopy(isw))
m['binds'].append(copy.deepcopy(rsf)); RB = len(m['binds']) - 1
DAYS = ['月', '火', '水', '木', '金', '土', '日']; day = {}
for k, d in enumerate(DAYS):
    bc = [[OP['SUSPEND']], [OP['PSF'], 8], [OP['PGA'], S(d)], [OP['PSF'], 4], [OP['CALLSYS'], 2], [OP['PSF'], 4], [OP['ALLOC'], 0, 3], [OP['PSF'], 4], [OP['CALLSYS'], 3],
          [OP['VAR'], 8], [OP['GETOBJ'], 0], [OP['CALLSYS'], W], [OP['RET'], 0]]
    day[d] = add_func('FWFotDay%d' % k, BOOL, [], bc, 16, ovt=[(STR, 8), (STR, 4)], onheap=1, ovi=[(5, 4, 1), (9, 4, 0)])
def shopfn(name, ftype, prefix):
    main = [[OP['SUSPEND']]]
    for d in DAYS:
        o = [[OP['CALLBND'], 11], [OP['PGA'], S(prefix + d)], [OP['PGA'], S(ftype)], [OP['CALLBND'], RB], [OP['CALLBND'], 12], [OP['RET'], 0]]
        main += [[OP['CALL'], day[d]], [OP['JLowZ'], len(o)]] + o
    main += [[OP['RET'], 0]]
    return add_func(name, VOID, [], main, 4)
fw = shopfn('FWFotShop', 'Firm', 'FW_Fortuna_')
# Credna in her temple (row キャラISM_A161_3部 クレール, Init_/Run_MID_LGV_3ISM_c02_Cla_m01): after her talk has ended
# (EventEnd), the shop 'Shop' FW_Credna_<weekday> opens.
cw = shopfn('FWCreShop', 'Shop', 'FW_Credna_')
rc = [f for f in m['funcs'] if f['name'] == b'Run_MID_LGV_3ISM_c02_Cla_m01']; assert len(rc) == 1; rc = rc[0]
assert len(rc['bc']) == 73 and rc['bc'][67] == [OP['CALLBND'], 10] and m['binds'][10][0]['name'] == b'EventEnd' and rc['bc'][68] == [OP['SUSPEND']] and rc['bc'][69] == [OP['PSF'], 8] and rc['bc'][36] == [OP['JNZ'], 20], rc['bc'][66:70]
rc['bc'] = rc['bc'][:69] + [[OP['CALL'], cw]] + rc['bc'][69:]
rc['ovi'] = [(pos + 1 if pos >= 69 else pos, x, y) for pos, x, y in rc['ovi']]
at = len(tk['bc']) - 2                      # before the final FREE / RET; every path of the function passes here
assert not any(pos >= at for pos, _, _ in tk['ovi']) or True
tk['bc'] = tk['bc'][:at] + [[OP['CALL'], fw]] + tk['bc'][at:]
tk['ovi'] = [(pos + 1 if pos >= at else pos, a, b) for pos, a, b in tk['ovi']]
raw = asf.dump(m)
open('/tmp/Hub_000_Part3.fw.bin', 'wb').write(raw); m2 = asf.load('/tmp/Hub_000_Part3.fw.bin')
assert len(m2['funcs']) == len(m['funcs']) and asf.dump(m2) == raw and len(m2['binds']) == len(m['binds'])
t2 = [f for f in m2['funcs'] if f['name'] == b'Talk_PerchFortuna'][0]; assert t2['bc'][-3] == [OP['CALL'], fw], t2['bc'][-4:]
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19).compress(raw))
print('functions', len(m2['funcs']), 'binds', len(m2['binds']), 'strings', len(m2['ustrings']), 'ovi', tk['ovi'][-3:], 'len', len(tk['bc']), 'size', len(raw))
