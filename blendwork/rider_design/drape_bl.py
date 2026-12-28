"""The cloth of new skirts laid over the seated legs in Blender (blender-clothing skill: top band pinned, body as collider, settled, result taken over).
python (with bpy) drape_bl.py IN.pkl OUT.pkl : IN = dict(solids=[(frames [n,v,3], faces)], cloth=[(frames [n,v,3], faces, pin [v])], settle=frames, opt={...}); OUT = [settled places]
Coordinates come and go as the game has them (y up)."""
import sys,os,pickle,struct,tempfile,numpy as np,bpy
Z=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)
Y=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1)
def mesh(n,P,F,frames,tmp):
    me=bpy.data.meshes.new(n);me.from_pydata(Z(P).tolist(),[],np.asarray(F).tolist());me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    f=os.path.join(tmp,n+'.pc2');q=Z(np.asarray(frames,np.float32)).astype('<f4')
    with open(f,'wb') as h:h.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,len(P),1.,1.,len(q)));h.write(q.tobytes())
    m=o.modifiers.new('Pose','MESH_CACHE');m.cache_format='PC2';m.filepath=f;m.frame_start=1.;return o
def run(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=24;opt={'bend':8.,'rub':0.,'tension':25.,'shear':8.,'mass':.25,'gap':.0035,'quality':6,'goal':1.,'damp':8.,**d.get('opt',{})};out=[]
    with tempfile.TemporaryDirectory() as tmp:
        for i,(F,f) in enumerate(d['solids']):
            o=mesh('solid%d'%i,F[0],f,F,tmp);o.modifiers.new('Collision','COLLISION');c=o.collision;c.thickness_outer=opt['gap'];c.thickness_inner=.02;c.cloth_friction=opt['rub'];c.use_culling=False
        for i,(F,f,pin) in enumerate(d['cloth']):
            n=len(F)+d['settle'];o=mesh('cloth%d'%i,F[0],f,F,tmp);g=o.vertex_groups.new(name='Pin')
            for v,x in enumerate(pin):
                if x>1e-3:g.add([v],float(x),'REPLACE')
            m=o.modifiers.new('Cloth','CLOTH');s=m.settings;s.quality=int(opt['quality']);s.mass=opt['mass'];s.tension_stiffness=s.compression_stiffness=opt['tension'];s.shear_stiffness=opt['shear'];s.bending_model='ANGULAR';s.bending_stiffness=opt['bend'];s.bending_damping=.5;s.tension_damping=s.compression_damping=s.shear_damping=opt['damp'];s.air_damping=2.;s.vertex_group_mass='Pin';s.pin_stiffness=opt['goal']
            k=m.collision_settings;k.collision_quality=4;k.distance_min=opt['gap'];k.use_self_collision=bool(opt.get('self'));k.self_distance_min=.002;m.point_cache.frame_start=1;m.point_cache.frame_end=n;sc.frame_end=n
            for t in range(1,n+1):sc.frame_set(t)
            e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());P=np.empty(3*len(e.data.vertices));e.data.vertices.foreach_get('co',P);P=Y(P.reshape(-1,3));out.append(P);o.modifiers.remove(m)
            # it is what the next layer lies on
            w=np.clip((np.arange(len(F))/max(len(F)-1,1) if len(F)>1 else np.ones(1)),0,1)[:,None,None];o.modifiers.remove(o.modifiers['Pose']);o2=mesh('under%d'%i,F[0],f,F+(P-F[-1])[None]*w,tmp);bpy.data.objects.remove(o);o2.modifiers.new('Collision','COLLISION');c=o2.collision;c.thickness_outer=opt['gap'];c.thickness_inner=.004;c.cloth_friction=opt['rub'];c.use_culling=False
    return out
if __name__=='__main__':
    d=pickle.load(open(sys.argv[1],'rb'));pickle.dump(run(d),open(sys.argv[2],'wb'))
