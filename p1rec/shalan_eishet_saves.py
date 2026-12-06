"""Saves for shalan_eishet_learn.py (owner 2026-12-06; update all saves).
- Sha Lan (PID_サラン): SID_旋風槍 -> SID_氷槍 and SID_護身槍 -> SID_風切りの氷槍 (and their ＋ rows if both exist), the 4-byte id
  after an entry tag 67 inside her record, replaced in place (learned / equipped lists; same size).
- Eishet (PID_イシエト): SID_冥府の臓物 appended to her learned list (save section 6 = skill_lists[5]) when missing: the section
  body is rebuilt from its own entries (parsed by count; every entry there is tag 67 / 5 bytes, checked) + one entry,
  count + 1, through fefw_core.replace_content.
Check: snapshot of every record before / after equal except those lists of those two units.
usage: shalan_eishet_saves.py <in dir> <out dir>"""
import sys, os, struct, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core, H, S = cd.core, cd.H, cd.S
SHA, EI = H('PID_サラン'), H('PID_イシエト'); UV = H('SID_冥府の臓物')
MAP = {H('SID_旋風槍'): H('SID_氷槍'), H('SID_護身槍'): H('SID_風切りの氷槍')}
for a, b in (('SID_旋風槍', 'SID_氷槍'), ('SID_護身槍', 'SID_風切りの氷槍')):
    if a + '＋' in S.rows and b + '＋' in S.rows: MAP[H(a + '＋')] = H(b + '＋')
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception: return None
    before = cd.snapshot(p); n_sha = n_ei = 0
    for u in core.SaveFile(p).units():          # Sha Lan, in place
        if u.person != SHA: continue
        for old, new in MAP.items():
            pat = struct.pack('<I', old); j = p.find(pat, u.start, u.end)
            while j != -1:
                if p[j - 1] == 67: p[j:j + 4] = struct.pack('<I', new); n_sha += 1
                j = p.find(pat, j + 1, u.end)
    while True:                                 # Eishet, append
        f = core.SaveFile(p); us = [u for u in f.units() if u.person == EI and UV not in u.skill_lists[5]]
        if not us: break
        u = us[0]; sec = core.sections(f, u)[6]; end = f.ptr(sec); body = bytes(p[sec + 4:end])
        assert body[0] == 0; cnt = struct.unpack_from('<H', body, 1)[0]; ents = body[3:3 + 5 * cnt]
        assert all(ents[5 * i] == 67 for i in range(cnt)) and not any(body[3 + 5 * cnt:])
        assert [struct.unpack_from('<I', ents, 5 * i + 1)[0] for i in range(cnt)] == list(u.skill_lists[5])[-cnt:]
        nb = b'\0' + struct.pack('<H', cnt + 1) + ents + b'\x43' + struct.pack('<I', UV)
        p = bytearray(core.replace_content(f, sec, nb)); n_ei += 1
    if not (n_sha or n_ei): return (0, 0)
    core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
    for v0, v1 in zip(before, after):
        if v0[0][0] == SHA:
            assert [[MAP.get(x, x) for x in l] for l in v0[5]] == [list(l) for l in v1[5]]; v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
        elif v0[0][0] == EI:
            l0 = [list(l) for l in v0[5]]; l1 = [list(l) for l in v1[5]]
            if l0 != l1: assert l0[:5] + l0[6:] == l1[:5] + l1[6:] and l1[5] == l0[5] + [UV]
            v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
        assert v0 == v1, 'record changed'
    open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    return (n_sha, n_ei)
if __name__ == '__main__':
    ind, outd = sys.argv[1], sys.argv[2]; os.makedirs(outd, exist_ok=True); tot = [0, 0]
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn)
        if not os.path.isfile(src): continue
        r = run(src, os.path.join(outd, fn))
        if not r or r == (0, 0): shutil.copy2(src, os.path.join(outd, fn))
        else: tot[0] += r[0]; tot[1] += r[1]
    print('Sha Lan ids', tot[0], 'Eishet lists', tot[1], flush=True)
