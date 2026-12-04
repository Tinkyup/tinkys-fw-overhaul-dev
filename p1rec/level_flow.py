"""Backward data-flow helper for enemy_level_cap_code.py (2026-12-04). func(f) decodes a function (from its start to the
next function start, ctx.fstart) and builds predecessor lists from b / b.cond / cbz / cbnz / tbz / tbnz and fall-through.
holds(f, site, R, kind): True when on every path into `site` the register xR was last used as the base of a load at a
Person level field (kind 'P': +0x1BA..+0x1C0) or a unit field (kind 'U': +0x1F2 / +0x188 / +0x1E4) by an instruction that
does not write xR, with no write to xR (calls count as writing x0-x18, x30) in between; depth-limited, fails closed.
cands(f, site): registers used that way in the 0x80 bytes before the site, nearest first."""
import sys, json, re, collections
sys.path.insert(0, '/home/claude/exefs')
from gapasm import md, mem
from ctx import fstart
S = json.load(open('/home/claude/p1rec/level_cap_sites.json')); SD = {a: v for a, v in S}
PERS = {0x1ba, 0x1bb, 0x1bc, 0x1bd, 0x1be, 0x1bf, 0x1c0}
UNIT = {0x1f2, 0x188, 0x1e4}
def regs_written(i):
    ops = [x.strip() for x in i.op_str.replace('[', ',').replace(']', ',').replace('!', '').split(',') if x.strip()]
    m = i.mnemonic
    if m.startswith('st') or m in ('cmp', 'cmn', 'tst', 'cbz', 'cbnz', 'tbz', 'tbnz', 'b', 'br', 'ret', 'retab', 'nop') or m.startswith('b.'):
        w = []
        if '!' in i.op_str or re.search(r'\], #', i.op_str): w.append(re.search(r'\[(\w+)', i.op_str).group(1))   # writeback
        return set(w)
    if m in ('bl', 'blr'): return {'x%d' % r for r in range(0, 19)} | {'x30'}
    if not ops: return set()
    w = [ops[0]] + ([ops[1]] if m in ('ldp', 'ldpsw') else [])
    if ('!' in i.op_str or re.search(r'\], #', i.op_str)) and '[' in i.op_str: w.append(re.search(r'\[(\w+)', i.op_str).group(1))
    return {('x' + x[1:]) if x[0] in 'wx' else x for x in w}
FUNC = {}
def func(f):
    if f in FUNC: return FUNC[f]
    ins = {}; a = f
    for i in md.disasm(bytes(mem[f:f + 0x6000]), f):
        ins[i.address] = i
        if i.address > f + 0x20 and fstart(i.address) != f: del ins[i.address]; break
    preds = collections.defaultdict(list); addrs = sorted(ins)
    for k, a in enumerate(addrs):
        i = ins[a]; m = i.mnemonic
        tgt = None
        if m == 'b' or m.startswith('b.') or m in ('cbz', 'cbnz', 'tbz', 'tbnz'):
            t = i.op_str.split('#')[-1]
            try: tgt = int(t, 16)
            except: tgt = None
            if tgt in ins: preds[tgt].append(a)
        if m not in ('b', 'br', 'ret', 'retab') and k + 1 < len(addrs): preds[addrs[k + 1]].append(a)
    FUNC[f] = (ins, preds); return FUNC[f]
def holds(f, site, R, kind, depth=40):
    """True if on every backward path from site (exclusive), xR was used as base of a load at a `kind` offset by an
    instruction that does not write xR, before any write to xR."""
    ins, preds = func(f); offs = PERS if kind == 'P' else UNIT
    seen = set(); stack = [(p, depth) for p in preds[site]]
    if not stack: return False
    while stack:
        a, d = stack.pop()
        if a in seen: continue
        seen.add(a); i = ins[a]
        m = re.search(r'\[x(\d+), #(0x[0-9a-f]+)\]', i.op_str)
        w = regs_written(i)
        if m and 'x' + m.group(1) == R and int(m.group(2), 16) in offs and R not in w: continue   # evidence on this path
        if R in w: return False
        if d == 0 or not preds[a]: return False
        stack += [(p, d - 1) for p in preds[a]]
    return True
def cands(f, site):
    ins, _ = func(f); out = []
    for a in range(site - 0x80, site, 4):
        if a in ins:
            m = re.search(r'\[x(\d+), #(0x[0-9a-f]+)\]', ins[a].op_str)
            if m:
                o = int(m.group(2), 16)
                if o in PERS: out.append(('x' + m.group(1), 'P'))
                if o in UNIT: out.append(('x' + m.group(1), 'U'))
    return list(dict.fromkeys(reversed(out)))
