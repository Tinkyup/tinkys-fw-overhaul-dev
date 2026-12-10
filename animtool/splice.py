"""Splice an infantry upper-body animation onto a mounted rider clip (Switch BFRES v9, FSKA).

Base file = mounted clip (rider FSKA + mount FSKA + events). For every upper-body bone of the rider, the
bone animation (curves + base pose + flags) is replaced by the donor's, time-warped piecewise-linearly through
matching event anchors (Chant / Shoot / B_Cancel), so the donor's action lands on the base clip's timing.
New data is inserted before the string table; every pointer is shifted using the relocation table, which is
then rebuilt."""
import struct, re, sys, zstandard
sys.path.insert(0, '/home/claude/animtool')
from bfres import load, fskas, rlt, ext_files, events, u16, u32, u64

UPPER = ('Spine', 'Mant', 'Neck', 'LookEye', 'Head', 'LookAt', 'Bust', 'Clavicle', 'Arm', 'Shield', 'Elbow',
         'Hand', 'Finger', 'Weapon', 'Cape', 'ShoulderArmor')
FSIZE = {0: 4, 1: 2, 2: 1}            # frame type -> bytes
KSIZE = {0: 4, 1: 2, 2: 1}            # key type -> bytes
KELEM = {0: 4, 1: 2, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1}   # curve type -> values per key

def read_frames(d, c):
    o = c.frames_off; n = c.nkeys
    if c.ftype == 0: return list(struct.unpack_from('<%df' % n, d, o))
    if c.ftype == 1: return [v / 32.0 for v in struct.unpack_from('<%dh' % n, d, o)]
    return list(d[o:o + n])

def warper(anch_src, anch_dst):
    def w(f):
        for (a0, b0), (a1, b1) in zip(zip(anch_src, anch_dst), zip(anch_src[1:], anch_dst[1:])):
            if f <= a1 or (a1 == anch_src[-1]):
                return b0 + (f - a0) * (b1 - b0) / (a1 - a0)
        return anch_dst[-1]
    return w

def minify(t):
    out = []; ins = False; esc = False
    for ch in t:
        if ins:
            out.append(ch)
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == '"': ins = False
        elif ch == '"': ins = True; out.append(ch)
        elif not ch.isspace(): out.append(ch)
    return ''.join(out)

def _ev(d):
    e = events(d)
    if e: return e[0]
    return (float(u32(d, fskas(d)[0].o + 0x40)), [])   # no event file: length from the animation itself

def anchors(d_src, d_dst):
    (ds, ss), (dd, sd) = _ev(d_src), _ev(d_dst)
    S = dict((a, f) for a, f in ss); D = dict((a, f) for a, f in sd)
    src, dst = [0.0], [0.0]
    for k in ('Signal_Chant', 'Signal_Shoot', 'Signal_B_Cancel'):
        if k in S and k in D and S[k] > src[-1] and D[k] > dst[-1]:
            src.append(S[k]); dst.append(D[k])
    src.append(ds); dst.append(dd)
    return src, dst

def splice(base_path, donor_path, out_path, new_name, drop_particles=(), carry_particles=False, particle_donor=None, bake=None):
    d = bytearray(load(base_path)); g = load(donor_path)
    rider = fskas(d)[0]; donor = fskas(g)[0]
    asrc, adst = anchors(g, d); W = warper(asrc, adst)
    pd = load(particle_donor) if particle_donor else g
    PW = warper(*anchors(pd, d)) if particle_donor else W
    gb = {b.name: b for b in donor.bones}
    P = d.find(b'_STR'); assert P > 0
    blob = bytearray(); newptrs = []           # (abs location, abs target) for pointers inside the blob
    def alloc(data, align=8):
        while len(blob) % align: blob.append(0)
        a = P + len(blob); blob.extend(data); return a
    bone_patch = {}                            # bone record offset -> fields
    replaced = []
    for b in rider.bones:
        if bake and b.name in bake:
            # fully baked bone: per-frame linear segments, float keys
            bk = bake[b.name]
            base_abs = alloc(struct.pack('<10f', *bk['base']))
            recs = []
            for target, fr, vals in bk['curves']:
                f_abs = alloc(struct.pack('<%df' % len(fr), *fr))
                co = []
                for i in range(len(fr)):
                    v0 = vals[i]; v1 = vals[i + 1] if i + 1 < len(vals) else vals[i]
                    co += [v0, v1 - v0, 0.0, 0.0]
                k_abs = alloc(struct.pack('<%df' % len(co), *co))
                rec = struct.pack('<QQHHIfffff', f_abs, k_abs, 0, len(fr), target, fr[0], fr[-1], 1.0, 0.0, vals[-1] - vals[0])
                rec += b'\0' * (0x30 - len(rec))
                recs.append(rec)
            curves_abs = 0
            if recs:
                while len(blob) % 8: blob.append(0)
                curves_abs = P + len(blob)
                for rec in recs:
                    at = alloc(rec); newptrs += [at, at + 8]
            bone_patch[b.o] = dict(curves=curves_abs, base=base_abs, flags=bk['flags'],
                                   begins=bytes([3, 6, len(recs), 7]), ncurves=len(recs))
            replaced.append(b.name); continue
        if bake: continue
        if not any(k in b.name for k in UPPER) or 'Camera' in b.name or b.name not in gb: continue
        s = gb[b.name]
        # base pose bytes: scale 12, rotate 16, translate 12 (by donor base flags)
        bsz = (12 if s.flags & 8 else 0) + (16 if s.flags & 0x10 else 0) + (12 if s.flags & 0x20 else 0)
        base_abs = alloc(bytes(g[s.base_off:s.base_off + bsz])) if bsz else 0
        recs = []
        for c in s.curves:
            fr = [W(f) for f in read_frames(g, c)]
            f_abs = alloc(struct.pack('<%df' % len(fr), *fr))
            klen = c.nkeys * KELEM[c.ctype] * KSIZE[c.ktype]
            k_abs = alloc(bytes(g[c.keys_off:c.keys_off + klen]))
            recs.append((c, f_abs, k_abs))
        curves_abs = 0
        if recs:
            while len(blob) % 8: blob.append(0)
            curves_abs = P + len(blob)
            for c, f_abs, k_abs in recs:
                rec = bytearray(g[c.o:c.o + 0x30])
                struct.pack_into('<QQ', rec, 0, f_abs, k_abs)
                struct.pack_into('<H', rec, 0x10, c.flags & ~3)            # frames now float32
                struct.pack_into('<ff', rec, 0x18, W(c.start), W(c.end))
                at = alloc(bytes(rec)); newptrs += [at, at + 8]
        bone_patch[b.o] = dict(curves=curves_abs, base=base_abs, flags=s.flags,
                               begins=bytes(g[s.o + 0x2c:s.o + 0x30]), ncurves=s.ncurves)
        replaced.append(b.name)
    while len(blob) % 0x100: blob.append(0)
    N = len(blob)

    # --- shift the original file around the insertion point
    rlt_off, secs, locs = rlt(d)
    exts = ext_files(d)
    for l in locs:
        v = u64(d, l)
        if v >= P: struct.pack_into('<Q', d, l, v + N)
    if u32(d, 0x10) >= P: struct.pack_into('<I', d, 0x10, u32(d, 0x10) + N)
    # patch bone records (they lie before P, so their offsets don't move)
    for o, f in bone_patch.items():
        struct.pack_into('<QQ', d, o + 8, f['curves'], f['base'])
        struct.pack_into('<I', d, o + 0x28, f['flags']); d[o + 0x2c:o + 0x30] = f['begins']
    # curve begin indices, curve count, baked size
    rider = None
    body = bytes(d[:P]) + bytes(blob) + bytes(d[P:rlt_off])
    nd = bytearray(body)
    F = fskas(nd)[0]
    run = 0
    for b in F.bones:
        struct.pack_into('<I', nd, b.o + 0x30, run); run += nd[b.o + 0x2e]
    frames = u32(nd, F.o + 0x40)
    struct.pack_into("<II", nd, F.o + 0x44, run, run * 4 * (((frames + 9) // 2) * 2))
    # rename the rider animation (same length, in the string table)
    old = F.name
    assert len(new_name) == len(old)
    # events: one m_pUserData flag per signal, in order -> keep them aligned while dropping / adding signals
    gx = ext_files(pd); gt = minify(pd[gx[0][1]:gx[0][1] + gx[0][2]].decode('utf8')) if gx else ''
    room = secs[4]['size']
    for slot, off, sz in exts:
        off2 = off + N; t = minify(nd[off2:off2 + sz].decode('utf8'))
        if 'm_duration' not in t: continue
        sigs = [(m.group(0), m.start(), m.end()) for m in re.finditer(r'"Signal_\w+":\{[^{}]*\}', t)]
        if not sigs: continue   # clip without signals (some idles): event file kept as it is
        head = t[:sigs[0][1]]
        um = re.search(r'"m_pUserData":\[([^\]]*)\]', head)
        ud = bytes(int(x) for x in um.group(1).split(','))
        nflag = (len(ud) - 32) // 4; assert nflag == len(sigs), (nflag, len(sigs))
        flags = list(struct.unpack('<%di' % nflag, ud[32:]))
        items = [(sigs[i][0], flags[i]) for i in range(nflag)]
        for pname in drop_particles:
            items = [it for it in items if not re.match(r'"Signal_Particle":\{[^{}]*"Particle":"%s"' % re.escape(pname), it[0])]
        if carry_particles:
            for m in re.finditer(r'"Signal_Particle":\{"Frame":([\d.]+)(,[^{}]*)\}', gt):
                f = round(PW(float(m.group(1))), 1)
                blk = '"Signal_Particle":{"Frame":%g%s}' % (f, m.group(2))
                pos = len(items)
                for i, (txt, _) in enumerate(items):
                    if float(re.match(r'"Signal_\w+":\{"Frame":([\d.]+)', txt).group(1)) > f: pos = i; break
                items.insert(pos, (blk, 0))       # 0 = the rider's own signal
        ud2 = ud[:32] + struct.pack('<%di' % len(items), *[f for _, f in items])
        head2 = re.sub(r'"m_UserDataSize":\d+', '"m_UserDataSize":%d' % len(ud2), head)
        head2 = head2.replace(um.group(0), '"m_pUserData":[%s]' % ','.join(str(x) for x in ud2))
        t = head2 + ','.join(txt for txt, _ in items) + t[sigs[-1][2]:]
        b = t.encode(); assert len(b) <= room, (len(b), room)
        nd[off2:off2 + room] = b + b'\0' * (room - len(b))
        struct.pack_into('<I', nd, slot + 8, len(b))
    # rename every string of this clip consistently: rider anim, mount anim (FE->RE), the event file name
    st = nd.find(b'_STR')
    for old_p, new_p in ((old[:12], new_name[:12]), (old[:6] + 'R' + old[7:12], new_name[:6] + 'R' + new_name[7:12])):
        ob, nb = old_p.encode(), new_p.encode(); assert len(ob) == len(nb)
        end = min(off for _, off, _ in exts) + N           # string table only, not the event JSON
        i = nd.find(ob, st, end)
        while i >= 0:
            nd[i:i + len(nb)] = nb; i = nd.find(ob, i + len(nb), end)
    # --- relocation table
    newlocs = sorted(set([l + N if l >= P else l for l in locs] + newptrs))
    sec4_start = secs[4]['off'] + N
    # sections group pointers by where they point (section 4 = the embedded event files)
    main = [l for l in newlocs if u64(nd, l) < sec4_start]; tail = [l for l in newlocs if u64(nd, l) >= sec4_start]
    def entries(ls):
        out = []; i = 0
        while i < len(ls):
            j = i
            while j + 1 < len(ls) and ls[j + 1] == ls[j] + 8 and j + 1 - i < 255: j += 1
            out.append(struct.pack('<IHBB', ls[i], 1, j - i + 1, 0)); i = j + 1
        return out
    e0 = entries(main); e4 = entries(tail)
    str_end = secs[0]['size'] + N
    R = bytearray(b'_RLT' + struct.pack('<II', len(nd), 5) + b'\0' * 4)
    sec = [(0, str_end, 0, len(e0)), (str_end, 0, len(e0), 0), (str_end, 0, len(e0), 0), (str_end, 0, len(e0), 0),
           (sec4_start, secs[4]['size'], len(e0), len(e4))]
    for off, size, idx, cnt in sec: R += struct.pack('<QIIII', 0, off, size, idx, cnt)
    for e in e0 + e4: R += e
    out = nd + R
    struct.pack_into('<I', out, 0x18, len(nd)); struct.pack_into('<I', out, 0x1c, len(out))
    struct.pack_into('<H', out, 0x16, (P + N) & 0xffff)
    open(out_path, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(out)))
    return dict(replaced=len(replaced), anchors=(asrc, adst), inserted=N, size=len(out), curves=run)
