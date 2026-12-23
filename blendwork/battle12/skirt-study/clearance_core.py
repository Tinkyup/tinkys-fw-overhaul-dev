"""Final native 1.2 cloth pass after battle_fit12 and the braid stage."""
import csv
import os
import shutil
import tempfile
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from common import work, native, ancestor, sha, decode, zstandard
from divine import B, armour, path
from bfresw import Q, I, H

keys = ('004', 'x04', '414a', 'x06')


def smooth(x):
    t = x.clip(0, 1)
    return t*t*(3-2*t)


def fit(raw, k):
    data = bytearray(raw)
    mars = k in ('004','x04')
    shapes = B.bfres_shapes(raw)
    j = 1 if mars else 3
    # Identify the continuous cloth even across UV splits. Transfer its label
    # to reduced meshes using the closest surface vertex of the complete suit.
    _, p, _, faces, _ = shapes[j]
    groups = armour.parts(p, faces)
    cloth = np.unique(faces[groups == groups[p[faces,2].min(1).argmin()]])
    assert len(cloth) == (3132 if mars else 1295), (k,len(cloth))
    points, labels = [], []
    for h, (name, xyz, _, f, _) in enumerate(shapes):
        if name.startswith('Shadow'):continue
        ids = np.unique(f)
        points.append(xyz[ids])
        labels.append((h==j) & np.isin(ids,cloth))
    lookup = cKDTree(np.vstack(points))
    target = np.concatenate(labels)
    slots = armour.slots(raw)
    for h in (j, j+3 if mars else j+2):
        name, xyz, _, _, attrs = shapes[h]
        shadow = h != j
        if shadow:assert name.startswith('ShadowModel__')
        o = armour.sh(data,h)
        count,levels = data[o+90:o+92]
        assert (count,levels) == ((2,1) if shadow else (4,5))
        v = Q(data,o+16)
        stride = attrs['_p0'][1].strides[0]
        buf = np.ndarray((len(xyz),stride),'u1',data,armour.pool(data)+I(data,v+72))
        def field(n,size):
            offset = stride-attrs[n][1].shape[1]
            return buf[:,offset:offset+size]
        pos = field('_p0',12).view('<f4')
        assert np.array_equal(pos,xyz)
        keep = target[lookup.query(xyz)[1]]
        if not shadow:
            ids = np.unique(faces)
            assert np.array_equal(ids[keep[ids]],cloth)
        x,y,z = xyz.T
        if mars:
            # Recess only the sword-side fold. Fade out at shoulder and tail.
            fade = smooth((-x-.18)/.23)*smooth((1.41-y)/.28)*smooth((y-.38)/.42)
            pos[keep,2] -= .10*fade[keep]
        else:
            # Start the flare under each outfit's own side plates.
            top,out,back,follow,knee,fade = ((.86,.11,.18,.45,.70,.40) if k=='x06'
                else (.74,.08,.24,.55,.74,.50))
            flare = smooth((top-y)/(top-.34))*keep
            rear = smooth((.12-z)/.22)
            pos[:,0] += flare*x*(out/.29)
            pos[:,2] -= flare*rear*back
            # Only the lower hem follows the nearer shin, crossing smoothly
            # between legs at the back. Any shin weight above the knee pulls
            # the train off the hips in wide stances and exposes the side
            # plates and plum layer.
            mix = follow*smooth((knee-y)/fade)*rear*keep
            if k=='x06' and os.environ.get('MODE')=='free':
                core=float(os.environ.get('CORE','0.08'))
                mix = mix*smooth((np.abs(x)-core)/(.14-core))
            ids = np.flatnonzero(mix>0)
            # x06: the rear centre panel (|x| < CORE) takes both shins equally, so a wide stance moves it whole
            # instead of shearing it between the legs (owner 2026-12-23: the panel pattern looked stretched).
            if k=='x06':
                core=float(os.environ.get('CORE','0.08')); xx=x[ids]
                xx=np.sign(xx)*np.clip(np.abs(xx)-core,0,None)*(.14/(.14-core))
                left = smooth((xx+.14)/.28)
            else:
                left = smooth((x[ids]+.14)/.28)
            w = field('_w0',count*4).view('<f4')
            ix = field('_i0',count)
            leg = [slots.index('Jnt_'+side+'_Leg2') for side in 'RL']
            assert set(leg)<=set(ix[w>0])
            weights = np.c_[w[ids]*(1-mix[ids,None]),mix[ids]*(1-left),mix[ids]*left]
            bones = np.c_[ix[ids],np.broadcast_to(leg,(len(ids),2))]
            order = np.argsort(-weights,axis=1,kind='stable')[:,:count]
            best = np.take_along_axis(weights,order,axis=1)
            w[ids] = best/best.sum(1,keepdims=True)
            ix[ids] = np.take_along_axis(bones,order,axis=1)
            assert np.allclose(w[ids].sum(1),1)
        tris = []
        for l in range(levels):
            m = Q(data,o+24)+56*l
            assert H(data,m+52)==1 and I(data,m+40)==1
            f = np.frombuffer(data,'<u2',I(data,m+44),armour.pool(data)+I(data,m+32))
            f = f.astype(int).reshape(-1,3)+I(data,m+48)
            tris.append(f)
            assert np.any(pos[f]!=xyz[f])
            delta = np.abs(pos[f]-xyz[f]).max(axis=(0,1))
            for a in range(2):
                np.frombuffer(data,'<f4',3,Q(data,o+56)+48*l+24*a+12)[:] += delta
            np.frombuffer(data,'<f4',1,Q(data,o+64)+4*l)[:] += np.linalg.norm(delta)
        if not shadow:
            armour.refit_frames(buf,xyz,np.vstack(tris))
        assert np.isfinite(pos).all()
    return bytes(data)


def expected(out,k,raw):
    if k in ('x04','x06') and (out/path('004','bfres')).exists():
        raw=fit(raw,k)
    if k=='x04':
        # Mars's special outfit without the torso sash (2026-12-23, mars_sash.py): the last build step.
        import mars_sash
        raw=mars_sash.cut(raw)[0]
    return raw


def restage():
    """Apply a revised Credna train over the current stage."""
    latest = work/'latest.txt'
    old = work/latest.read_text().strip()
    assert old.resolve().parent == work.resolve()
    [base] = work.glob('clearance-*/before-cloth')
    dest = Path(tempfile.mkdtemp(prefix='credna-train-',dir=work))
    print(dest,flush=True)
    for n in ('latest.txt','romfs.csv','manifest.csv'):
        shutil.copy2(work/n,dest/('before-'+n))
    for n in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):
        shutil.copytree(old/n,dest/n)
    with (dest/'before-romfs.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    for k in keys:
        n = path(k,'bfres')
        result = fit(decode((base/n).read_bytes()),k)
        prev = decode((old/'Mods'/n).read_bytes())
        [row] = [r for r in rows if r[:2]==['Mods',n]]
        assert row[-1]==sha(prev)
        assert (result!=prev)==(k in ('414a','x06')),k
        if result==prev:continue
        (dest/'Mods'/n).write_bytes(zstandard.ZstdCompressor(level=8).compress(result))
        row[-1] = sha(result)
    with (dest/'cloth-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
    shutil.copy2(dest/'cloth-romfs.csv',work/'romfs.csv')
    latest.write_text(dest.name+'\n')


def stage():
    latest = work/'latest.txt'
    old = work/latest.read_text().strip()
    assert old.resolve().parent == work.resolve()
    if (old/'Mods'/path('004','bfres')).exists():
        for k in keys:
            n = path(k,'bfres')
            assert fit(decode((old/'before-cloth'/n).read_bytes()),k)==decode((old/'Mods'/n).read_bytes())
        return
    assert old.name=='kalla-braid-pbqb_tw5'
    dest = Path(tempfile.mkdtemp(prefix='clearance-',dir=work))
    print(dest,flush=True)
    for n in ('latest.txt','romfs.csv','manifest.csv'):
        shutil.copy2(work/n,dest/('before-'+n))
    for n in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):
        shutil.copytree(old/n,dest/n)
    with (dest/'before-romfs.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    for k in keys:
        n = path(k,'bfres')
        src = next(p for p in (old/'Mods'/n,native/n,ancestor(n)) if p.is_file())
        bak = dest/'before-cloth'/n
        bak.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,bak)
        raw = decode(bak.read_bytes())
        result = fit(raw,k)
        assert result!=raw
        dst = dest/'Mods'/n
        if k=='004':
            assert not dst.exists() and not any(r[:2]==['Mods',n] for r in rows)
            rows.append(['Mods',n,'sword-side cape',sha(raw),sha(raw) if src==native/n else '-','-',sha(result)])
        else:
            [row] = [r for r in rows if r[:2]==['Mods',n]]
            assert sha(raw)==row[-1]
            row[-1]=sha(result)
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(zstandard.ZstdCompressor(level=8).compress(result))
        assert decode(dst.read_bytes())==result
    with (dest/'cloth-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
    assert latest.read_bytes()==(dest/'before-latest.txt').read_bytes()
    shutil.copy2(dest/'cloth-romfs.csv',work/'romfs.csv')
    latest.write_text(dest.name+'\n')


if __name__=='__main__':
    import sys
    restage() if '--restage' in sys.argv else stage()
