"""Lysander's Charge on a heavy-cavalry horse with the War Elephant's Staggering Blow (Onslaught1).

Output AB_999MD_W0_Onslaught1 (rider + horse, 260 frames), event JSON = the elephant's (sounds, particles,
radial blur, quake, fade, timing all as the elephant clip).
rider : upper body, root and camera locators = elephant rider (AB_999MI_W0_Onslaught1)
        hip + legs/skirt = horse timeline below (so he stays seated on the horse)
horse : timeline built from horse clips, matched to the elephant's beats:
        0-44 stand (AttackR frame 0) | 44-135 rear up and stomp (AttackR 0-60.5, peak held while the elephant
        holds its rear, landing on the elephant's stomp at 122.5) | 128-220 gallop (RunLoop, 30-frame cycle)
"""
import sys, math, re
sys.path.insert(0, '/home/claude/animtool')
import numpy as np
from bfres import load, fskas, ext_files
from crit_jump import comps, e2q, q2m, slerp, m2e, smooth
from splice import warper, minify, UPPER
import bake_clip

RAW = '/home/claude/anim182/raw/999MD/'
EL = load('/home/claude/anim_fi/raw/999MI/W0/AB_999MI_W0_Onslaught1.bfres.zst')
AR = load(RAW + 'W2/AB_999MD_W2_AttackR.bfres.zst')
RUN = load(RAW + 'W0/AB_999MD_W0_RunLoop.bfres.zst')
BASE = RAW + 'W0/AB_999MD_W0_GuardStart.bfres.zst'
OUT = sys.argv[1]

L = 260
ER = fskas(EL)[0]
erb = {b.name: b for b in ER.bones}
def bones(d, i): return {b.name: b for b in fskas(d)[i].bones}
ARB = (bones(AR, 0), bones(AR, 1)); RUNB = (bones(RUN, 0), bones(RUN, 1))
W_rear = warper([0, 9, 18, 24, 37.8, 60.5], [44, 56, 72, 106, 122.5, 135])
TGT = (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28)

def horse_src(f):
    """[(weight, data, bones, frame)] for the horse timeline at output frame f"""
    if f <= 44: a = (AR, ARB, 0.0)
    else:
        # invert W_rear: output -> AttackR frame
        src = [0, 9, 18, 24, 37.8, 60.5]; dst = [44, 56, 72, 106, 122.5, 135]
        a = (AR, ARB, min(60.5, warper(dst, src)(f)))
    run = (RUN, RUNB, (f - 128) % 30)
    w = smooth((f - 128) / 14.0)
    return [(1 - w, a), (w, run)] if w > 0 else [(1.0, a)]

def blend(parts, idx, name):
    v = {t: 0.0 for t in TGT}; q = None; acc = 0.0
    for w, (d, B, fr) in parts:
        c = comps(d, B[idx][name], fr)
        for t in TGT[:6]: v[t] += w * c[t]
        qc = e2q(c[0x20], c[0x24], c[0x28])
        if q is None: q = qc; acc = w
        else: q = slerp(q, qc, w / (acc + w)); acc += w
    return v, q

def track(fn):
    S = {t: [] for t in TGT}; prev = None
    for f in range(L + 1):
        v, q = fn(f)
        e = m2e(q2m(q), prev if prev else (0.0, 0.0, 0.0)); prev = e
        for t in TGT[:6]: S[t].append(v[t])
        for t, x in zip((0x20, 0x24, 0x28), e): S[t].append(x)
    return S

def el_fn(name):
    def fn(f):
        c = comps(EL, erb[name], f)
        return {t: c[t] for t in TGT}, e2q(c[0x20], c[0x24], c[0x28])
    return fn

def horse_fn(idx, name):
    return lambda f: blend(horse_src(f), idx, name)

base_rider = {b.name for b in fskas(load(BASE))[0].bones}
base_mount = [b.name for b in fskas(load(BASE))[1].bones]
rider = {}
for nm in base_rider:
    from_elephant = (nm == 'Loc_C_Trans' or 'Camera' in nm or nm in ('Loc_C_Center', 'Loc_C_GradationTop')
                     or (any(k in nm for k in UPPER)))
    rider[nm] = track(el_fn(nm) if from_elephant else horse_fn(0, nm))
mount = {}
for nm in base_mount:
    S = track(horse_fn(1, nm))
    if nm == 'Loc_C_Trans':
        er = {b.name: b for b in fskas(EL)[1].bones}['Loc_C_Trans']   # mount root moves exactly like the elephant's
        for t in (0x10, 0x14, 0x18): S[t] = [comps(EL, er, f)[t] for f in range(L + 1)]
    mount[nm] = S
x = ext_files(EL)[0]
js = minify(EL[x[1]:x[1] + x[2]].decode('utf8'))
# horse sounds instead of the elephant's trumpet and its armour/cloth rattles
for a, b in (('SE_ACT_<LD\\/MB>_Voice_Elephant_Onslaught1', 'SE_ACT_<LD\\/MB>_Voice_Horse_IdleStart'),
             ('SE_ACT_<LD\\/MB>_Shake_ElephantMetal_H', 'SE_ACT_<LD\\/MB>_Shake_Horse_<ArmorID>_H'),
             ('SE_ACT_<LD\\/MB>_Shake_ElephantMetal_L', 'SE_ACT_<LD\\/MB>_Shake_Horse_<ArmorID>_L'),
             ('SE_ACT_<LD\\/MB>_Shake_ElephantClothes_H', 'SE_ACT_LD_Shake_Harness_<ArmorID>_H')):
    assert a in js, a
    js = js.replace(a, b)
info = bake_clip.build(BASE, OUT, 'AB_999MD_W0_GuardStart', 'AB_999MD_W0_Onslaught1', rider, mount, js)
print(info)
