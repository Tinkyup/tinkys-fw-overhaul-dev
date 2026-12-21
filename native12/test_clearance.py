"""Check settled garment triangles against posed boots or three hilt placements.
Run with system Python. Blender processes only the numeric test arrays.
"""
from pathlib import Path
import sys
import numpy as np


def overlap(folder):
    from mathutils.bvhtree import BVHTree

    def tree(p, f):
        return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)

    for k in ('004','x04','414a','x06'):
        with np.load(folder/(k+'.npz')) as a:
            p,f,m,q,g,clips,loc = (a[n] for n in ('P','F','M','Q','G','K','L'))
        mars = k.endswith('04')
        hits = []
        assert len(clips) >= (144 if mars else 400)
        bind = np.c_[p,np.ones(len(p))]
        for i,clip in enumerate(clips):
            cloth = tree(np.einsum('nij,nj->ni',m[i],bind),f)
            for shift in ((-.045,0,.04) if mars else (0,)):
                obstacle = q[i]+loc[i,:3,2]*shift if mars else q[i]
                if cloth.overlap(tree(obstacle,g)):
                    hits.append((str(clip),shift))
        print(k,len(clips),'poses',len(hits),'overlaps',hits[:10],flush=True)
        if mars:
            assert not hits
            continue
        # The hem may brush a boot in the hammer attack's deep turns. The
        # original class train does so in most idle poses too.
        assert all('AttackC' in c for c,_ in hits) and len(hits)<=30,(k,len(hits))
        # The train must cover the plum layer and side plates as well as the
        # original did. Pinning it to the shins pulled it off the hips.
        with np.load(folder/(k+'.npz')) as a:
            u,h,p0,m0 = (a[n] for n in ('U','H','P0','M0'))
        now = was = 0
        for i in range(0,len(clips),3):
            layer = tree(u[i],h)
            now += len(tree(np.einsum('nij,nj->ni',m[i],bind),f).overlap(layer))
            was += len(tree(np.einsum('nij,nj->ni',m0[i],np.c_[p0,np.ones(len(p0))]),f).overlap(layer))
        print(k,'train against hip layers',now,'face pairs, original',was,flush=True)
        assert now<=1.1*was,(k,now,was)


def collect(out, folder, k):
    from divine import B, read, path
    import battle_fit12  # expose the battle tools
    from kalla_silhouette import shells
    from common import root,work
    sys.path.insert(0,str(root/'blendwork'))
    parse = B.bfres_shapes
    import survey as s
    B.bfres_shapes = parse

    def subset(f):
        ids,ff = np.unique(f,return_inverse=True)
        return ids,ff.reshape(-1,3)

    if k in ('004','x04','414a','x06'):
        b = s.Body('CD_'+k,str(out/path(k,'bfres')))
        mars = k.endswith('04')
        _,p,f,i,w = b.sh[1 if mars else 3]
        labels = shells(p,f)
        sel = labels==labels[f.ravel()[p[f.ravel(),2].argmin()]]
        l,ff = subset(f[sel[f[:,0]]])
        assert len(l)==(3132 if mars else 1295)
        if mars:
            _,q,_,fac,_ = parse(read(out,'romfs/Character/W/W1_020/W1_020.bfres.zst'))[1]
            ids,fac = subset(fac[q[fac,2].max(1)<-.32])
            q = q[ids]
        else:
            meshes,faces = [],[]
            for j,limit in ((2,.40),(3,.19)):
                _,q,h,_,_ = b.sh[j]
                ids,tri = subset(h[(q[:,1]<limit)[h].all(1)])
                faces.append(tri+sum(len(v) for _,v in meshes))
                meshes.append((j,ids))
            fac = np.vstack(faces)
            # Hip layers under the train, and the train before clearance.py.
            _,q,h,_,_ = b.sh[2]
            ids = shells(q,h)[h[:,0]]
            layer = np.isin(ids,[g for g in np.unique(ids)
                if (ids==g).sum()>500 and .6<q[h[ids==g],1].min()<.85])
            under,uf = subset(h[layer])
            [base] = work.glob('clearance-*/before-cloth')
            _,p0,f0,i0,w0 = s.Body('CD_'+k,str(base/path(k,'bfres'))).sh[3]
            assert np.array_equal(f0,f)
            layers,first = [],[]
        matrices,obstacles,clips,loc = [],[],[],[]
        extra = {}
        for family in (['420MA'] if mars else ['342MA','414MA']):
            for clip in ['IdleLoop','IdleDLoop','IdleStart','AttackC']:
                res = s.clipf([family],'W1' if mars else 'W3',clip)
                if not res:
                    assert family=='342MA' and clip=='AttackC'
                    continue
                c,A,_ = res
                step = (5 if 'Loop' in clip else 6) if mars else (1 if clip=='AttackC' else 5)
                for frame in range(0,A.frames,step):
                    W = b.pose(c,A,frame)
                    W = s.gsettle(b,W,s.gcols(b,W),[],pat='.')[0]
                    M = np.array([W[b.NM[t]]@np.linalg.inv(b.W0[b.NM[t]]) for t in b.mtb])
                    matrices.append(np.einsum('nk,nkij->nij',w[l],M[i[l]])[:,:3,:])
                    if mars:
                        a = W['Loc_R_Weapon']
                        loc.append(a)
                        # Estimated centre of grip. Sweep along the blade axis above.
                        obstacles.append((q+[0,0,.375])@a[:3,:3].T+a[:3,3])
                    else:
                        skin = b.skin(W)
                        obstacles.append(np.vstack([skin[j][ids] for j,ids in meshes]))
                        layers.append(skin[2][under])
                        first.append(np.einsum('nk,nkij->nij',w0[l],M[i0[l]])[:,:3,:])
                    clips.append(f'{family}_{clip}_{frame}')
        if not mars:
            extra = dict(U=np.array(layers,dtype='f'),H=uf,P0=p0[l],M0=np.array(first,dtype='f'))
        np.savez(folder/(k+'.npz'),**extra,P=p[l],F=ff,M=np.array(matrices,dtype='f'),
                 Q=np.array(obstacles,dtype='f'),G=fac,K=clips,L=loc)


if __name__=='__main__':
    if '--' in sys.argv:
        overlap(Path(sys.argv[-1]))
    else:
        import subprocess
        import tempfile
        from concurrent.futures import ProcessPoolExecutor
        from common import work
        with tempfile.TemporaryDirectory() as tmp:
            out = work/(work/'latest.txt').read_text().strip()/'Mods'
            with ProcessPoolExecutor(max_workers=4) as pool:
                jobs = [pool.submit(collect,out,Path(tmp),k) for k in ('004','x04','414a','x06')]
                for job in jobs:
                    job.result()
            subprocess.run(['blender','-b','--factory-startup','--disable-autoexec',
                            '--python-exit-code','1','-P',__file__,'--',tmp],check=True)
