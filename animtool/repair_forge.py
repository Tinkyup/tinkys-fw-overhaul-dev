"""Blacksmith "Repair" map gesture: the event clip ForgeIronLoop (anvil hammering) turned into a one-shot AB clip.

Output (owner 2026-12-10, picked "Copy ForgeIronLoop in"):
  AB_342MA_W3_Dance  <- AE_999M_ForgeIronLoop, source frames 170-665 (3 hammer strokes), 400 frames
  AB_342FA_W3_Dance  <- AE_999F_ForgeIronLoop, source frames   0-430 (3 hammer strokes), 400 frames
The AnimSet rows AB_342MA_W3 / AB_342FA_W3 point their (otherwise unused) "Dance" column at these, and the Repair
skill's BMAPモーション = "Dance" (those table edits are done separately).

One-shot like the vanilla map gesture AB_999MA_W0_Command: FSKA loop flag off (0x1200, not 0x04001200), same
event-file layout (m_isLoop false, Signal_RootMoved / DenyAutoGen / Facial / Sound / B_Cancel, Command's user data).
Pose: every skeleton bone from the forge clip, time-scaled into the window, cross-faded over BLEND frames at both
ends to the Blacksmith's own axe stance (AB_342xA_W3_IdleLoop frame 0) so it starts and ends without a pop.
Locators the game hangs things on (left weapon, shields, quiver, bird, centre, cameras, reserve) stay at the idle's
values the whole clip. Loc_L_Shield2 is not in the AE skeleton. Loc_R_Weapon follows the forge clip (the hammer grip
the forge scene uses for its hammer EV_064), cross-faded from/to the idle's like the bones (owner 2026-12-10 chose a
real hammer during Repair; the hand-model swap itself is separate exefs work). --axe-grip keeps the idle's
Loc_R_Weapon instead (the first build, commit 8f4ee75).
Sounds and faces: the forge clip's own (SE_ACT_<LD/MB>_Emote_Forge_Iron per strike for the man,
SE_EVT_Lou_Set_C_Hammer_Hit_Shuffle for the woman, cloth rustles, expressions), retimed to the new clip.
Command's Signal_Voice "Strategy" (the command shout) is left out.
File: the dancer's AB_380xA_W0_Dance is the base (same 107/109 bones in the same order, same name length, one
FSKA, loop flag off); its records, string table and layout are reused, every curve is rebaked (one key per frame),
all names follow the new clip name, relocation table rebuilt.
usage: python3 repair_forge.py <out dir> [--axe-grip]   (writes AB_342MA_W3_Dance.bfres.zst and AB_342FA_W3_Dance.bfres.zst)"""
import sys, os, re, math, struct, zstandard
sys.path.insert(0, '/home/claude/animtool')
import numpy as np
from bfres import load, fskas, rlt, ext_files, u32, u64
from crit_jump import comps, e2q, q2m, slerp, m2e, smooth
from bake_clip import entry

GAME = '/mnt/user-data/uploads/131072/romfs/Animation/'
TGT = (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28)
KEEP_IDLE = re.compile(r'^Loc_L_(Weapon|Shield2?)$|^Loc_R_Shield$|^Loc_C_Quiver$|^Loc_R_Bird$|^Loc_C_Center$|^Loc_C_GradationTop$|Camera|^Loc_Reserve')
BLEND = 36
JOBS = {
    'M': dict(src=0, s0=170, s1=665, L=400, base='AB/380MA/W0/AB_380MA_W0_Dance', idle='AB/342MA/W3/AB_342MA_W3_IdleLoop',
              forge='AE/999M/AE_999M_ForgeIronLoop', cmd='AB/999MA/W0/AB_999MA_W0_Command', name='AB_342MA_W3_Dance',
              deny=True),
    'F': dict(src=0, s0=0, s1=430, L=400, base='AB/380FA/W0/AB_380FA_W0_Dance', idle='AB/342FA/W3/AB_342FA_W3_IdleLoop',
              forge='AE/999F/AE_999F_ForgeIronLoop', cmd='AB/999FA/W0/AB_999FA_W0_Command', name='AB_342FA_W3_Dance',
              deny=False),
}

def tracks(J):
    I = load(GAME + J['idle'] + '.bfres.zst'); G = load(GAME + J['forge'] + '.bfres.zst'); B = load(GAME + J['base'] + '.bfres.zst')
    ib = {b.name: b for b in fskas(I)[0].bones}; gb = {b.name: b for b in fskas(G)[0].bones}
    L, s0, s1 = J['L'], J['s0'], J['s1']; k = (s1 - s0) / L
    def w_idle(f): return max(1 - smooth(f / BLEND), smooth((f - (L - BLEND)) / BLEND))
    out = {}; info = {'missing_in_forge': [], 'kept_idle': []}
    for b in fskas(B)[0].bones:
        n = b.name; c0 = comps(I, ib[n], 0); q0 = e2q(c0[0x20], c0[0x24], c0[0x28])
        idle_only = bool(KEEP_IDLE.search(n)) or n not in gb
        if n not in gb: info['missing_in_forge'].append(n)
        elif idle_only: info['kept_idle'].append(n)
        S = {t: [] for t in TGT}; prev = None
        for f in range(L + 1):
            if idle_only: v = c0; q = q0
            else:
                c1 = comps(G, gb[n], s0 + k * f); w = w_idle(f)
                v = {t: w * c0[t] + (1 - w) * c1[t] for t in TGT}
                q = slerp(e2q(c1[0x20], c1[0x24], c1[0x28]), q0, w)
            e = m2e(q2m(q), prev if prev else (c0[0x20], c0[0x24], c0[0x28])); prev = e
            for t in TGT[:6]: S[t].append(v[t])
            for t, x in zip((0x20, 0x24, 0x28), e): S[t].append(x)
        out[n] = S
    return out, info, G, k

def event_json(J, G, k):
    L, s0 = J['L'], J['s0']
    cmd = load(GAME + J['cmd'] + '.bfres.zst'); ct = [cmd[o:o + s].decode() for _, o, s in ext_files(cmd) if b'm_duration' in cmd[o:o + s]][0]
    ud = re.search(r'"m_UserDataSize"\s*:\s*(\d+),\s*"m_pUserData":\[([^\]]*)\]', ct)
    gt = [G[o:o + s].decode() for _, o, s in ext_files(G) if b'm_duration' in G[o:o + s]][0]
    sig = []
    for m in re.finditer(r'"(Signal_\w+)"\s*:\s*\{([^{}]*)\}', gt):
        name, body = m.group(1), m.group(2); fr = float(re.search(r'"Frame"\s*:\s*([\d.]+)', body).group(1))
        if name not in ('Signal_Facial', 'Signal_Sound'): continue
        nf = (fr - s0) / k
        if 0 <= nf <= L: sig.append((round(nf, 1), name, re.sub(r'"Frame"\s*:\s*[\d.]+', '"Frame":%g' % round(nf, 1), body)))
    strikes = [f for f, n, b in sig if 'Forge_Iron' in b or 'Hammer_Hit' in b]
    sig.append((0.0, 'Signal_RootMoved', '"Frame":0,"XZ":[0,0,0,0]'))
    if J['deny']: sig.append((16.8, 'Signal_DenyAutoGen', '"Frame":16.8'))
    bc = round(min(L - BLEND, strikes[-1] + 30), 1); sig.append((bc, 'Signal_B_Cancel', '"Frame":%g' % bc))
    sig.sort(key=lambda x: x[0])
    def mini(body):   # strip whitespace outside strings
        o = []; ins = esc = False
        for ch in body:
            if ins:
                o.append(ch)
                if esc: esc = False
                elif ch == '\\': esc = True
                elif ch == '"': ins = False
            elif ch == '"': ins = True; o.append(ch)
            elif not ch.isspace(): o.append(ch)
        return ''.join(o)
    js = '{"m_name":"<noname>","m_duration":%d,"m_isLoop":false,"m_UserDataSize":%s,"m_pUserData":[%s]' % (L, ud.group(1), ud.group(2).replace(' ', '').replace('\n', ''))
    for f, n, b in sig: js += ',"%s":{%s}' % (n, mini(b))
    return js + '}', strikes, bc

def build1(base_path, out_path, old_name, new_name, rider, event_json):
    """bake_clip.build for a single-FSKA (infantry) clip: same record layout, one float key per frame"""
    assert len(old_name) == len(new_name)
    d = bytearray(load(base_path)); FS = fskas(d); assert len(FS) == 1
    assert u32(d, FS[0].o + 4) & 0x04000000 == 0          # base is not a looping clip
    P = d.find(b'_STR'); assert P > 0
    blob = bytearray(); newptrs = []
    def alloc(data, align=8):
        while len(blob) % align: blob.append(0)
        a = P + len(blob); blob.extend(data); return a
    patches = {}; fs = FS[0]; n = None
    for b in fs.bones:
        S = rider[b.name]; n = len(S[0x20]); e = entry(S, (b.flags >> 23) & 1); frames = [float(i) for i in range(n)]
        base_abs = alloc(struct.pack('<10f', *e['base'])); recs = []
        for t, vals in e['curves']:
            f_abs = alloc(struct.pack('<%df' % n, *frames)); co = []
            for i in range(n):
                v0 = vals[i]; v1 = vals[i + 1] if i + 1 < n else vals[i]; co += [v0, v1 - v0, 0.0, 0.0]
            k_abs = alloc(struct.pack('<%df' % len(co), *co))
            rec = struct.pack('<QQHHIfffff', f_abs, k_abs, 0, n, t, 0.0, frames[-1], 1.0, 0.0, vals[-1] - vals[0])
            recs.append(rec + b'\0' * (0x30 - len(rec)))
        cabs = 0
        if recs:
            while len(blob) % 8: blob.append(0)
            cabs = P + len(blob)
            for rec in recs:
                at = alloc(rec); newptrs += [at, at + 8]
        patches[b.o] = (cabs, base_abs, e['flags'], bytes([3, 6, len(recs), 7]))
    fr = n - 1
    while len(blob) % 0x100: blob.append(0)
    N = len(blob)
    rlt_off, secs, locs = rlt(d); exts = ext_files(d)
    for l in locs:
        v = u64(d, l)
        if v >= P: struct.pack_into('<Q', d, l, v + N)
    if u32(d, 0x10) >= P: struct.pack_into('<I', d, 0x10, u32(d, 0x10) + N)
    for o, (c, ba, fl, bg) in patches.items():
        struct.pack_into('<QQ', d, o + 8, c, ba); struct.pack_into('<I', d, o + 0x28, fl); d[o + 0x2c:o + 0x30] = bg
    nd = bytearray(bytes(d[:P]) + bytes(blob) + bytes(d[P:rlt_off]))
    fs2 = fskas(nd)[0]; run = 0
    for b in fs2.bones:
        struct.pack_into('<I', nd, b.o + 0x30, run); run += nd[b.o + 0x2e]
    struct.pack_into('<III', nd, fs2.o + 0x40, fr, run, run * 4 * (((fr + 9) // 2) * 2))
    room = secs[4]['size']
    for slot, off, sz in exts:
        off2 = off + N
        if b'm_duration' not in bytes(nd[off2:off2 + sz]): continue
        bb = event_json.encode()
        if len(bb) > room:
            assert off2 + room == len(nd), (off2, room, len(nd))
            room = (len(bb) + 0xff) & ~0xff; del nd[off2:]; nd.extend(bytes(room))
        nd[off2:off2 + room] = bb + b'\0' * (room - len(bb)); struct.pack_into('<I', nd, slot + 8, len(bb))
    secs[4]['size'] = room
    st = nd.find(b'_STR'); end = min(off for _, off, _ in exts) + N
    ob, nb = old_name.encode(), new_name.encode(); i = nd.find(ob, st, end); hits = 0
    while i >= 0:
        nd[i:i + len(nb)] = nb; hits += 1; i = nd.find(ob, i + len(nb), end)
    assert hits, old_name
    assert old_name.encode() not in bytes(nd)
    newlocs = sorted(set([l + N if l >= P else l for l in locs] + newptrs))
    sec4 = secs[4]['off'] + N
    main = [l for l in newlocs if u64(nd, l) < sec4]; tail = [l for l in newlocs if u64(nd, l) >= sec4]
    def entries(ls):
        out = []; i = 0
        while i < len(ls):
            j = i
            while j + 1 < len(ls) and ls[j + 1] == ls[j] + 8 and j + 1 - i < 255: j += 1
            out.append(struct.pack('<IHBB', ls[i], 1, j - i + 1, 0)); i = j + 1
        return out
    e0 = entries(main); e4 = entries(tail); str_end = secs[0]['size'] + N
    R = bytearray(b'_RLT' + struct.pack('<II', len(nd), 5) + b'\0' * 4)
    for off, size, idx, cnt in [(0, str_end, 0, len(e0)), (str_end, 0, len(e0), 0), (str_end, 0, len(e0), 0),
                                (str_end, 0, len(e0), 0), (sec4, secs[4]['size'], len(e0), len(e4))]:
        R += struct.pack('<QIIII', 0, off, size, idx, cnt)
    for e in e0 + e4: R += e
    out = nd + R
    struct.pack_into('<I', out, 0x18, len(nd)); struct.pack_into('<I', out, 0x1c, len(out))
    struct.pack_into('<H', out, 0x16, (P + N) & 0xffff)
    open(out_path, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(out)))
    return dict(size=len(out), inserted=N, frames=fr, hits=hits)

if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    if '--axe-grip' in sys.argv:   # first build: right-hand weapon locator kept at the Blacksmith idle's (axe grip)
        KEEP_IDLE = re.compile(r'^Loc_(L|R)_(Weapon|Shield2?)$|^Loc_C_Quiver$|^Loc_R_Bird$|^Loc_C_Center$|^Loc_C_GradationTop$|Camera|^Loc_Reserve')
    for s, J in JOBS.items():
        T, info, G, k = tracks(J); js, strikes, bc = event_json(J, G, k)
        r = build1(GAME + J['base'] + '.bfres.zst', os.path.join(OUT, J['name'] + '.bfres.zst'), J['base'].split('/')[-1], J['name'], T, js)
        print(J['name'], r, 'speed x%.3f' % k, 'strikes at', strikes, 'B_Cancel', bc, info)
