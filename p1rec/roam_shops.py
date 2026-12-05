"""Roaming sellers open their shop (and Bonaventure the sortie-planning menu, any Part): Script/hub/HubXml_Character (AngelScript bytecode). BasicTalk (the talk every
free-roaming unit uses) now calls a new function FWShop(hash) after the talk. FWShop: only in Part 3 Dagsion (the
Part 3 tool-shop clerk 道具屋 must be present); if the unit talked to is one of the twelve sellers, opens that seller's
shop list (the weekday list for rotating sellers, via hub::schedule::IsWeekString)."""
import sys, json, zstandard, copy
sys.path.insert(0, '/home/claude/asf')
import asf
SRC = '/home/claude/hubx/HubXml_Character.bin'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Script/hub/HubXml_Character.bin.zst'
m = asf.load(SRC); c = asf.load('/home/claude/hubx/Hub_000_Common.bin')
OP = {o[0]: i for i, o in enumerate(asf.OPS)}
VOID = (80, None, 0); BOOL = (65, None, 0); U64 = (78, None, 0); STR = ('o', b'string', b''); CH = ('o', b'CharacterHandle', b'hub::character')
def uname(u): return u[1]['name'] if u else None
def uidx(name, ns=None, obj=None):
    r = [i for i, u in enumerate(m['ufuncs']) if u and u[1]['name'] == name and (ns is None or u[1].get('ns') == ns) and (obj is None or (u[1].get('obj') and u[1]['obj'][1] == obj))]
    return r
# indices used by the template code, checked against the functions they were read from
assert uname(m['ufuncs'][131]) == b'TryGetHandleLabel' and uname(m['ufuncs'][40]) == b'IsValid' and uname(m['ufuncs'][25]) == b'GetGlobalHash'
assert uname(m['ufuncs'][4]) == b'$beh2' and m['ufuncs'][4][1]['obj'][1] == b'CharacterHandle' and uname(m['ufuncs'][6]) == b'$beh0' and uname(m['ufuncs'][7]) == b'$beh2'
assert m['utypes'][0] == CH and m['utypes'][1] == STR
assert m['binds'][10][0]['name'] == b'PlayTalkStop' and m['binds'][11][0]['name'] == b'PlayTalkRestart' and m['binds'][20][0]['name'] == b'RunStartFacility' and m['binds'][27][0]['name'] == b'BasicTalkAccess'
bt = [f for f in m['funcs'] if f['name'] == b'BasicTalk']; assert len(bt) == 1; bt = bt[0]
assert bt['bc'] == [[63], [142, 4, 1], [3, 4], [4, 8], [48, 65534], [64, 1, 7], [100, 8], [179, 0], [68, 2], [62, 27], [63], [65, 65534, 1], [10, 0]]
gt = m['funcs'][20]; assert gt['name'] == b'GroupTalk' and gt['vspace'] == 32
isw = c['ufuncs'][99]; assert isw[1]['name'] == b'IsWeekString'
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
DAYS = ['月', '火', '水', '木', '金', '土', '日']
day = {}
for k, d in enumerate(DAYS):
    bc = [[OP['SUSPEND']], [OP['PSF'], 8], [OP['PGA'], S(d)], [OP['PSF'], 4], [OP['CALLSYS'], 6], [OP['PSF'], 4], [OP['ALLOC'], 1, 7], [OP['PSF'], 4], [OP['CALLSYS'], 7],
          [OP['VAR'], 8], [OP['GETOBJ'], 0], [OP['CALLSYS'], W], [OP['RET'], 0]]
    day[d] = add_func('FWDay%d' % k, BOOL, [], bc, 16, ovt=[(STR, 8), (STR, 4)], onheap=1, ovi=[(5, 4, 1), (9, 4, 0)])
def hashfn(name, label):
    bc = [[OP['SUSPEND']], [OP['PGA'], S(label)], [OP['PSF'], 8], [OP['CALLSYS'], 131], [OP['PSF'], 8], [OP['CALLSYS'], 40], [OP['JLowZ'], 10],
          [OP['PSF'], 12], [OP['PSF'], 8], [OP['ALLOC'], 0, 1], [OP['PSF'], 8], [OP['CALLSYS'], 4], [OP['VAR'], 12], [OP['GETOBJ'], 0], [OP['CALLSYS'], 25],
          [OP['CpyRtoV8'], 16], [OP['JMP'], 3],
          [OP['PSF'], 8], [OP['CALLSYS'], 4], [OP['SetV8'], 16, 0],
          [OP['CpyVtoR8'], 16], [OP['RET'], 0]]
    return add_func(name, U64, [], bc, gt['vspace'], ovt=copy.deepcopy(gt['ovt']), onheap=gt['onheap'], ovi=[(4, 8, 1), (12, 8, 0)])
SELL = [('カイ', 'FW_Cai', True), ('セオドラ', 'FW_Theodora', True), ('ディートリヒ', 'FW_Dietrich', True), ('ファビオ', 'FW_Fabio', False), ('エスメラルダ', 'FW_Esmeralda', True),
        ('レダ', 'FW_Leda', True), ('タリムーン', 'FW_Talimun', True), ('アナトリア', 'FW_Anatolia', True), ('ティアラ', 'FW_Tialla', False), ('クレール', 'FW_Credna', True),
        ('マジーデ', 'FW_Majide', True), ('ムウ', 'FW_Mu', True), ('オルヘル', 'FW_Orchel', False), ('アンナ', 'FW_Anna', True)]
guard = hashfn('FWHGuard', '道具屋')
def openshop(ftype, arg):
    return [[OP['CALLBND'], 10], [OP['PGA'], S(arg)], [OP['PGA'], S(ftype)], [OP['CALLBND'], 20], [OP['CALLBND'], 11], [OP['RET'], 0]]
blocks = []
for n, (label, shop, rot) in enumerate(SELL):
    h = hashfn('FWH%d' % n, label)
    if shop is None: body = openshop('LegionShop', '')
    elif not rot: body = openshop('Firm' if shop in ('FW_Tialla', 'FW_Anatolia', 'FW_Dietrich', 'FW_Orchel') else 'Shop', shop)
    else:
        body = []
        for d in DAYS:
            o = openshop('Firm' if shop in ('FW_Dietrich', 'FW_Anatolia') else 'Shop', shop + '_' + d)
            body += [[OP['CALL'], day[d]], [OP['JLowZ'], len(o)]] + o
        body += [[OP['RET'], 0]]
    blocks.append([[OP['CALL'], h], [OP['CpyRtoV8'], 2], [OP['CMPu64'], 2, 0], [OP['JNZ'], len(body)]] + body)
# Bonaventure (owner 2026-11-30): wherever he wanders, in every Part, his talk opens the sortie-planning menu
# (Training Drills / Group Drills), as his own rows do with 施設開始拡張 [月会話, SortiePlan, '']. Checked before the
# Part 3 guard. TalkFacilityArg (his own rows) calls BasicTalkAccess directly, not BasicTalk, so it does not run twice.
hb = hashfn('FWHBon', 'ボナパルテ'); bb = openshop('SortiePlan', '')
bona = [[OP['CALL'], hb], [OP['CpyRtoV8'], 2], [OP['CMPu64'], 2, 0], [OP['JNZ'], len(bb)]] + bb
main = [[OP['SUSPEND']]] + bona + [[OP['CALL'], guard], [OP['CpyRtoV8'], 2], [OP['SetV8'], 4, 0], [OP['CMPu64'], 2, 4]]
rest = [x for b in blocks for x in b] + [[OP['RET'], 0]]
main += [[OP['JZ'], len(rest) - 1]] + rest
fw = add_func('FWShop', VOID, [U64], main, 4)
bt['bc'] = bt['bc'][:10] + [[OP['PshV8'], 0], [OP['CALL'], fw]] + bt['bc'][10:]
# Group talks (owner 2026-11-30: in March the base game puts Bonaventure in a pair talk with Tobias, row
# キャラ_A1_1部_Vペア月会話, script グループ会話 -> GroupTalk, which never reaches BasicTalk). Every GroupTalk overload now
# calls FWBon(hash) right after GroupTalkAccess: talking to Bonaventure plays the pair talk, then opens his drill menu;
# talking to the other member changes nothing. FWBon holds only the Bonaventure block (no seller shops on group talks).
fwb = add_func('FWBon', VOID, [U64], [[OP['SUSPEND']]] + bona + [[OP['RET'], 0]], 4)
gts = [f for f in m['funcs'] if f['name'] == b'GroupTalk']; assert len(gts) == 4
GTA = [i for i, b_ in enumerate(m['binds']) if b_[0]['name'] == b'GroupTalkAccess']; assert len(GTA) == 1
for g in gts:
    at = [j for j, ins in enumerate(g['bc']) if ins[0] == OP['CALLBND'] and ins[1] == GTA[0]]; assert len(at) == 1
    assert not any(OPN in ('JMP',) for OPN in [])
    assert all(asf.OPS[ins[0]][0] not in ('JMP', 'JZ', 'JNZ', 'JLowZ', 'JLowNZ', 'JS', 'JNS', 'JP', 'JNP') for ins in g['bc']), 'jump in GroupTalk'
    g['bc'] = g['bc'][:at[0] + 1] + [[OP['PshV8'], 0], [OP['CALL'], fwb]] + g['bc'][at[0] + 1:]
# Owner 2026-12-05: Kalla still stands up on her throne after accepting a gift / forming a bond (throne_sit_fix.py made the
# throne rows 固定アニメ再生 IdleSitLoop = SetFixedScriptAnim(true) + SetIdleMotionAtRandomFrame). Traced: the fixed flag
# (character +0xB8 bit 0x80, set only by 0xCF3500) is read by IsIdleForAnimation (0xCE95A0); the gift runs natively
# (TalkSelectGiftSeqProc, reaction talk::Seq 0x1025660) and returns her to the plain idle. Fix (reasoned, NOT traced: that
# the gift sequence has ended when BasicTalkAccess returns, as the seller shops already assume): BasicTalk also calls
# FWSit(hash) after FWShop; if the unit talked to is the one placed by row 玉座カーラ / 玉座マーズ, SetIdleMotionAtRandomFrame
# (hash, "IdleSitLoop") again (the script function the row command itself uses).
assert uname(m['ufuncs'][126]) == b'SetIdleMotionAtRandomFrame' and m['ufuncs'][126][1]['params'] == [(78, None, 0), (5, STR, 0)]
sitbc = [[OP['SUSPEND']], [OP['PSF'], 8], [OP['PGA'], S('IdleSitLoop')], [OP['PSF'], 4], [OP['CALLSYS'], 6], [OP['PSF'], 4], [OP['ALLOC'], 1, 7],
         [OP['PSF'], 4], [OP['CALLSYS'], 7], [OP['VAR'], 8], [OP['PshV8'], 0], [OP['GETOBJ'], 2], [OP['CALL'], 126], [OP['RET'], 0]]
sitanim = add_func('FWSitAnim', VOID, [U64], sitbc, 16, ovt=[(STR, 8), (STR, 4)], onheap=1, ovi=[(5, 4, 1), (9, 4, 0)])
sit = [[OP['SUSPEND']]]
for n, lab in enumerate(['玉座カーラ', '玉座マーズ']):
    h = hashfn('FWHThr%d' % n, lab); call = [[OP['PshV8'], 0], [OP['CALL'], sitanim]]
    sit += [[OP['CALL'], h], [OP['CpyRtoV8'], 2], [OP['CMPu64'], 2, 0], [OP['JNZ'], len(call)]] + call
sit += [[OP['RET'], 0]]
fwsit = add_func('FWSit', VOID, [U64], sit, 4)
at = [j for j, ins in enumerate(bt['bc']) if ins == [OP['CALL'], fw]]; assert len(at) == 1
bt['bc'] = bt['bc'][:at[0] + 1] + [[OP['PshV8'], 0], [OP['CALL'], fwsit]] + bt['bc'][at[0] + 1:]
raw = asf.dump(m)
chk = asf.load.__call__  # reload through a temp file to prove the result parses
open('/tmp/HubXml_Character.fw.bin', 'wb').write(raw); m2 = asf.load('/tmp/HubXml_Character.fw.bin')
assert len(m2['funcs']) == len(m['funcs']) and asf.dump(m2) == raw
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19).compress(raw))
print('functions', len(m2['funcs']), 'strings', len(m2['ustrings']), 'FWShop instructions', len(main), 'size', len(raw))
