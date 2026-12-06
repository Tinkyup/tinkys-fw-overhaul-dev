"""Saves for the Mahna / Long rows of shalan_eishet_learn.py (owner 2026-12-06: "Mahna should learn both hexblades / Long
should learn magic combo and mystic blow", "Add as extra rows"; update all saves).
Rank gate without decoding mastery exp (not verified how exp maps to rank): a record gets the new art only if its learned
list (save section 6 = skill_lists[5]) already has the art its own list teaches at that same type / rank:
- PID_マーナ: SID_ミストリーパー (sword 7) -> + SID_魔刃; SID_ダークレイズ (sword 9) -> + SID_大魔刃.
- PID_ロン: SID_精霊拳 (fist 7) -> + SID_マジックブロー; SID_暗殺拳 (fist 9) -> + SID_マジックコンボ.
Appended as tag-67 entries; the section body is rebuilt from its own entries (count parsed; all tag 67 / 5 bytes, checked)
through fefw_core.replace_content. Equipped lists unchanged.
Check: snapshot of every record before / after equal except those learned lists (= old + the added arts).
usage: mahna_long_saves.py <in dir> <out dir>"""
import sys, os, struct, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core, H = cd.core, cd.H
RULES = {H('PID_マーナ'): [(H('SID_ミストリーパー'), H('SID_魔刃')), (H('SID_ダークレイズ'), H('SID_大魔刃'))],
         H('PID_ロン'): [(H('SID_精霊拳'), H('SID_マジックブロー')), (H('SID_暗殺拳'), H('SID_マジックコンボ'))]}
def need(u):
    if u.person not in RULES: return []
    L = list(u.skill_lists[5]); return [new for anc, new in RULES[u.person] if anc in L and new not in L]
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception: return None
    before = cd.snapshot(p); n = 0
    while True:
        f = core.SaveFile(p); us = [u for u in f.units() if need(u)]
        if not us: break
        u = us[0]; add = need(u); sec = core.sections(f, u)[6]; end = f.ptr(sec); body = bytes(p[sec + 4:end])
        assert body[0] == 0; cnt = struct.unpack_from('<H', body, 1)[0]; ents = body[3:3 + 5 * cnt]
        assert all(ents[5 * i] == 67 for i in range(cnt)) and not any(body[3 + 5 * cnt:])
        assert [struct.unpack_from('<I', ents, 5 * i + 1)[0] for i in range(cnt)] == list(u.skill_lists[5])[-cnt:]
        nb = b'\0' + struct.pack('<H', cnt + len(add)) + ents + b''.join(b'\x43' + struct.pack('<I', x) for x in add)
        p = bytearray(core.replace_content(f, sec, nb)); n += 1
    if not n: return 0
    core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
    for v0, v1 in zip(before, after):
        if v0[0][0] in RULES:
            l0 = [list(l) for l in v0[5]]; l1 = [list(l) for l in v1[5]]
            if l0 != l1:
                assert l0[:5] + l0[6:] == l1[:5] + l1[6:] and l1[5][:len(l0[5])] == l0[5]
                assert set(l1[5][len(l0[5]):]) <= {new for r in RULES.values() for _, new in r}
            v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
        assert v0 == v1, 'record changed'
    open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    return n
if __name__ == '__main__':
    ind, outd = sys.argv[1], sys.argv[2]; os.makedirs(outd, exist_ok=True); tot = 0
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn)
        if not os.path.isfile(src): continue
        r = run(src, os.path.join(outd, fn))
        if not r: shutil.copy2(src, os.path.join(outd, fn))
        else: tot += r
    print('Mahna / Long lists', tot, flush=True)
