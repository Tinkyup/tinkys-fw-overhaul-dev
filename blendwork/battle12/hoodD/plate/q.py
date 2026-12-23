exec(open('/home/claude/deliver195/native12/credna-snug/vsweep.py').read().split("sc=bpy.context.scene")[0])
sc=bpy.context.scene; pose(Z['D'][25].astype(float)); deps=bpy.context.evaluated_depsgraph_get()
pb=rig.pose.bones; mw=rig.matrix_world
L=np.array(mw@pb['Jnt_L_Clavicle'].head); R=np.array(mw@pb['Jnt_R_Clavicle'].head)
right=R-L; right[2]=0; right/=np.linalg.norm(right); fwd=np.cross([0,0,1],right); UP=np.array([0,0,1.])
e=O['Credna • CD_414a_Dress'].evaluated_get(deps); me=e.to_mesh()
for i in (9899,9903,8801,9806):
    p=e.matrix_world@me.vertices[i].co
    for vn,dv in {'back':-fwd,'overR':UP*0.55-fwd*0.75+right*0.35}.items():
        dv=Vector((dv/np.linalg.norm(dv)).tolist()); f=sc.ray_cast(deps,p+dv*2e-4,dv); b=sc.ray_cast(deps,p-dv*2e-4,-dv,distance=0.05)
        print('Q',i,vn,'front',f[0] and f[4].name,'behind',b[0] and b[4].name, b[0] and round((b[1]-p).length*1000,1))
